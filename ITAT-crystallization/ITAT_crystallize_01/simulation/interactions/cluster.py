"""多体(クラスター)相互作用。

ペア相互作用(huckel.py / config.select_interactions)に加えて、
複数サイトの組(クラスター)全体にかかるエネルギーを足す。

    E_cluster = -K · Π s_i    (s = +1: A, -1: B。クラスター内の全サイトが結晶のときだけ)

    K > 0 : 積が +1 になる並び(B の数が偶数)を安定化
    K < 0 : 積が -1 になる並び(B の数が奇数)を安定化

代表例
    4 体 (2×2): ClusterTerm(shape=(2, 2), K=3.0)
        2×2 市松では全ての 2×2 窓で積 = +1、斜め二列縞では全て -1 になる。
        ペア相互作用ではこの 2 つのエネルギーが完全に一致するので、
        2×2 市松を選ぶにはこの項が必要。
    9 体 (3×3): ClusterTerm(shape=(3, 3), K=...)
        サイト数が奇数なので、A と B を入れ替えると積の符号が反転する。
        つまり A/B 対称性を破る項になる(A 寄り/B 寄りの窓を好む)ことに注意。

任意の形も offsets で指定できる(数学の (dx, dy): x 右, y 上):
    ClusterTerm(offsets=((0, 0), (1, 0), (0, 1)), K=1.0)   # L 字の 3 体(原点・右・上)
"""
from dataclasses import dataclass


@dataclass
class ClusterTerm:
    shape: tuple = (2, 2)            # (横, 縦) = (x 方向の幅, y 方向の高さ) の長方形ブロック
    K: float = 1.0
    offsets: tuple | None = None     # 指定するとこちらが優先(任意形状)
    name: str = ""

    def sites(self):
        """クラスターのサイト。数学の (dx, dy)。"""
        if self.offsets is not None:
            return [tuple(o) for o in self.offsets]
        w, h = self.shape
        return [(i, j) for i in range(w) for j in range(h)]

    def label(self):
        if self.name:
            return self.name
        if self.offsets is not None:
            return f"{len(self.offsets)}-body"
        w, h = self.shape
        return f"{w * h}-body ({w}x{h})"


def compile_clusters(terms):
    """各項を (K, [その他のサイトの相対座標のリスト] × 注目サイトがクラスター内のどこにいるか) に変換。

    注目サイト (x, y) を含むクラスターは、(x, y) がクラスターの k 番目のサイトに
    当たる配置ごとに 1 つずつある。そのときの他のサイトの相対位置を前計算しておく。
    """
    compiled = []
    for term in terms:
        # 数学の (dx, dy) → 内部の配列 (dr, dc) = (dy, dx)
        sites = [(dy, dx) for dx, dy in term.sites()]
        if len(set(sites)) != len(sites) or len(sites) < 2:
            raise ValueError(f"クラスターのサイトが不正: {sites}")
        placements = []
        for kr, kc in sites:
            others = tuple((sr - kr, sc - kc) for sr, sc in sites if (sr, sc) != (kr, kc))
            placements.append(others)
        compiled.append((float(term.K), tuple(placements)))
    return compiled


def cluster_energy(crystal, r, c, particle, compiled):
    """配列の (r, c) に particle を置いたとき、(r, c) を含む完成したクラスターのエネルギーの和。"""
    if not compiled:
        return 0.0
    n_rows, n_cols = crystal.shape
    energy = 0.0
    for K, placements in compiled:
        for others in placements:
            prod = particle
            for dr, dc in others:
                nr = r + dr
                nc = c + dc
                if nr < 0 or nr >= n_rows or nc < 0 or nc >= n_cols:
                    prod = 0
                    break
                s = crystal[nr, nc]
                if s == 0:
                    prod = 0
                    break
                prod *= s
            if prod:
                energy -= K * prod
    return energy


def describe_clusters(terms):
    if not terms:
        return "clusters: none"
    return "clusters: " + ", ".join(f"{t.label()} K={t.K:+g}" for t in terms)
