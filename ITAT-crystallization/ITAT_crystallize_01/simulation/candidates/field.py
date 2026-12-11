"""絶対座標型の Imesia: 盤面の座標に固定した模様 T(x, y)(ver1.3.05)。

T は配列 [y, x](配列の [r, c])で、+1 =「そこは A であってほしい」、-1 =「B であってほしい」、0 = 指定なし。
R(関係表、candidates/relation.py)が「隣とどういう関係か」を書いた、場所によらない情報なのに対し、
T は「どこに何があるか」を書いた、空間そのものに貼りついた情報で、模様の向きだけでなく位相まで指定する。
T は「望ましい配置」であって、現実側(Tresia)のエネルギーではない。

    pattern_field(target, shape)   既存の模様(SEED_PATTERNS)を盤面の絶対座標 (x, y) = (列, 行) で評価する
    random_field(shape, seed)      ±1 がちょうど半分ずつの固定ランダム配列(seed を固定すれば常に同じ)
    FieldAttach  (H6)              q = s · T(x, y) に応じて付着の確率を変える(形は attach.py と同じ)
    FieldObserver(H6, 作用しない)  付着する粒子の T との合い具合の期待値 Σp·q / Σp を記録する
    FieldQ                         T の q だけ(観察用。detach.DetachObserver などに渡す)
    field_match(crystal, field, exclude)  結晶が T とどれだけ合っているか(s·T の平均)
"""
import numpy as np

from simulation.actions import Action
from simulation.candidates.attach import _AttachModulation
from simulation.core.state import SEED_ALIASES, SEED_PATTERNS


def pattern_field(target, shape):
    """target(SEED_PATTERNS の名前か f(x, y) -> bool)を盤面の絶対座標で評価した ±1 の配列 [y, x]。"""
    func = target if callable(target) else SEED_PATTERNS[SEED_ALIASES.get(target, target)]
    y, x = np.indices(shape)
    return np.where(func(x, y), 1, -1).astype(np.int8)


def random_field(shape, seed=20261126):
    """+1 と -1 がちょうど半分ずつ(マス数が奇数なら +1 が 1 つ多い)の固定ランダム配列。"""
    n = shape[0] * shape[1]
    values = np.where(np.arange(n) < (n + 1) // 2, 1, -1).astype(np.int8)
    np.random.default_rng(seed).shuffle(values)
    return values.reshape(shape)


def _check_field(field):
    field = np.asarray(field)
    if field.ndim != 2 or not np.isin(field, (-1, 0, 1)).all():
        raise ValueError("T は -1 / 0 / +1 の 2 次元配列")
    if not field.any():
        raise ValueError("T がすべて 0")
    return field.astype(np.int8)


class _FieldSource:
    """target(模様の名前・関数)か field(配列)のどちらかから、盤面の大きさに合った T を用意する。"""

    def _init_field(self, target, field):
        if (target is None) == (field is None):
            raise ValueError("target か field のどちらか一方を指定する")
        self.target = target if not callable(target) else getattr(target, "__name__", "custom")
        self._target_func = target
        self._field = None if field is None else _check_field(field)

    def field_for(self, shape):
        if self._field is None or self._field.shape != tuple(shape):
            if self._target_func is None:
                raise ValueError(f"T の大きさ {self._field.shape} が盤面 {tuple(shape)} と違う")
            self._field = pattern_field(self._target_func, tuple(shape))
        return self._field

    def q_at(self, x, y, species, sim):
        """q = s·T(x, y)(T = 0 の場所は 0)。"""
        return species * int(self.field_for(sim.state.crystal.shape)[y, x])

    def source_name(self):
        return f"target={self.target}" if self.target else "field"


class FieldAttach(_FieldSource, _AttachModulation):
    """(絶対座標型) 付着しようとする場所の T と粒子の種類が合うかで、付着の確率を変える。

    q = s · T(x, y)(+1 / -1、T = 0 の場所は 0)。form は attach.py と同じ:
        "scale"   : p' = p·exp(κ q)       合う場所で増やし、合わない場所で減らす(1 を超えた分は切られる)
        "suppress": p' = p·exp(κ(q - 1))  合わない場所だけ e^{-2κ} 倍に抑える
    作用ログも attach.py と同じ項目。
    """

    def __init__(self, kappa, form="scale", target=None, field=None, label=None):
        _AttachModulation.__init__(self, kappa, form, label)
        self._init_field(target, field)

    def name(self):
        return self.label or f"FieldAttach(κ={self.kappa:g}, {self.form}, {self.source_name()})"


class FieldObserver(_FieldSource, Action):
    """観察用(作用しない): 付着を試すときの、T との合い具合 q = s·T(x, y) を記録する。

    p は [0, 1] に切ってから記録する。作用のリストの中の位置で、どの段階の確率を見るかが決まる。
    """
    hooks = ("attach.probability",)

    def __init__(self, target=None, field=None, label="field_observer"):
        self._init_field(target, field)
        self.label = label

    def attach_probability(self, p, event, sim):
        q = self.q_at(event.x, event.y, event.species, sim)
        pc = min(1.0, max(0.0, p))
        log = sim.action_logs.setdefault(self.label, {"n": 0, "sum_p": 0.0, "sum_pq": 0.0})
        log["n"] += 1
        log["sum_p"] += pc
        log["sum_pq"] += pc * q
        return p


class FieldQ(_FieldSource):
    """観察用などに単独で使う、絶対座標型 T の q。"""

    def __init__(self, target=None, field=None):
        self._init_field(target, field)


def field_match(crystal, field, exclude=None):
    """結晶(exclude の場所を除く)の s·T の平均。-1 〜 1。結晶がなければ nan。"""
    mask = crystal != 0
    if exclude is not None:
        mask &= ~exclude
    if not mask.any():
        return float("nan")
    return float(np.mean(crystal[mask] * field[mask]))
