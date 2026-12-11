"""作用点 "attach.probability"(H6)の作用候補(ver1.3.04)と、確率への作用の共通部分(ver1.3.06 で整理)。

付着を試す粒子の、その場所での値 q に応じて付着の確率 p を変える。拡散・吸着・脱離には触れない。

    RelationAttach (C6) Imesia = 関係表 R(d)。q = s·Σ_e R(e) c(q + e) / Σ|R|   -1 〜 1
    ContactAttach  (B6) 対照。q = (周り 8 方向の結晶の数) / 8(模様・種類によらない)  0 〜 1

作用の形(form)
    "suppress"(抑制型): p' = p · exp(κ(q − 1))   p' ≤ p。合わない付着ほど抑える。[0, 1] で切られない。
                         q = 0(関係を指定した方向に結晶がない、または打ち消し合う)も e^{-κ} で抑えられる。
    "scale"   (増減型): p' = p · exp(κ q)         合う付着を増やし、合わない付着を減らす。1 を超えた分は切られる。

H6 の対照 B6 は、H2 の B(結晶への寄り付き)とは別の作用で、H6 の中での対照としてだけ使う。

作用ログ(sim.action_logs[label])は補助的な記録で、物理量ではない。
    n        : 呼ばれた回数(試行)              n_p0     : 元の確率が 0 だった回数
    active   : 係数が 1 でなかった回数          sum_q, n_q0 : q の和、q = 0 の回数
    sum_mod  : 切る前の変調量 ln(p_raw / p) の和(p > 0 の試行だけ。= ln(係数))
    sum_dp   : 実際の確率の変化 p' − p の和(p' は [0, 1] に切った後)
    clip_hi / clip_lo : p_raw > 1 / p_raw < 0 で切られた回数

共通部分(ver1.3.06): q の求め方(_RelationQ / _ContactQ、field.py の _FieldSource)と、確率の変え方
(_ProbabilityModulation)を分け、H6(付着)と H8(脱離、detach.py)で同じ q を使えるようにした。
係数は exp(κ(a + b·q))。(a, b) は形ごとに FORMS で決める。
"""
import math

from simulation.actions import Action
from simulation.candidates.relation import (
    NEIGHBORS8, check_relation, relation_from_pattern, relation_match,
)

FORMS = ("suppress", "scale")


def _clip(p):
    return min(1.0, max(0.0, p))


# ---------------------------------------------------------------------------
# q の求め方(粒子の種類 species を場所 (x, y) に置いたときの合い具合)
# ---------------------------------------------------------------------------
class _RelationQ:
    """関係表 R との合い具合 q = s·Σ_e R(e) c(q + e) / Σ|R|(-1 〜 1)。その場所自身は含まない。"""

    def _init_relation(self, relation, target):
        if (relation is None) == (target is None):
            raise ValueError("relation か target のどちらか一方を指定する")
        self.target = target if not callable(target) else getattr(target, "__name__", "custom")
        self.relation = check_relation(relation if relation is not None else relation_from_pattern(target))

    def q_at(self, x, y, species, sim):
        return relation_match(sim.state.crystal, y, x, species, self.relation)

    def source_name(self):
        return f"target={self.target}" if self.target else "relation"


class _ContactQ:
    """周り 8 方向の結晶の数 / 8(0 〜 1)。模様・種類によらない。"""

    def q_at(self, x, y, species, sim):
        crystal = sim.state.crystal
        n_rows, n_cols = crystal.shape
        n = 0
        for dx, dy in NEIGHBORS8:
            r, c = y + dy, x + dx
            if 0 <= r < n_rows and 0 <= c < n_cols and crystal[r, c] != 0:
                n += 1
        return n / len(NEIGHBORS8)


class RelationQ(_RelationQ):
    """観察用などに単独で使う、関係表 R の q。"""

    def __init__(self, relation=None, target=None):
        self._init_relation(relation, target)


# ---------------------------------------------------------------------------
# 確率の変え方
# ---------------------------------------------------------------------------
class _ProbabilityModulation(Action):
    """係数 exp(κ(a + b·q)) を確率に掛ける。(a, b) = self.FORM_COEF[form]。"""
    FORM_COEF = {"suppress": (-1.0, 1.0), "scale": (0.0, 1.0)}
    default_form = "suppress"

    def __init__(self, kappa, form=None, label=None):
        form = self.default_form if form is None else form
        if form not in self.FORM_COEF:
            raise ValueError(f"form は {tuple(self.FORM_COEF)} のどれか: {form!r}")
        self.kappa = float(kappa)
        self.form = form
        self.label = label

    def q_value(self, event, sim):
        return self.q_at(event.x, event.y, event.species, sim)

    def factor(self, q):
        a, b = self.FORM_COEF[self.form]
        return math.exp(self.kappa * (a + b * q))

    def _modulate(self, p, event, sim):
        if self.kappa == 0:
            return p
        q = float(self.q_value(event, sim))
        f = self.factor(q)
        p_raw = p * f
        log = sim.action_logs.setdefault(self.name(), {
            "n": 0, "n_p0": 0, "active": 0, "sum_q": 0.0, "n_q0": 0,
            "sum_mod": 0.0, "sum_dp": 0.0, "clip_hi": 0, "clip_lo": 0})
        log["n"] += 1
        log["sum_q"] += q
        log["n_q0"] += q == 0
        log["active"] += f != 1.0
        if p > 0:
            log["sum_mod"] += math.log(f)
        else:
            log["n_p0"] += 1
        log["sum_dp"] += _clip(p_raw) - _clip(p)
        log["clip_hi"] += p_raw > 1
        log["clip_lo"] += p_raw < 0
        return p_raw


class _AttachModulation(_ProbabilityModulation):
    hooks = ("attach.probability",)

    def attach_probability(self, p, event, sim):
        return self._modulate(p, event, sim)


class RelationAttach(_RelationQ, _AttachModulation):
    """(C6) 関係表 R との合い具合に応じて付着の確率を変える。

    relation: 関係表 {(dx, dy): 値}。target を指定すると、その模様から自動で作る(relation_from_pattern)。
    """

    def __init__(self, kappa, form="suppress", relation=None, target=None, label=None):
        _AttachModulation.__init__(self, kappa, form, label)
        self._init_relation(relation, target)

    def name(self):
        return self.label or f"RelationAttach(κ={self.kappa:g}, {self.form}, {self.source_name()})"


class ContactAttach(_ContactQ, _AttachModulation):
    """(B6) 対照: 周り 8 方向の結晶の数 / 8 に応じて付着の確率を変える。模様・種類によらない。"""

    def name(self):
        return self.label or f"ContactAttach(κ={self.kappa:g}, {self.form})"
