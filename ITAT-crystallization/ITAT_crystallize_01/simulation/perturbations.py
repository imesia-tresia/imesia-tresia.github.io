"""確率に作用する摂動("魔法")。

エネルギーには触れず、結晶化・溶解の「確率そのもの」を書き換える。
エネルギーから決まる確率 p が計算されたあと、PhysicsConfig.perturbations に
並べた順に p = perturbation(p, event, sim) が適用され、最後に [0, 1] に切られる。

注意: metropolis モデルの確率は詳細つり合いを満たすが、摂動を入れると一般に
それが破れる(=非平衡な駆動になる)。それ自体が検証したい効果になりうる。

新しい摂動を作るときは Perturbation を継承して __call__ を書く。
event から使える情報:
    kind      "attach"(結晶化)/ "detach"(溶解)
    species   +1 (A) / -1 (B)
    x, y      場所(数学の座標: x 右, y 上。配列では state.crystal[y, x])
    energy    その場所での結合エネルギー(負ほど安定)
    same      第1近接にある同種の結晶粒子数
    diff      第1近接にある異種の結晶粒子数
    step      現在のステップ
sim からは sim.state(配列), sim.rng(乱数), sim.physics(設定)などが使える。
"""
import math
from dataclasses import dataclass


@dataclass
class Event:
    kind: str
    species: int
    x: int
    y: int
    energy: float
    same: int
    diff: int
    step: int


class Perturbation:
    """何もしない摂動(基底クラス)。"""
    targets = ("attach", "detach")

    def applies_to(self, event):
        return event.kind in self.targets

    def __call__(self, p, event, sim):
        return p


class ProbabilityNoise(Perturbation):
    """確率に乗算的なランダム揺らぎを加える。

    p → p · exp(σξ - σ²/2),  ξ ~ N(0, 1)
    (-σ²/2 の補正で、揺らぎを入れても p の平均は変わらない)
    """

    def __init__(self, sigma_attach=0.0, sigma_detach=0.0):
        self.sigma = {"attach": sigma_attach, "detach": sigma_detach}

    def __call__(self, p, event, sim):
        s = self.sigma[event.kind]
        if s == 0:
            return p
        return p * math.exp(s * sim.rng.standard_normal() - s * s / 2)


class PeriodicModulation(Perturbation):
    """確率を時間的に周期変調する。

    p → p · (1 + amplitude · sin(2π·step/period + phase))
    detach には phase_detach だけずらした位相を使う(既定は逆位相)。
    """

    def __init__(self, amplitude, period, targets=("attach", "detach"),
                 phase=0.0, phase_detach=math.pi):
        self.amplitude = amplitude
        self.period = period
        self.targets = tuple(targets)
        self.phase = {"attach": phase, "detach": phase + phase_detach}

    def __call__(self, p, event, sim):
        if not self.applies_to(event):
            return p
        w = 2 * math.pi * event.step / self.period + self.phase[event.kind]
        return p * (1 + self.amplitude * math.sin(w))
