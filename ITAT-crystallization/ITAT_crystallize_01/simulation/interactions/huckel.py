r"""擬似拡張ヒュッケル則による相互作用表の生成。

ペアエネルギー(負ほど安定):

    ε_ij(d) = R(r)·K·(α_i + α_j)/2  +  C·q_i·q_j·T(d)

    第1項(共有結合的な項, Wolfsberg–Helmholz 型)
        R(r) = exp(-(r-1)/decay)  … 距離 r で減衰する等方的な重なり
        α_i  … 粒子種ごとのサイトエネルギー(負で結合的)
        → AB は必ず AA と BB の平均になるので、「どちらが並ぶか」には効かない。
          結晶全体の結合の強さと、A/B どちらが付きやすいかを決める。

    第2項(イオン的な項)
        q_i  … 粒子種の電荷(A=+1, B=-1)
        T(d) = cos²θ·σ[shell] + sin²θ·π[shell]
               θ は結合方向 d と軌道軸(angle_deg)のなす角(p 軌道の Slater–Koster 型)
        → T > 0 の方向は AB が安定(交互に並ぶ)
          T < 0 の方向は AA/BB が安定(同種が並ぶ)
          T = 0 の方向は並び方を気にしない
        → 並び方(模様)はこの項だけで決まる。

軌道軸 angle_deg: 数学の角度(+x 軸 = 右 から反時計回り)。
    0 = 横, 90 = 縦, +45 = / (右上がり), -45 (= 135) = \ (右下がり)
    ※ ver1.1.04 までの axis_deg(0 = 縦, +45 = \)とは基準も向きも違うので、名前を変えてある。
       旧値からの換算: angle_deg = axis_deg - 90(180° ずらしても同じ向き)
    また first / second シェルは縦横の結合しか持たないので、±45° では cos²θ = sin²θ となり
    方向の区別が消える。斜めの模様には diagonal シェルが必要(dstripe2 プリセット参照)。

生成される表は config.select_interactions() と同じ形式なので、
PhysicsConfig.interactions にそのまま渡せる。
"""
import math
from dataclasses import dataclass, field, replace

from simulation.config import SHELL_VECTORS


@dataclass
class HuckelParams:
    shells: list = field(default_factory=lambda: ["first"])

    # 共有結合的な項
    alpha: dict = field(default_factory=lambda: {"A": -2.5, "B": -2.5})
    K: float = 1.0
    decay: float = 1.0

    # イオン的な項
    charge: dict = field(default_factory=lambda: {"A": 1.0, "B": -1.0})
    C: float = 7.5
    angle_deg: float = 0.0           # 軌道軸の向き(数学の角度: 0 = 横, 90 = 縦, 45 = /)
    sigma: dict = field(default_factory=lambda: {"first": 1.0})  # 軌道軸に沿った方向
    pi: dict = field(default_factory=lambda: {"first": 1.0})     # 軌道軸に垂直な方向


def overlap_T(vector, shell, p: HuckelParams):
    dx, dy = vector
    r = math.hypot(dx, dy)
    phi = math.radians(p.angle_deg)
    cos_theta = (dx * math.cos(phi) + dy * math.sin(phi)) / r
    c2 = cos_theta ** 2
    return c2 * p.sigma.get(shell, 0.0) + (1 - c2) * p.pi.get(shell, 0.0)


def pair_energy(a, b, vector, shell, p: HuckelParams):
    r = math.hypot(*vector)
    covalent = math.exp(-(r - 1) / p.decay) * p.K * (p.alpha[a] + p.alpha[b]) / 2
    ionic = p.C * p.charge[a] * p.charge[b] * overlap_T(vector, shell, p)
    return round(covalent + ionic, 10)


def huckel_interactions(p: HuckelParams):
    """HuckelParams から相互作用表(shell -> 方向 -> {vector, AA, AB, BB})を作る。"""
    unknown = [s for s in p.shells if s not in SHELL_VECTORS]
    if unknown:
        raise ValueError(f"未知の shell {unknown}。選べるのは {list(SHELL_VECTORS)}")

    table = {}
    for shell in p.shells:
        table[shell] = {}
        for name, vec in SHELL_VECTORS[shell].items():
            table[shell][name] = {
                "vector": vec,
                "AA": pair_energy("A", "A", vec, shell, p),
                "AB": pair_energy("A", "B", vec, shell, p),
                "BB": pair_energy("B", "B", vec, shell, p),
            }
    return table


# ---------------------------------------------------------------------------
# 模様ごとのプリセット(■=A, □=B。図は画面の見た目どおり: 上が y の大きい側)
# ---------------------------------------------------------------------------
#  checker    vstripe    hstripe    vstripe2   hstripe2   checker2   dstripe2   dstripe2r
#  ■□■□      ■□■□      ■■■■      ■■□□      ■■■■      ■■□□      ■■□□      ■■□□
#  □■□■      ■□■□      □□□□      ■■□□      ■■■■      ■■□□      □■■□      ■□□■
#  ■□■□      ■□■□      ■■■■      ■■□□      □□□□      □□■■      □□■■      □□■■
#  □■□■      ■□■□      □□□□      ■■□□      □□□□      □□■■      ■□□■      □■■□
#                                                                  ( \ 向き)  ( / 向き)
HUCKEL_PRESETS = {
    # 縦も横も交互
    "checker": HuckelParams(
        sigma={"first": 1.0}, pi={"first": 1.0},
    ),
    # 縦方向(軌道軸)は同種, 横方向は交互 → 縦縞
    "vstripe": HuckelParams(
        angle_deg=90, sigma={"first": -1.0}, pi={"first": 1.0},
    ),
    # 軌道軸を横(0°)にする → 横縞
    "hstripe": HuckelParams(
        angle_deg=0, sigma={"first": -1.0}, pi={"first": 1.0},
    ),
    # 縦方向は同種, 横方向は第1近接を気にせず第2近接で交互 → 二列縦縞(AABB)
    "vstripe2": HuckelParams(
        shells=["first", "second"], angle_deg=90,
        sigma={"first": -1.0, "second": 0.0},
        pi={"first": 0.0, "second": 1.0},
    ),
    "hstripe2": HuckelParams(
        shells=["first", "second"], angle_deg=0,
        sigma={"first": -1.0, "second": 0.0},
        pi={"first": 0.0, "second": 1.0},
    ),
    # 第1近接は並び方を気にせず、第2近接は縦横とも交互 → 2×2 市松
    # 注意: ペア相互作用だけでは「斜め二列縞」とエネルギーが完全に同じになるため、
    #       2×2 市松と斜め縞のドメインが混ざる
    #       → run.py の CLUSTERS に ClusterTerm(shape=(2, 2), K>0) を入れて区別する
    "checker2": HuckelParams(
        shells=["first", "second"],
        sigma={"first": 0.0, "second": 1.0},
        pi={"first": 0.0, "second": 1.0},
    ),
    # 斜め二列縞。45° の向きは diagonal シェルにしかないので必須
    #   (first / second だけで angle_deg=45 にすると cos²=sin²=0.5 で等方的になり、向きが決まらない)
    #   first   : 並び方を気にしない(縞の境界で同種・異種が半々になるため)
    #   second  : 縦横とも交互
    #   diagonal: 軌道軸に沿った斜め (σ) は同種, 垂直な斜め (π) は交互
    # angle_deg=-45 → (1, -1) 方向(画面で \)に縞が伸びる
    "dstripe2": HuckelParams(
        shells=["first", "second", "diagonal"], angle_deg=-45,
        sigma={"first": 0.0, "second": 1.0, "diagonal": -1.0},
        pi={"first": 0.0, "second": 1.0, "diagonal": 1.0},
    ),
    # angle_deg=45 → (1, 1) 方向(画面で /)に縞が伸びる
    "dstripe2r": HuckelParams(
        shells=["first", "second", "diagonal"], angle_deg=45,
        sigma={"first": 0.0, "second": 1.0, "diagonal": -1.0},
        pi={"first": 0.0, "second": 1.0, "diagonal": 1.0},
    ),
}


def huckel_preset(name, **overrides):
    """プリセットを取り出し、一部だけ変えたいときは keyword で上書きする。

    例: huckel_preset("vstripe", C=5.0, alpha={"A": -3.0, "B": -2.0})
    """
    if "axis_deg" in overrides:
        raise ValueError(
            "axis_deg は ver1.1.05 で angle_deg(数学の角度: 0 = 横, 90 = 縦, 45 = /)に変わった。"
            f" 換算: angle_deg = axis_deg - 90 = {overrides['axis_deg'] - 90}"
        )
    if name not in HUCKEL_PRESETS:
        raise ValueError(f"未知のプリセット {name}。選べるのは {list(HUCKEL_PRESETS)}")
    return replace(HUCKEL_PRESETS[name], **overrides)
