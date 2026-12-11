r"""ユニットセル認識(ver1.3.07.01): 登録した理想の配置(セル)が、結晶の局所にどれだけあるかを調べる。観察用。

座標と向き
    結晶の配列は crystal[y, x](A = +1、B = −1、空 = 0)。y は上が大きい側で、保存する画像(上下反転して描く)と同じ向き。
    セルは「画像で見たとおり」に書いて登録する(1 行目 = 画像の一番上 = y の大きい側)。
    配列にするときは上下を反転する(cell_array)。向きの確認はテスト(SEED_PATTERNS との照合)と画像で行う。

認識の仕方
    セルの大きさ(高さ h × 幅 w)の窓を、盤の中のすべての位置に置く(端で回り込まない)。
    窓は 3 つに分ける: 完全(全部結晶)/ 欠損あり(結晶と空が混ざる)/ 空(結晶なし、数えない)。
    完全な窓を、セルを盤全体に敷き詰めた配置(位相ごと)と比べ、合った粒子の割合を位相ごとに求める。

位相(併進)
    セルを (ay, ax) だけずらして盤の原点から敷き詰めた配置 T_a[y, x] = cell[(y + ay) % h, (x + ax) % w] を「位相 a」とする。
    ずらしても同じ配置になるものは 1 つにまとめる(例: 市松は 2 つ、横縞 1 列は 2 つ)。
    位相は盤の絶対座標に対するもので、同じ位相の窓どうしは「並びがそろっている」。
    A/B の入れ替えは別の構造として扱わない。今のセルでは入れ替えは併進と同じなので、別の位相として現れる。
    回転は同じとみなさない(\ と / は別のセル)。

結果(match_cells の戻り値、窓の位置 (y0, x0) は窓の左下 = y・x の小さい角)
    n_complete / n_partial      : 完全な窓の数 / 欠損ありの窓の数(除外に触れる窓は含まない)
    n_excluded_windows          : 除外(シードなど)に触れる、結晶を含む窓の数
    n_exact / frac_exact        : どれかの位相に完全一致した窓の数 / 完全な窓の中での割合
    score_mean                  : 完全な窓ごとの「一番合う位相で合った粒子の割合」の平均
    mismatch_hist               : 完全な窓ごとの、一番合う位相で合わなかった粒子の数の分布(0 〜 h·w)
    coverage                    : 完全一致した窓に覆われた結晶粒子の割合(除外した粒子は分母に入れない)
    phase_counts                : 完全一致した窓の数(位相ごと)
    maps(return_maps=True のとき):
        complete [ny, nx] bool  : 完全な窓
        partial  [ny, nx] bool  : 欠損ありの窓
        scores   [n_phase, ny, nx] : 位相ごとの合った粒子の割合(完全な窓以外は nan)
        best_phase [ny, nx]     : 一番合う位相の番号(完全な窓以外は −1。同点は番号の小さい方)
        exact_phase [ny, nx]    : 完全一致した位相の番号(一致しなければ −1)
        covered  [H, W] int     : 完全一致した窓に覆われた粒子の、その位相の番号(覆われなければ −1、複数なら最初のもの)

位相の分布(phase_profile など)は ver1.3.07.02 で下に追加した。上の関数とその出力は変えていない。
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# 登録するセル(画像で見たとおり: 1 行目が画像の一番上)。名前は order.py / SEED_PATTERNS と同じにする。
# 登録は ver1.3.07.01 の 5 つ + ver1.3.07.03.5 の 3 つ = 基本 8 模様。checker3(周期 3)は保留。
CELLS_IMAGE = {
    "hstripe": ("1 列周期(横縞、1 行ごと)", [[1],
                                            [-1]]),
    "checker": ("市松", [[1, -1],
                        [-1, 1]]),
    "checker2": ("2×2 ブロック", [[1, 1, -1, -1],
                                 [1, 1, -1, -1],
                                 [-1, -1, 1, 1],
                                 [-1, -1, 1, 1]]),
    "dstripe2": (r"斜め \(1 行下がるごとに 1 つ右へずれる)", [[1, 1, -1, -1],
                                                          [-1, 1, 1, -1],
                                                          [-1, -1, 1, 1],
                                                          [1, -1, -1, 1]]),
    "dstripe2r": ("斜め /(1 行下がるごとに 1 つ左へずれる)", [[1, 1, -1, -1],
                                                         [1, -1, -1, 1],
                                                         [-1, -1, 1, 1],
                                                         [-1, 1, 1, -1]]),
    # ver1.3.07.03.5 で追加(基本 8 模様をそろえる)。上の 5 つは変えていない。
    "vstripe": ("縦しま(1 列ごと)", [[1, -1]]),
    "vstripe2": ("2×2 縦しま(2 列ごと)", [[1, 1, -1, -1]]),
    "hstripe2": ("2×2 横しま(2 行ごと)", [[-1],
                                         [-1],
                                         [1],
                                         [1]]),
}


def cell_array(rows_image):
    """画像の向きで書いたセル(1 行目 = 上)を、配列の向き [y, x](0 行目 = y の小さい側)にする。"""
    cell = np.asarray(rows_image, dtype=np.int8)
    if cell.ndim != 2 or not np.isin(cell, (-1, 1)).all():
        raise ValueError("セルは ±1 の 2 次元配列")
    return np.flipud(cell).copy()


def get_cell(cell):
    """名前(CELLS_IMAGE)か、配列の向きの ±1 配列を受け取り、配列の向きのセルを返す。"""
    if isinstance(cell, str):
        return cell_array(CELLS_IMAGE[cell][1])
    cell = np.asarray(cell, dtype=np.int8)
    if cell.ndim != 2 or not np.isin(cell, (-1, 1)).all():
        raise ValueError("セルは ±1 の 2 次元配列")
    return cell


def shifted(cell, ay, ax):
    h, w = cell.shape
    return cell[(np.arange(h)[:, None] + ay) % h, (np.arange(w)[None, :] + ax) % w]


def phases(cell):
    """ずらして違う配置になる位相 (ay, ax) の一覧(同じ配置になるものは最初の 1 つ)。"""
    cell = get_cell(cell)
    h, w = cell.shape
    seen, out = set(), []
    for ay in range(h):
        for ax in range(w):
            key = shifted(cell, ay, ax).tobytes()
            if key not in seen:
                seen.add(key)
                out.append((ay, ax))
    return out


def tile(cell, shape, phase=(0, 0)):
    """セルを位相 phase で盤 shape [H, W] に敷き詰めた ±1 配列。T[y, x] = cell[(y + ay) % h, (x + ax) % w]。"""
    cell = get_cell(cell)
    h, w = cell.shape
    y, x = np.indices(shape)
    return cell[(y + phase[0]) % h, (x + phase[1]) % w].astype(np.int8)


def minimal_rect_period(cell):
    """セルを敷き詰めた配置が、縦横に何マスずらすと元に戻るか(最小の長方形の周期 (py, px))。"""
    cell = get_cell(cell)
    h, w = cell.shape
    big = tile(cell, (2 * h, 2 * w))
    py = next(p for p in range(1, h + 1) if h % p == 0 and np.array_equal(big[p:p + h, :w], big[:h, :w]))
    px = next(p for p in range(1, w + 1) if w % p == 0 and np.array_equal(big[:h, p:p + w], big[:h, :w]))
    return py, px


def _window_sum(a, h, w):
    return sliding_window_view(a, (h, w)).sum(axis=(2, 3))


def match_cells(crystal, cell, exclude=None, return_maps=False):
    """結晶の中で、セル cell の大きさの窓ごとに、位相ごとの一致を調べる。結果は dict(上の説明)。

    exclude: 除外する場所(bool 配列 [H, W]、例 シード)。除外に触れる窓は数えず、n_excluded_windows に数える。
    """
    crystal = np.asarray(crystal)
    cell = get_cell(cell)
    h, w = cell.shape
    H, W = crystal.shape
    filled = crystal != 0
    ex = np.zeros_like(filled) if exclude is None else np.asarray(exclude, dtype=bool)

    n_filled = _window_sum(filled.astype(np.int32), h, w)
    touches_ex = _window_sum(ex.astype(np.int32), h, w) > 0
    has_crystal = n_filled > 0
    complete = (n_filled == h * w) & ~touches_ex
    partial = has_crystal & (n_filled < h * w) & ~touches_ex

    ph = phases(cell)
    scores = np.full((len(ph),) + complete.shape, np.nan)
    for k, a in enumerate(ph):
        same = (crystal == tile(cell, (H, W), a)) & filled
        s = _window_sum(same.astype(np.int32), h, w) / (h * w)
        scores[k][complete] = s[complete]

    n_complete = int(complete.sum())
    best_phase = np.full(complete.shape, -1, dtype=np.int32)
    exact_phase = np.full(complete.shape, -1, dtype=np.int32)
    covered = np.full((H, W), -1, dtype=np.int32)
    mismatch_hist = [0] * (h * w + 1)
    score_mean = float("nan")
    if n_complete:
        filled_scores = np.where(np.isnan(scores), -1.0, scores)
        best = filled_scores.argmax(axis=0)
        best_score = filled_scores.max(axis=0)
        best_phase[complete] = best[complete]
        exact = complete & (best_score >= 1.0 - 1e-12)
        exact_phase[exact] = best[exact]
        score_mean = float(best_score[complete].mean())
        miss = np.rint((1.0 - best_score[complete]) * h * w).astype(int)
        mismatch_hist = np.bincount(miss, minlength=h * w + 1).tolist()
        for y0, x0 in zip(*np.nonzero(exact)):
            block = covered[y0:y0 + h, x0:x0 + w]
            block[block < 0] = exact_phase[y0, x0]

    n_exact = int((exact_phase >= 0).sum())
    countable = filled & ~ex
    result = {
        "cell_shape": (h, w),
        "phases": ph,
        "n_complete": n_complete,
        "n_partial": int(partial.sum()),
        "n_excluded_windows": int((has_crystal & touches_ex).sum()),
        "n_exact": n_exact,
        "frac_exact": n_exact / n_complete if n_complete else float("nan"),
        "score_mean": score_mean,
        "mismatch_hist": mismatch_hist,
        "coverage": float(((covered >= 0) & countable).sum() / countable.sum()) if countable.any() else float("nan"),
        "phase_counts": {a: int((exact_phase == k).sum()) for k, a in enumerate(ph)},
    }
    if return_maps:
        result["maps"] = {"complete": complete, "partial": partial, "scores": scores,
                          "best_phase": best_phase, "exact_phase": exact_phase, "covered": covered}
    return result


def match_all(crystal, cells=None, exclude=None):
    """登録したすべてのセル(または cells に挙げた名前)について match_cells を行い、名前ごとの結果を返す。"""
    return {name: match_cells(crystal, name, exclude) for name in (cells or CELLS_IMAGE)}


def summary_row(results):
    """match_all の結果を、summary.csv に並べやすい 1 行(dict)にする。"""
    row = {}
    for name, r in results.items():
        row[f"uc_{name}_complete"] = r["n_complete"]
        row[f"uc_{name}_partial"] = r["n_partial"]
        row[f"uc_{name}_exact"] = r["n_exact"]
        row[f"uc_{name}_frac"] = round(r["frac_exact"], 4) if r["n_complete"] else ""
        row[f"uc_{name}_score"] = round(r["score_mean"], 4) if r["n_complete"] else ""
        row[f"uc_{name}_cover"] = round(r["coverage"], 4) if r["coverage"] == r["coverage"] else ""
    return row


def plot_match(crystal, cell, path, exclude=None, title=None):
    """左: 結晶(赤 A / 青 B)、右: 完全一致した窓に覆われた粒子を位相ごとに色分け(灰色 = 覆われない結晶)。上が y の大きい側。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    crystal = np.asarray(crystal)
    r = match_cells(crystal, cell, exclude, return_maps=True)
    cov = r["maps"]["covered"]
    img = np.ones(crystal.shape + (3,))
    img[crystal == 1] = (0.85, 0.1, 0.1)
    img[crystal == -1] = (0.1, 0.2, 0.9)
    colors = matplotlib.colormaps["tab10"]
    img2 = np.ones(crystal.shape + (3,))
    img2[crystal != 0] = (0.75, 0.75, 0.75)
    for k in range(len(r["phases"])):
        img2[cov == k] = colors(k % 10)[:3]
    name = cell if isinstance(cell, str) else "cell"
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    axes[0].imshow(img, origin="lower", interpolation="nearest")
    axes[0].set_title("crystal (red A / blue B)")
    axes[1].imshow(img2, origin="lower", interpolation="nearest")
    axes[1].set_title(f"{name}: exact windows by phase  frac={r['frac_exact']:.3f} cover={r['coverage']:.3f}")
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
    if title:
        fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)
    return r


# ---------------------------------------------------------------------------
# 位相の分布(ver1.3.07.02 で追加。上の関数と、その出力は変えていない)
# ---------------------------------------------------------------------------
def chance_exact(cell):
    """偶然の水準: ランダムな ±1 の盤で、1 つの完全な窓がどれかの位相に完全一致する確率 K / 2^N。

    条件: 空がなく、各マスが独立に A / B を 1/2 ずつ取る盤。N = セルのマス数、
    K = 位相の数(phases は同じ配列になるずれを 1 つにまとめてあるので、互いに異なる配列の数)。
    窓は重なり合うので、窓ごとの一致は独立ではない(平均は K / 2^N だが、ばらつきや隣どうしの関係はこの式からは出ない)。
    """
    cell = get_cell(cell)
    return len(phases(cell)) / 2 ** cell.size


def phase_distances(cell):
    """位相 0 の配置と各位相の配置が、セルの大きさの窓の中で何マス違うか(窓の位置によらない)。"""
    cell = get_cell(cell)
    base = shifted(cell, *phases(cell)[0])
    return [int((shifted(cell, *a) != base).sum()) for a in phases(cell)]


def flip_exact_theory(cell, r):
    """各マスを独立に確率 r で入れ替えた理想構造(位相 0)で、完全な窓が
    位相 0 に完全一致する確率 (1 − r)^N と、どれかの位相に完全一致する確率 Σ_k r^d_k (1 − r)^(N − d_k)。"""
    cell = get_cell(cell)
    n = cell.size
    d = phase_distances(cell)
    return (1 - r) ** n, sum(r ** dk * (1 - r) ** (n - dk) for dk in d)


def translation_phase(pattern, cell):
    """配置 pattern(±1、[y, x])が、セル cell をどれかの位相で敷き詰めた配置と同じなら、その位相の番号。違えば None。"""
    pattern = np.asarray(pattern)
    for k, a in enumerate(phases(cell)):
        if np.array_equal(pattern, tile(cell, pattern.shape, a)):
            return k
    return None


def phase_profile(result, tol=1e-12):
    """match_cells(..., return_maps=True) の結果から、位相ごとの分布を求める。最良の位相は使わない。

    窓ごとに「完全一致した位相の集合」を作る(scores が 1 の位相すべて)。
    戻り値(分母を名前に含めた)
        n_complete, n_exact                 : 完全な窓の数、どれかの位相に完全一致した窓の数
        frac_complete_of_crystal_windows    : 完全な窓 / 結晶を含む窓(完全 + 欠損あり)
        frac_exact                          : 位相をまとめた一致率 = n_exact / n_complete(match_cells と同じ)
        exact_per_complete[k]               : 位相 k に完全一致した窓 / 完全な窓
        share_of_exact[k]                   : 位相 k に完全一致した窓 / 完全一致した窓(n_exact)
        mean_score[k]                       : 完全な窓での、位相 k に合った粒子の割合の平均
        n_phases_exact                      : 完全一致が 1 つ以上ある位相の数
        top_share                           : share_of_exact の最大
        score_spread                        : mean_score の最大 − 最小(位相による差)
        n_multi_exact                       : 2 つ以上の位相に同時に完全一致した窓の数(今のセルでは 0 のはず)
        n_pairs                             : 上下左右に 1 マスずれた窓の組で、両方が完全一致したもの
        n_same_pairs, same_phase_frac       : そのうち、完全一致した位相の集合が共通の位相を持つ組の数 / 割合
        chance_exact                        : 偶然の水準 K / 2^N(chance_exact の条件のもとで)
    """
    maps = result["maps"]
    complete, scores = maps["complete"], maps["scores"]
    n_phase = scores.shape[0]
    exact_k = np.where(complete[None], np.nan_to_num(scores, nan=-1.0) >= 1.0 - tol, False)   # [k, ny, nx]
    n_set = exact_k.sum(axis=0)
    exact = n_set > 0
    n_complete, n_exact = int(complete.sum()), int(exact.sum())
    counts = exact_k.sum(axis=(1, 2))

    def pairs(a, b, ea, eb):
        both = ea & eb
        same = both & (a & b).any(axis=0)
        return int(both.sum()), int(same.sum())

    p1 = pairs(exact_k[:, :, :-1], exact_k[:, :, 1:], exact[:, :-1], exact[:, 1:])     # 横に 1 マス
    p2 = pairs(exact_k[:, :-1, :], exact_k[:, 1:, :], exact[:-1, :], exact[1:, :])     # 縦に 1 マス
    n_pairs, n_same = p1[0] + p2[0], p1[1] + p2[1]
    mean_score = [float(np.nanmean(scores[k][complete])) if n_complete else float("nan") for k in range(n_phase)]
    share = [float(c / n_exact) if n_exact else float("nan") for c in counts]
    h, w = result["cell_shape"]
    n_crys_windows = n_complete + result["n_partial"]
    return {
        "n_complete": n_complete,
        "n_exact": n_exact,
        "frac_complete_of_crystal_windows": n_complete / n_crys_windows if n_crys_windows else float("nan"),
        "frac_exact": n_exact / n_complete if n_complete else float("nan"),
        "exact_per_complete": [float(c / n_complete) if n_complete else float("nan") for c in counts],
        "share_of_exact": share,
        "mean_score": mean_score,
        "n_phases_exact": int((counts > 0).sum()),
        "top_share": max(share) if n_exact else float("nan"),
        "score_spread": (max(mean_score) - min(mean_score)) if n_complete else float("nan"),
        "n_multi_exact": int((n_set > 1).sum()),
        "n_pairs": n_pairs,
        "n_same_pairs": n_same,
        "same_phase_frac": n_same / n_pairs if n_pairs else float("nan"),
        "chance_exact": len(result["phases"]) / 2 ** (h * w),
    }


def match_profile(crystal, cell, exclude=None):
    """match_cells と phase_profile をまとめて行う。戻り値 (match_cells の結果, phase_profile の結果)。"""
    r = match_cells(crystal, cell, exclude, return_maps=True)
    return r, phase_profile(r)


# ---------------------------------------------------------------------------
# 隣への続き方、盤全体方式(ver1.3.07.03 で追加。上の関数と、その出力は変えていない)
# ---------------------------------------------------------------------------
DIRECTIONS = ("right", "left", "up", "down")      # 右 = x の大きい側、上 = y の大きい側(画像と同じ向き)


def _exact_sets(result, tol=1e-12):
    maps = result["maps"]
    return np.where(maps["complete"][None], np.nan_to_num(maps["scores"], nan=-1.0) >= 1.0 - tol, False)


def continuation_profile(result, tol=1e-12):
    """隣への続き方(主な指標): 完全一致した窓 w から見て、隣の窓も w と共通の位相で完全一致している割合。

    match_cells(..., return_maps=True) の結果を受け取る。窓ごとに「完全一致した位相の集合」を使い、1 つの位相は選ばない。
    向き d ごとに
        den[d]  = 完全一致した窓のうち、d の向きの隣の窓(1 マスずれた窓)が盤の中にあるものの数
        num[d]  = そのうち、隣の窓も完全一致し、位相の集合に共通のものがある数
        cont[d] = num[d] / den[d]
    cont_all = Σ num / Σ den(分母で重み付けした全体の値。4 つの値の単純平均ではない)。
    偶然の水準(単一の位相を前提にした理論値): 空がなく各マスが独立に A / B を 1/2 ずつ取る盤で、
        w がある位相で完全一致しているとき、隣の窓が同じ位相で完全一致する確率。重なる部分はすでに合っているので、
        新しく加わるマスだけが合えばよい: 左右 2^(−h)(新しい列 h マス)、上下 2^(−w)(新しい行 w マス)。
        chance_all はこれを実際の分母で重み付けした値。複数の位相が同時に成立する窓があると、実測はこれより高くなりうる
        (n_multi_exact も一緒に出す)。
    cont_c(隣の窓が完全な窓のときだけを分母にする版): 上の cont は、隣の窓に空が入ると続かないと数えるので、
        穴の多い結晶では並びが完全でも小さくなる(形の影響が混ざる)。cont_c は形の影響を分けて見るためのもの。
    """
    ek = _exact_sets(result, tol)
    ex = ek.any(axis=0)
    h, w = result["cell_shape"]
    pairs = {   # (w の側, 隣の側): 盤の中に隣がある組
        "right": (np.s_[:, :, :-1], np.s_[:, :, 1:]),
        "left": (np.s_[:, :, 1:], np.s_[:, :, :-1]),
        "up": (np.s_[:, :-1, :], np.s_[:, 1:, :]),
        "down": (np.s_[:, 1:, :], np.s_[:, :-1, :]),
    }
    comp = result["maps"]["complete"]
    num, den, cont, den_c, cont_c = {}, {}, {}, {}, {}
    for d, (a, b) in pairs.items():
        ea = ex[a[1:]]
        den[d] = int(ea.sum())
        num[d] = int((ea & (ek[a] & ek[b]).any(axis=0)).sum())
        cont[d] = num[d] / den[d] if den[d] else float("nan")
        den_c[d] = int((ea & comp[b[1:]]).sum())          # 隣の窓が完全な窓(空を含まない)のものだけ
        cont_c[d] = num[d] / den_c[d] if den_c[d] else float("nan")
    chance = {"right": 2.0 ** -h, "left": 2.0 ** -h, "up": 2.0 ** -w, "down": 2.0 ** -w}
    den_all = sum(den.values())
    return {
        "cont": cont, "num": num, "den": den,
        "cont_all": sum(num.values()) / den_all if den_all else float("nan"),
        "den_all": den_all,
        "chance": chance,
        "chance_all": sum(chance[d] * den[d] for d in den) / den_all if den_all else float("nan"),
        "n_multi_exact": int((ek.sum(axis=0) > 1).sum()),
        # 隣の窓が完全な窓のときだけ数える版(形の影響を分けるため)。分子は同じ。偶然の水準も同じ式。
        "cont_c": cont_c, "den_c": den_c,
        "cont_c_all": sum(num.values()) / sum(den_c.values()) if sum(den_c.values()) else float("nan"),
        "den_c_all": sum(den_c.values()),
        "chance_c_all": (sum(chance[d] * den_c[d] for d in den_c) / sum(den_c.values())
                         if sum(den_c.values()) else float("nan")),
    }


def global_phase_match(crystal, cell, exclude=None):
    """盤全体方式: セルを盤全体に 1 つの位相で敷き詰め、結晶のある場所だけで一致の割合を位相ごとに求める。

    M[k] = (位相 k の配置と同じ種類の結晶粒子の数) / (照合した結晶粒子の数 n_sites)。空の場所と exclude は照合しない。
    分母 n_sites はどの位相でも同じ(結晶粒子のすべて)。
    T を位相 k の配置としたときの粒子ごとの一致 m_abs(s·T の平均)と、M[k] = (1 + m_abs) / 2 の関係にある。
    粒子ごとの割り当てを見るだけで、形やつながりは見ない。
    """
    crystal = np.asarray(crystal)
    filled = crystal != 0
    if exclude is not None:
        filled &= ~np.asarray(exclude, dtype=bool)
    ph = phases(cell)
    n = int(filled.sum())
    vals = crystal[filled]
    m = [float((vals == tile(cell, crystal.shape, a)[filled]).mean()) if n else float("nan") for a in ph]
    best = int(np.argmax(m)) if n else -1
    return {
        "phases": ph, "n_sites": n, "M": m,
        "M_max": m[best] if n else float("nan"), "best_phase": best,
        "M_spread": (max(m) - min(m)) if n else float("nan"),
        "sd_single_random": 0.5 / np.sqrt(n) if n else float("nan"),   # ランダムな ±1 の盤で、1 つの位相の M の標準偏差
    }


def global_null(crystal, cell, exclude=None, n=200, seed=20261127):
    """盤全体方式の偶然の水準: 結晶の形と A / B の数はそのままに、A / B の場所だけをランダムに入れ替えた盤を n 枚作り、
    各盤の「最大の M(全位相の中の最大)」の分布を求める。位相を選ぶことによる上乗せも含まれる。

    形と組成を条件とした、並び方の偶然の一致の分布であり、形や組成がランダムかどうかを調べるものではない。
    乱数は解析用にこの関数の中で作る(seed を固定し、結果に記録する)。計算本体の乱数とは関係しない。
    戻り値: null_mean, null_sd, null_p95, null_max, frac_ge(入れ替え盤の最大の M が、実際の最大の M 以上だった割合), n, seed
    """
    crystal = np.asarray(crystal)
    filled = crystal != 0
    if exclude is not None:
        filled &= ~np.asarray(exclude, dtype=bool)
    vals = crystal[filled]
    if vals.size == 0:
        return {"null_mean": float("nan"), "null_sd": float("nan"), "null_p95": float("nan"),
                "null_max": float("nan"), "frac_ge": float("nan"), "n": n, "seed": seed}
    rng = np.random.default_rng(seed)
    perms = np.stack([rng.permutation(vals) for _ in range(n)])            # [n, n_sites]
    targets = np.stack([tile(cell, crystal.shape, a)[filled] for a in phases(cell)])   # [K, n_sites]
    mx = np.max([(perms == t[None]).mean(axis=1) for t in targets], axis=0)            # [n]
    observed = global_phase_match(crystal, cell, exclude)["M_max"]
    return {
        "null_mean": float(mx.mean()), "null_sd": float(mx.std()),
        "null_p95": float(np.quantile(mx, 0.95)), "null_max": float(mx.max()),
        "frac_ge": float((mx >= observed - 1e-12).mean()), "n": n, "seed": seed,
    }
