"""関係表 R(d): 粒子どうしの望ましい関係を、方向ごとに書いた Imesia の情報構造(ver1.3.03)。

R は {(dx, dy): 値} の辞書(数学の座標、x 右, y 上)。
    値 > 0 : 方向 (dx, dy) の隣が「同種」であることを望む
    値 < 0 : 「異種」であることを望む
    |値|   : その関係の重要さ
    書かない方向(または 0): その方向については何も望まない(作用の対象外)

R は粒子どうしの「望ましい関係」を記述する値であって、現実側(Tresia)のエネルギーや結合の強さではない。
エネルギーの表とは独立に決めてよく、エネルギーとして書けるかどうかは、結果の解析の段階で調べる。

合い具合: 種類 s の粒子を場所 q に置いたとき
    q_R = Σ_e R(e) · s · c(q + e) / Σ_e |R(e)|        c = 結晶(A=+1, B=-1, なし=0)
    -1 〜 +1。関係を指定した方向に結晶がなければ 0。
"""
import numpy as np

from simulation.core.state import SEED_ALIASES, SEED_PATTERNS

NEIGHBORS8 = tuple((dx, dy) for dy in (1, 0, -1) for dx in (-1, 0, 1) if (dx, dy) != (0, 0))


def relation_from_pattern(target, offsets=NEIGHBORS8, period_max=24):
    """既知の模様から関係表を作る: R(d) = その模様の方向 d の相関 Γ(d)(|Γ| > 0 の方向だけ)。

    target は SEED_PATTERNS の名前か、関数 f(x, y) -> bool(True が A)。
    """
    func = target if callable(target) else SEED_PATTERNS[SEED_ALIASES.get(target, target)]
    n = 2 * period_max
    y, x = np.indices((n, n))
    t = np.where(func(x, y), 1, -1)
    relation = {}
    for dx, dy in offsets:
        u = np.where(func(x + dx, y + dy), 1, -1)
        g = float((t * u).mean())
        if abs(g) > 1e-9:
            relation[(dx, dy)] = round(g, 12)
    return relation


def check_relation(relation):
    rel = {tuple(map(int, k)): float(v) for k, v in relation.items() if v != 0}
    if not rel:
        raise ValueError("関係表 R が空")
    if (0, 0) in rel:
        raise ValueError("関係表 R に (0, 0) は入れられない")
    return rel


def relation_field(crystal, relation):
    """盤面全体の S(q) = Σ_e R(e) · c(q + e)(配列 [y, x])と、正規化の Σ|R|。

    種類 s の粒子の合い具合は s · S(q) / Σ|R|。盤面の外は結晶なし。
    """
    n_rows, n_cols = crystal.shape
    field = np.zeros((n_rows, n_cols))
    c = crystal.astype(float)
    for (dx, dy), w in relation.items():
        dr, dc = dy, dx         # 数学の (dx, dy) → 配列 (dr, dc)
        # field[r, c] += w * crystal[r + dr, c + dc]
        r0, r1 = max(0, -dr), min(n_rows, n_rows - dr)
        c0, c1 = max(0, -dc), min(n_cols, n_cols - dc)
        field[r0:r1, c0:c1] += w * c[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
    return field, sum(abs(w) for w in relation.values())


def relation_match(crystal, r, c, species, relation):
    """1 か所だけの合い具合(配列の (r, c) に species を置いたとき)。"""
    n_rows, n_cols = crystal.shape
    total = 0.0
    for (dx, dy), w in relation.items():
        nr, nc = r + dy, c + dx
        if 0 <= nr < n_rows and 0 <= nc < n_cols:
            total += w * species * crystal[nr, nc]
    return total / sum(abs(w) for w in relation.values())
