r"""シミュレーション全体で使う定数と設定クラス。

値そのものは run.py で決める。ここにはデフォルト値と「選べる候補」だけを置く。

座標の約束(ver1.1.05 から。ver1.1.04 までとは違うので注意)
    入力・表示はすべて数学の xy 座標:
        x = 横(右が +), y = 縦(上が +), 原点 = 左下
        ベクトル (dx, dy): (1, 0) = 右, (0, 1) = 上, (1, 1) = /, (1, -1) =         角度: +x 軸から反時計回り(0 = 横, 90 = 縦, +45 = /, -45 = \)
    内部の配列は arr[r, c] = arr[y, x](行 r = y, 列 c = x)。
        表示は origin="lower"(行 0 が下)、画像ファイルは上下反転して保存するので、
        どちらも見た目は「上が y の大きい側」になる。
"""
import copy
from dataclasses import dataclass, field
from pathlib import Path

# 第1近接の4方向(内部の配列 (dr, dc) で表す。拡散・接触判定に使う。上下左右対称)
DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
]

# 粒子の状態(particle_state の値)
#   空きサイトは FREE(=0) のままにしておく
FREE = 0       # 溶液中を自由拡散している粒子
ADSORBED = 1   # 結晶に第1近接で接している粒子(結晶化の候補)
CRYSTAL = 2    # 結晶の一部

# 粒子種の値(grid / crystal 配列に入る値)
SPECIES_A = 1
SPECIES_B = -1
SPECIES_NAME = {SPECIES_A: "A", SPECIES_B: "B"}


# ---------------------------------------------------------------------------
# 相互作用のプリセット(表を直接書く方式)
#   shell 名 -> 方向名 -> {vector, AA, AB, BB}
#   vector は数学の (dx, dy)(x 右, y 上)。内部の配列向きへの変換は energy.compile_interactions が行う
#   エネルギーは「負ほど安定」。方向ごとに値を変えれば異方性も表現できる。
#   擬似ヒュッケル則で自動生成する場合は interactions/huckel.py を使う。
# ---------------------------------------------------------------------------
SHELL_VECTORS = {
    "first": {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)},
    "second": {"up2": (0, 2), "down2": (0, -2), "left2": (-2, 0), "right2": (2, 0)},
    "diagonal": {"up_left": (-1, 1), "up_right": (1, 1),
                 "down_left": (-1, -1), "down_right": (1, -1)},
}


def _isotropic(shell, aa, ab, bb):
    return {
        name: {"vector": vec, "AA": aa, "AB": ab, "BB": bb}
        for name, vec in SHELL_VECTORS[shell].items()
    }


INTERACTION_PRESETS = {
    "first": _isotropic("first", aa=5, ab=-10, bb=5),
    "second": _isotropic("second", aa=3, ab=-2, bb=1),
    "diagonal": _isotropic("diagonal", aa=1, ab=-1, bb=2),
}


def select_interactions(names, overrides=None):
    """プリセットから使う shell を選ぶ。

    names     : 例 ["first", "diagonal"]
    overrides : 例 {"first": {"AB": -8}} とすると、その shell の全方向の値を上書き
    """
    unknown = [n for n in names if n not in INTERACTION_PRESETS]
    if unknown:
        raise ValueError(
            f"未知の相互作用 {unknown}。選べるのは {list(INTERACTION_PRESETS)}"
        )

    selected = {n: copy.deepcopy(INTERACTION_PRESETS[n]) for n in names}

    for shell, values in (overrides or {}).items():
        for direction in selected[shell].values():
            direction.update(values)

    return selected


# ---------------------------------------------------------------------------
# 設定クラス
# ---------------------------------------------------------------------------
@dataclass
class InitConfig:
    """初期状態の設定。"""
    size: int = 100
    mole_a: int = 500
    mole_b: int = 500

    seed_size: int = 3
    seed_x: int = 50                 # 種の左下の位置(x = 横, 右が +)
    seed_y: int = 50                 #               (y = 縦, 上が +)
    # "checker" / "vstripe" / "hstripe" / "vstripe2" / "hstripe2" / "checker2" / "checker3"
    # / "dstripe2"(\) / "dstripe2r"(/) / "random"
    # (旧名 "layer" = "hstripe2", "aabb" = "vstripe2")
    seed_pattern: str = "checker"

    particle_layout: str = "mix"     # "mix"(全域ランダム) / "separated"
    # separated のときの配置領域 ((x0, x1), (y0, y1))。x0 <= x < x1, y0 <= y < y1
    # None なら A は上半分 (y >= size // 2)、B は下半分 (y < size // 2) の全幅
    region_a: tuple | None = None
    region_b: tuple | None = None

    # 乱数シード。None なら毎回新しく作る(作った値は実行条件ファイルに記録される)
    rng_seed: int | None = None


@dataclass
class DiffusionParams:
    # False にすると ADSORBED 状態の粒子は動かない(表面に留まる)
    adsorbed_mobile: bool = True


@dataclass
class KineticsParams:
    """結晶化・溶解の確率をどう決めるか。

    model = "metropolis":
        E   = その場所での結合エネルギー(負ほど安定)
        付着: P = nu_attach * min(1, exp(-(E - delta_mu)/kT))
        脱離: P = nu_detach * min(1, exp(-(-E + delta_mu)/kT))
        → P_付着 / P_脱離 = exp(-(E - delta_mu)/kT) で、詳細つり合いを満たす。
    model = "legacy":
        ver1.1.02 までのシグモイド + 補正項(GrowthParams / DissolutionParams)
    """
    model: str = "metropolis"
    kT: float = 2.0
    # 結晶化の駆動力(過飽和度に相当)。正で結晶化しやすい。種ごとに与える
    delta_mu: dict = field(default_factory=lambda: {"A": 0.0, "B": 0.0})
    nu_attach: float = 1.0
    nu_detach: float = 1.0


@dataclass
class GrowthParams:
    """legacy モデル用。"""
    beta: float = 0.1
    e0: float = 0.0
    contact_alpha: float = 0.3


@dataclass
class DissolutionParams:
    # --- 両モデル共通 ---
    every: int = 1                   # 何ステップごとに溶解処理をするか
    # True: 溶けた粒子は自由粒子として溶液に戻る(粒子数保存)
    # False: 溶けた粒子は系から消える(侵食モデル)
    return_to_solution: bool = True

    # --- legacy モデル用 ---
    beta: float = 0.5
    e0: float = 0.0
    exposed_gamma: float = 1.5
    contact_alpha: float = 0.5
    attempts_per_step: int = 5
    # 指定すると attempts = 表面粒子数 // per_surface に切り替わる
    per_surface: int | None = None


@dataclass
class PhysicsConfig:
    """どのプロセス・どの相互作用・どの確率モデルを使うか。"""
    # 毎ステップこの順に実行される
    processes: list = field(
        default_factory=lambda: ["diffusion", "adsorption", "growth", "dissolution"]
    )
    interactions: dict = field(default_factory=lambda: select_interactions(["first"]))
    kinetics: KineticsParams = field(default_factory=KineticsParams)
    # 多体項(simulation/interactions/cluster.py の ClusterTerm のリスト)。空ならペアのみ
    clusters: list = field(default_factory=list)

    diffusion: DiffusionParams = field(default_factory=DiffusionParams)
    growth: GrowthParams = field(default_factory=GrowthParams)
    dissolution: DissolutionParams = field(default_factory=DissolutionParams)

    # 確率に作用する摂動(simulation/perturbations.py)。上から順に掛かる
    perturbations: list = field(default_factory=list)

    # O|Imesia⟩ の作用(simulation/actions.py の Action のリスト)。空なら基準 Tresia と同じ
    actions: list = field(default_factory=list)


@dataclass
class OutputConfig:
    """描画と保存の設定。"""
    steps: int = 5000

    # --- 画面表示 ---
    show: bool = True            # False なら描画なしで高速に回す
    show_initial: bool = False   # 開始前に初期状態を静止画で表示する
    interval: int = 1            # アニメーションの更新間隔 [ms]
    cmap: str = "bwr"

    # --- 保存 ---
    save_png: bool = False       # 初期配置と最終配置を PNG で保存({name}_initial.png / _final.png)
    save_gif: bool = False
    save_mp4: bool = False       # 動画プレーヤーでシーク可能。要 pip install "imageio[ffmpeg]"
    save_tif: bool = False       # マルチページ TIF。python view.py で好きなステップに飛べる
    record_every: int = 10       # 何ステップごとにフレームを記録するか
    output_dir: Path = Path("output")
    name: str = "run"            # 出力ファイル名の頭

    fps: int = 20                # GIF / MP4 の再生速度
    scale: int = 4               # PNG / GIF / MP4 の拡大倍率(1 セル = scale x scale px)
    mp4_quality: int = 9         # 0-10。高いほど綺麗でファイルが大きい

    # "raw": 状態コード(uint8)をそのまま保存 → 解析向け
    # "rgb": カラーマップで着色して保存 → 見た目向け
    tif_mode: str = "raw"

    progress_every: int = 500    # 描画なしのとき何ステップごとに進捗を出すか

    # --- 実行条件の記録 ---
    save_conditions: bool = True  # {name}_conditions.txt に設定・乱数シード・結果を書き出す
    add_timestamp: bool = False   # True なら name の後ろに日時を付ける(前の結果を上書きしない)
    domain_window: int = 8        # 終了時の局所判定(ドメインの割合)の窓の大きさ。0 で省略
