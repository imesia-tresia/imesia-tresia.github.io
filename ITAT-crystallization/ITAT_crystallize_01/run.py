import sys
from pathlib import Path

print("Python:", sys.executable)
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simulation.config import (
    DiffusionParams,
    DissolutionParams,
    GrowthParams,
    InitConfig,
    KineticsParams,
    OutputConfig,
    PhysicsConfig,
    select_interactions,
)
from simulation.interactions.cluster import ClusterTerm
from simulation.interactions.huckel import HuckelParams, huckel_interactions, huckel_preset
from simulation.main import initialize
from simulation.perturbations import PeriodicModulation, ProbabilityNoise
from simulation.runner import run


# =============================================================================
# 座標の約束(ver1.1.05 から): 数学の xy 座標
#   x = 横(右が +), y = 縦(上が +), 原点 = 左下
#   角度 angle_deg は +x 軸(右)から反時計回り: 0 = 横, 90 = 縦, +45 = /, -45 = \
# =============================================================================

# =============================================================================
# 1. 初期状態
# =============================================================================
INIT = InitConfig(
    size=100,
    mole_a=500,
    mole_b=500,
    seed_size=4,
    seed_x=48,                   # 種の左下の位置 x(横, 右が +)
    seed_y=48,                   #               y(縦, 上が +)
    # "checker" / "vstripe" / "hstripe" / "vstripe2" / "hstripe2" / "checker2" / "checker3" / "dstripe2" / "dstripe2r" / "random"
    # パラメータだけで模様が決まるかを見るなら "random" が公平
    seed_pattern="random",
    particle_layout="mix",       # "mix"(全体にランダム) / "separated"(A は上半分, B は下半分)
    # region_a=((x0, x1), (y0, y1)),   # separated の配置領域を自分で決める場合
    # region_b=((x0, x1), (y0, y1)),
    rng_seed=None,               # None なら自動生成(値は *_conditions.txt に残る)。再現は整数を入れる
)

# =============================================================================
# 2. 相互作用(エネルギー)
# =============================================================================
# (a) 擬似拡張ヒュッケル則のプリセットから作る
#     "checker" / "vstripe" / "hstripe" / "vstripe2" / "hstripe2" / "checker2"
#     "dstripe2"(斜め二列縞 \ 向き) / "dstripe2r"(同 / 向き)  ※斜めは kT を下げ気味に
#     ("checker2" は 2×2 市松。ペアだけだと斜め二列縞と混ざるので、下の CLUSTERS で 4 体項を入れる)
#     一部だけ変える例: huckel_preset("vstripe", C=5.0, alpha={"A": -3.0, "B": -2.0})
#     ※ first/second だけのプリセットを angle_deg=±45 にすると方向の区別が消える(斜めは dstripe2 系を使う)
INTERACTIONS = huckel_interactions(huckel_preset("checker2", C=5.0))

# (b) ヒュッケルのパラメータを全部自分で書く場合
# INTERACTIONS = huckel_interactions(HuckelParams(
#     shells=["first", "second"],
#     alpha={"A": -2.5, "B": -2.5}, K=1.0, decay=1.0,   # 共有結合的な項(結合の強さ)
#     charge={"A": 1.0, "B": -1.0}, C=7.5,              # イオン的な項(並び方)
#     angle_deg=90,                                     # 軌道軸 0=横, 90=縦, 45=/, -45=\
#     sigma={"first": -1.0, "second": 0.0},             # 軌道軸方向の重なり
#     pi={"first": 0.0, "second": 1.0},                 # 垂直方向の重なり
# ))

# (c) 表を直接書く(ver1.1.02 までと同じ方式)
# INTERACTIONS = select_interactions(["first"], {"first": {"AB": -8}})

# (d) 多体項(ペアに加えて足される)
#     E = -K · Π s_i  (s: A=+1, B=-1)。クラスター内の全サイトが結晶のときだけ効く
#     K > 0 で積 +1 の並び、K < 0 で積 -1 の並びが安定。空リストならペアのみ(ver1.1.03 と同じ)
CLUSTERS = [
    # ClusterTerm(shape=(2, 2), K=3.5),     # shape = (横, 縦)。4 体: 2×2 市松(+1)と斜め二列縞(-1)を区別する
    # ClusterTerm(shape=(2, 2), K=-3.0),  # 4 体(負): 斜め二列縞を 2×2 市松より有利に。
    #                                     #   "checker2" と組み合わせると \ と / が混在する
    # ClusterTerm(shape=(3, 3), K=1.0),   # 9 体: サイト数が奇数なので A/B 対称性を破る
    # ClusterTerm(offsets=((0, 0), (1, 0), (0, 1)), K=1.0),   # 任意形状 (dx, dy)(L 字 3 体: 原点・右・上)
]

# =============================================================================
# 3. 物理: プロセス・確率モデル・摂動
# =============================================================================
PHYSICS = PhysicsConfig(
    # 毎ステップこの順に実行。外したいものは消す(growth には adsorption が必要)
    processes=["diffusion", "adsorption", "growth", "dissolution"],
    interactions=INTERACTIONS,
    clusters=CLUSTERS,

    # "metropolis": エネルギーから付着・脱離確率を決める(詳細つり合いを満たす)
    #   kT 小 → 樹枝状(拡散律速) / kT 大 → 緻密(表面で組み替えが起きる)
    # "legacy": ver1.1.02 までのシグモイド式(GrowthParams / DissolutionParams を使う)
    kinetics=KineticsParams(
        model="metropolis",
        kT=3.5,
        delta_mu={"A": 0.0, "B": 0.0},   # 正で結晶化しやすい
    ),

    # 確率に作用する摂動("魔法")。空なら摂動なし。上から順に掛かる
    perturbations=[
        # ProbabilityNoise(sigma_attach=0.5, sigma_detach=0.5),
        # PeriodicModulation(amplitude=0.5, period=200, targets=("detach",)),
    ],

    # O|Imesia⟩ の作用(simulation/actions.py の Action を継承したもの)。空なら基準 Tresia と同じ
    #   作用点: "diffusion.direction" / "adsorption" / "attach.probability" /
    #           "detach.probability" / "detach.destination"
    actions=[],

    diffusion=DiffusionParams(adsorbed_mobile=True),
    dissolution=DissolutionParams(every=1, return_to_solution=True),
    growth=GrowthParams(),       # legacy のときだけ使う
)

# =============================================================================
# 4. 描画と保存
# =============================================================================
OUTPUT = OutputConfig(
    steps=10000,
    show=False,                   # False で描画なし(高速)
    show_initial=False,
    cmap="bwr",

    save_png=False,              # 初期配置・最終配置の PNG
    save_gif=False,
    save_mp4=True,              # 要 pip install "imageio[ffmpeg]"
    save_tif=False,              # python view.py output/run_raw.tif でスライダー再生
    record_every=10,
    output_dir=PROJECT_ROOT / "output",
    name="run",
    fps=20,                      # GIF / MP4 の再生速度
    scale=4,                     # PNG / GIF / MP4 の拡大倍率
    tif_mode="raw",              # "raw"(状態コード, 解析用) / "rgb"(着色)

    save_conditions=True,        # 実行条件・乱数シード・結果を {name}_conditions.txt に保存
    add_timestamp=False,         # True で name に日時を付ける(前回の出力を上書きしない)
)


if __name__ == "__main__":
    sim = initialize(INIT, PHYSICS)
    run(sim, OUTPUT)
