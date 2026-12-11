r"""結晶の並び方(模様)を数値化する。

結晶内の結合について、種の積 q_i·q_j(同種 +1, 異種 -1)の平均を方向・距離別に取る:
    h1 : 横方向 距離1 (1, 0),   v1 : 縦方向 距離1 (0, 1)
    h2 : 横方向 距離2 (2, 0),   v2 : 縦方向 距離2 (0, 2)
    du : 斜め / 方向 (1, 1),    dd : 斜め \ 方向 (1, -1)
    (ベクトルは数学の (dx, dy): x 右, y 上)
理想的な模様はそれぞれ決まった値になるので、最も近いものを判定結果とする。

classify は結晶全体の平均なので、模様の違うドメインが混ざると値が打ち消し合う。
domain_fractions は結晶を小さな窓に区切って窓ごとに判定し、模様ごとの割合を返す。
"""
import numpy as np

KEYS = ("h1", "v1", "h2", "v2", "du", "dd")
VECTORS = {"h1": (1, 0), "v1": (0, 1), "h2": (2, 0), "v2": (0, 2),
           "du": (1, 1), "dd": (1, -1)}

# (h1, v1, h2, v2, du, dd)
SIGNATURES = {
    "checker": (-1, -1, 1, 1, 1, 1),
    "vstripe": (-1, 1, 1, 1, -1, -1),     # 縦縞: 縦に同種, 横に交互
    "hstripe": (1, -1, 1, 1, -1, -1),     # 横縞
    "vstripe2": (0, 1, -1, 1, 0, 0),      # 二列縦縞
    "hstripe2": (1, 0, 1, -1, 0, 0),      # 二行横縞
    "checker2": (0, 0, -1, -1, 0, 0),     # 2×2 市松
    "checker3": (1 / 3, 1 / 3, -1 / 3, -1 / 3, 1 / 9, 1 / 9),   # 3×3 市松
    "dstripe2": (0, 0, -1, -1, -1, 1),    # 斜め二列縞 \ 向き(checker2 と斜め以外は同じ)
    "dstripe2r": (0, 0, -1, -1, 1, -1),   # 斜め二列縞 / 向き
    "segregated": (1, 1, 1, 1, 1, 1),     # A と B が別々に固まる
    "disordered": (0, 0, 0, 0, 0, 0),
}


def _corr(crystal, dr, dc):
    """配列の (dr, dc) だけ離れた結晶ペアの相関。負の向きにも対応するため両側を切り出す。"""
    n_rows, n_cols = crystal.shape
    a = crystal[max(0, -dr): n_rows - max(0, dr), max(0, -dc): n_cols - max(0, dc)]
    b = crystal[max(0, dr): n_rows - max(0, -dr), max(0, dc): n_cols - max(0, -dc)]
    mask = (a != 0) & (b != 0)
    n = int(mask.sum())
    if n == 0:
        return float("nan"), 0
    return float(np.mean(a[mask] * b[mask])), n


def bond_correlations(crystal):
    result = {}
    for key, (dx, dy) in VECTORS.items():
        # 配列は crystal[r, c] = crystal[y, x] なので (dr, dc) = (dy, dx)
        result[key], result[f"n_{key}"] = _corr(crystal, dy, dx)
    return result


def classify(crystal):
    corr = bond_correlations(crystal)
    vec = np.array([corr[k] for k in KEYS])
    if np.any(np.isnan(vec)):
        return {"pattern": None, "distance": None, **corr}

    distances = {
        name: float(np.linalg.norm(vec - np.array(sig)))
        for name, sig in SIGNATURES.items()
    }
    best = min(distances, key=distances.get)
    return {"pattern": best, "distance": distances[best], **corr}


def format_order(order):
    if order["pattern"] is None:
        return "pattern=None"
    return (
        f"pattern={order['pattern']:<10} dist={order['distance']:.2f} "
        + " ".join(f"{k}={order[k]:+.2f}" for k in KEYS)
    )


def domain_fractions(crystal, window=8, min_fill=0.75):
    """結晶を window × window の窓に区切り、窓ごとに classify した結果の割合。

    窓は window // 2 ずつずらして置く(半分ずつ重なる)。

    結晶サイトが窓の min_fill 以上を占める窓だけを数える(結晶の縁や隙間の多い窓は除く)。
    戻り値: ({模様名: 割合}, 数えた窓の数)。割合の大きい順。
    """
    n_rows, n_cols = crystal.shape
    counts = {}
    n = 0
    stride = max(1, window // 2)
    for r0 in range(0, n_rows - window + 1, stride):
        for c0 in range(0, n_cols - window + 1, stride):
            block = crystal[r0:r0 + window, c0:c0 + window]
            if np.count_nonzero(block) < min_fill * window * window:
                continue
            pattern = classify(block)["pattern"]
            if pattern is None:
                continue
            counts[pattern] = counts.get(pattern, 0) + 1
            n += 1
    fractions = {k: v / n for k, v in sorted(counts.items(), key=lambda kv: -kv[1])} if n else {}
    return fractions, n


def format_domains(fractions, n, window=8):
    if not n:
        return f"domains ({window}x{window}): 判定できる窓なし"
    parts = " / ".join(f"{k} {v:.0%}" for k, v in fractions.items())
    return f"domains ({window}x{window}, {n} 窓): {parts}"
