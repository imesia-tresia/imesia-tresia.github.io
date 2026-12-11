"""作用点 "diffusion.direction"(H2)の作用候補(ver1.3.03)。

どれも付着・脱離の確率やエネルギーには触れず、粒子が「どの向きに動くか」だけを変える。
重みは 4 方向(actions.DIRECTION_VECTORS の順)。4 つが等しければ基準の乱数で選んだ向きがそのまま使われ、
作用専用の乱数も使わない(= その粒子については基準 Tresia と同じ動き)。

    UniformDrift   (A) 一様な向きの偏り。Imesia = 向き u と強さ ε
    CrystalAffinity(B) 結晶への寄り付き。Imesia = 「結晶の近くへ」(模様・種類によらない)
    RelationGuide  (C) 着地先の誘導。Imesia = 関係表 R(d)(candidates/relation.py)

B と C は移動先 q ごとに値 q_d を求め、重み w_d = exp(κ q_d) とする。
    B: q_d = (q の周り 8 方向の結晶の数) / 8        0 〜 1
    C: q_d = s · Σ_e R(e) c(q + e) / Σ|R|          -1 〜 1
    ふさがった移動先(盤面の外・粒子・結晶)は q_d = 0(重み 1)。動けない確率を基準から変えないため。
B と C の κ が同じでも作用の強さが同じとは限らない(q_d の範囲も分布も違う)。比べるときは作用ログを使う。

作用ログ(sim.action_logs[label]): 呼ばれた回数、作用した回数(重みが等しくなかった回数)、
到着の偏り = Σ(重みで選んだときの q_d の期待値 − 一様に選んだときの期待値)。補助的な記録で、物理量ではない。

速さ: 拡散の間は結晶が変わらないので、結晶から作る地図はステップごとに 1 回だけ計算して使い回す。
"""
import math

import numpy as np

from simulation.actions import DIRECTION_VECTORS, Action
from simulation.candidates.relation import (
    NEIGHBORS8, check_relation, relation_field, relation_from_pattern, relation_match,
)
from simulation.config import SPECIES_NAME


def _log(sim, label, active, q, weights):
    log = sim.action_logs.setdefault(label, {"calls": 0, "active": 0, "sum_bias": 0.0})
    log["calls"] += 1
    if active:
        log["active"] += 1
        log["sum_bias"] += float((weights * q).sum() / weights.sum() - q.mean())


class _FieldGuide(Action):
    """B と C の共通部分: 移動先の値 q_d から重み exp(κ q_d) を作る。"""
    hooks = ("diffusion.direction",)

    def __init__(self, kappa, label=None):
        self.kappa = float(kappa)
        self.label = label
        self._cache_key = None
        self._field = None

    def _field_for(self, sim):
        key = (id(sim), sim.step_count)
        if key != self._cache_key:
            self._field = self.make_field(sim.state.crystal)
            self._cache_key = key
        return self._field

    def make_field(self, crystal):
        raise NotImplementedError

    def value(self, field, r, c, species):
        raise NotImplementedError

    def diffusion_direction(self, weights, ctx, sim):
        if self.kappa == 0:
            return weights
        field = self._field_for(sim)
        state = sim.state
        n_rows, n_cols = state.crystal.shape
        r, c = ctx.y, ctx.x
        q = np.zeros(len(DIRECTION_VECTORS))
        for k, (dx, dy) in enumerate(DIRECTION_VECTORS):
            nr, nc = r + dy, c + dx
            if 0 <= nr < n_rows and 0 <= nc < n_cols and state.grid[nr, nc] == 0 and state.crystal[nr, nc] == 0:
                q[k] = self.value(field, nr, nc, ctx.species)
        active = bool(np.any(q != 0))
        if active:
            weights = weights * np.exp(self.kappa * q)
        _log(sim, self.name(), active, q, weights)
        return weights


class CrystalAffinity(_FieldGuide):
    """(B) 結晶への寄り付き: 周りに結晶の多い移動先へ寄る。模様・粒子の種類によらない。"""

    def make_field(self, crystal):
        rel = {d: 1.0 for d in NEIGHBORS8}
        field, _ = relation_field((crystal != 0).astype(float), rel)
        return field / len(NEIGHBORS8)

    def value(self, field, r, c, species):
        return field[r, c]

    def name(self):
        return self.label or f"CrystalAffinity(κ={self.kappa:g})"


class RelationGuide(_FieldGuide):
    """(C) 着地先の誘導: 移動先の周りの結晶との関係が、関係表 R に合う向きへ寄る。

    relation: 関係表 {(dx, dy): 値}。target を指定すると、その模様から自動で作る(relation_from_pattern)。
    """

    def __init__(self, kappa, relation=None, target=None, label=None):
        super().__init__(kappa, label)
        if (relation is None) == (target is None):
            raise ValueError("relation か target のどちらか一方を指定する")
        self.target = target if not callable(target) else getattr(target, "__name__", "custom")
        self.relation = check_relation(relation if relation is not None else relation_from_pattern(target))

    def make_field(self, crystal):
        field, norm = relation_field(crystal, self.relation)
        return field / norm

    def value(self, field, r, c, species):
        return species * field[r, c]

    def name(self):
        src = f"target={self.target}" if self.target else "relation"
        return self.label or f"RelationGuide(κ={self.kappa:g}, {src})"


class UniformDrift(Action):
    """(A) 一様な向きの偏り: 重み exp(ε · s_k · (d·u))。

    angle_deg: 向き u(+x 軸から反時計回り)。species_sign: 種類ごとの符号(例 {"A": 1, "B": -1} で逆向き)。
    """
    hooks = ("diffusion.direction",)

    def __init__(self, epsilon, angle_deg=0.0, species_sign=None, label=None):
        self.epsilon = float(epsilon)
        self.angle_deg = float(angle_deg)
        self.species_sign = dict(species_sign or {"A": 1.0, "B": 1.0})
        self.label = label
        a = math.radians(self.angle_deg)
        self._proj = np.array([dx * math.cos(a) + dy * math.sin(a) for dx, dy in DIRECTION_VECTORS])

    def diffusion_direction(self, weights, ctx, sim):
        if self.epsilon == 0:
            return weights
        sign = self.species_sign[SPECIES_NAME[ctx.species]]
        return weights * np.exp(self.epsilon * sign * self._proj)

    def name(self):
        return self.label or f"UniformDrift(ε={self.epsilon:g}, {self.angle_deg:g}°)"


class RelationObserver(Action):
    """観察用(作用しない): 付着を試すときの、関係表 R との合い具合を記録する。

    付着の確率 p はそのまま返す。記録するのは Σp、Σp·q_R、試行の数。
    Σp·q_R / Σp は「付着する粒子の、R との合い具合の期待値」。
    p は [0, 1] に切ってから記録する(ver1.3.04 から。付着の作用の後に置けば、実際に使われる確率での値になる)。
    作用のリストの中の位置で、どの段階の確率を見るかが決まる。
    """
    hooks = ("attach.probability",)

    def __init__(self, relation=None, target=None, label="observer"):
        if (relation is None) == (target is None):
            raise ValueError("relation か target のどちらか一方を指定する")
        self.relation = check_relation(relation if relation is not None else relation_from_pattern(target))
        self.label = label

    def attach_probability(self, p, event, sim):
        q = relation_match(sim.state.crystal, event.y, event.x, event.species, self.relation)
        pc = min(1.0, max(0.0, p))
        log = sim.action_logs.setdefault(self.label, {"n": 0, "sum_p": 0.0, "sum_pq": 0.0})
        log["n"] += 1
        log["sum_p"] += pc
        log["sum_pq"] += pc * q
        return p
