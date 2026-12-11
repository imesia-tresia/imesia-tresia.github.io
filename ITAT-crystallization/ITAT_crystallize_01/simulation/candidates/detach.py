"""作用点 "detach.probability"(H8)の作用候補と、脱離の観察(ver1.3.06)。

脱離を試す結晶粒子の、今いる場所での合い具合 q に応じて脱離の確率 p を変える。移動・吸着・付着には触れない。
q の求め方は H6(attach.py / field.py)と共有する。
    RelationDetach  Imesia = 関係表 R。q = s·Σ_e R(e) c(q + e) / Σ|R|(その場所自身は含まない)  -1 〜 1
    FieldDetach     Imesia = 絶対座標型 T。q = s·T(x, y)                                     ±1

作用の形(form)
    "protect"(保護型、主): p' = p · exp(−κ(1 + q))   合う粒子ほど溶けにくくする。q = −1 は基準のまま。
                           p' ≤ p で、[0, 1] で切られない。R では q = 0 も e^{−κ} だけ溶けにくくなる。
    "scale"  (増減型、副): p' = p · exp(−κ q)         合う粒子は溶けにくく、合わない粒子は溶けやすくする。
                           1 を超えた分は切られる(engine が [0, 1] に切る。回数を作用ログに記録)。
作用ログの項目は attach.py と同じ(n は脱離の試行の数)。

DetachObserver(作用しない): 脱離の試行と、実際に脱離した粒子を q ごとに記録する。
    作用点 "detach.probability" で、試行の数と確率の和を q ごとに記録する(p は [0, 1] に切ってから)。
    作用のリストの中の位置で、どの段階の確率を見るかが決まる(作用の前に置けば作用前の p、後に置けば p')。
    count_outcome=True なら、作用点 "detach.destination"(脱離した直後)で、実際に脱離した粒子を q ごとに数える。
        溶けた粒子が溶液に戻る設定(dissolution.return_to_solution = True、既定)のときだけ呼ばれる。
        脱離の判定と粒子の取り除きの間に盤面は変わらず、R の q はその場所自身を含まないので、試行のときと同じ q になる。
    sim.action_logs[label] = {
        "n": 試行の数, "sum_p": Σp, "sum_pq": Σp·q, "n_detached": 実際に脱離した数(数えないときは None),
        "hist": {q: [試行の数, Σp, 実際に脱離した数]},   q は小数 6 桁に丸めた値
    }
"""
from simulation.actions import Action
from simulation.candidates.attach import _ProbabilityModulation, _RelationQ
from simulation.candidates.field import _FieldSource

DETACH_FORMS = ("protect", "scale")


class _DetachModulation(_ProbabilityModulation):
    hooks = ("detach.probability",)
    FORM_COEF = {"protect": (-1.0, -1.0), "scale": (0.0, -1.0)}
    default_form = "protect"

    def detach_probability(self, p, event, sim):
        return self._modulate(p, event, sim)


class RelationDetach(_RelationQ, _DetachModulation):
    """関係表 R との合い具合に応じて脱離の確率を変える。"""

    def __init__(self, kappa, form="protect", relation=None, target=None, label=None):
        _DetachModulation.__init__(self, kappa, form, label)
        self._init_relation(relation, target)

    def name(self):
        return self.label or f"RelationDetach(κ={self.kappa:g}, {self.form}, {self.source_name()})"


class FieldDetach(_FieldSource, _DetachModulation):
    """絶対座標型 T との合い具合 q = s·T(x, y) に応じて脱離の確率を変える。"""

    def __init__(self, kappa, form="protect", target=None, field=None, label=None):
        _DetachModulation.__init__(self, kappa, form, label)
        self._init_field(target, field)

    def name(self):
        return self.label or f"FieldDetach(κ={self.kappa:g}, {self.form}, {self.source_name()})"


class DetachObserver(Action):
    """観察用(作用しない): 脱離の試行と、実際に脱離した粒子を q ごとに記録する。

    source: q を求めるもの(q_at(x, y, species, sim) を持つ。例 field.FieldQ、attach.RelationQ)。
    """

    def __init__(self, source, label="det_observer", count_outcome=True):
        self.source = source
        self.label = label
        self.count_outcome = count_outcome
        self.hooks = ("detach.probability", "detach.destination") if count_outcome else ("detach.probability",)

    def _log(self, sim):
        return sim.action_logs.setdefault(self.label, {
            "n": 0, "sum_p": 0.0, "sum_pq": 0.0,
            "n_detached": 0 if self.count_outcome else None, "hist": {}})

    def _q(self, x, y, species, sim):
        return round(float(self.source.q_at(x, y, species, sim)), 6)

    def detach_probability(self, p, event, sim):
        q = self._q(event.x, event.y, event.species, sim)
        pc = min(1.0, max(0.0, p))
        log = self._log(sim)
        log["n"] += 1
        log["sum_p"] += pc
        log["sum_pq"] += pc * q
        h = log["hist"].setdefault(q, [0, 0.0, 0])
        h[0] += 1
        h[1] += pc
        return p

    def detach_destination(self, state, ctx, sim):
        q = self._q(ctx.x, ctx.y, ctx.species, sim)
        log = self._log(sim)
        log["n_detached"] += 1
        log["hist"].setdefault(q, [0, 0.0, 0])[2] += 1
        return state

    def name(self):
        return self.label
