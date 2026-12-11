"""O|Imesia⟩ の作用を、基準 Tresia の決まった場所(作用点)に差し込むための枠組み(ver1.3.06)。

ここにあるのは「どこに・どんな形の値で差し込めるか」だけで、作用の中身(Imesia の情報構造や
O の具体形)は決めない。作用の候補は Action を継承して、担当する作用点のメソッドだけを書く。

作用点(hook)と、受け渡す値
    "diffusion.direction"  拡散で動く向きの重み(4 つ、DIRECTION_VECTORS の順)
                           基準は 4 つとも 1(等確率)。重みが等しいままなら基準と同じ向きを使う
    "adsorption"           溶液粒子が ADSORBED になる確率の配列(盤面全体、float)
                           基準は「粒子があり、第 1 近接に結晶がある」で 1、それ以外は 0
    "attach.probability"   付着の確率(既存の摂動をかけた後、[0, 1] に切る前)
    "detach.probability"   脱離の確率(同上)
    "detach.destination"   脱離した粒子の状態 ADSORBED / FREE(return_to_solution=True のときだけ)
                           注意: 次のステップの "adsorption" で状態は決め直される。効くのは
                           その間の拡散(adsorbed_mobile=False のとき)と、"adsorption" と組み合わせた場合

作用のない作用点は呼ばれない。作用がひとつもなければ基準 Tresia と完全に同じ計算になる。

乱数
    基準 Tresia は sim.rng だけを使い、作用があってもその消費量は変わらない。
    作用に伴う乱数(重み付きの向きの選択、0 < 確率 < 1 の吸着の判定、作用自身の乱数)は
    sim.action_rng(hook) を使う。作用点ごとに別の乱数列で、同じ seed から決まる。

座標は数学の xy(x 右, y 上)。配列は state.crystal[y, x]。
"""
from dataclasses import dataclass

import numpy as np

from simulation.config import DIRECTIONS

HOOKS = (
    "diffusion.direction",
    "adsorption",
    "attach.probability",
    "detach.probability",
    "detach.destination",
)

# DIRECTIONS(配列の (dr, dc))を数学の (dx, dy) にしたもの。diffusion.direction の重みはこの順
DIRECTION_VECTORS = tuple((dc, dr) for dr, dc in DIRECTIONS)


def method_name(hook):
    return hook.replace(".", "_")


@dataclass
class DirectionContext:
    """diffusion.direction の文脈: いま動こうとしている粒子。"""
    x: int
    y: int
    species: int        # +1 (A) / -1 (B)
    state: int          # FREE / ADSORBED
    step: int


@dataclass
class AdsorptionContext:
    """adsorption の文脈: 盤面全体の配列(書き換えないこと)。"""
    has_particle: np.ndarray    # 溶液粒子がある
    touching: np.ndarray        # 第 1 近接に結晶がある
    step: int


@dataclass
class DestinationContext:
    """detach.destination の文脈: 脱離した粒子。"""
    x: int
    y: int
    species: int
    direct_contact: int     # 脱離前の第 1 近接の結晶の数
    step: int


class Action:
    """作用(O|Imesia⟩ の実装候補)の基底クラス。

    hooks に担当する作用点の名前を並べ、その作用点のメソッド(名前の "." を "_" にしたもの)を書く。
    メソッドは値を受け取り、作用後の値を返す。担当しない作用点のメソッドは書かなくてよい。
        diffusion_direction(weights, ctx, sim) -> weights(長さ 4、非負、和 > 0)
        adsorption(prob, ctx, sim)             -> prob(盤面と同じ形の配列、0〜1)
        attach_probability(p, event, sim)      -> p
        detach_probability(p, event, sim)      -> p
        detach_destination(state, ctx, sim)    -> ADSORBED / FREE
    作用の中で乱数が必要なら sim.action_rng(作用点の名前) を使う(sim.rng は使わない)。
    作用ログを残すなら sim.action_logs(辞書)に書く。
    """
    hooks = ()
    label = None

    def name(self):
        return self.label or type(self).__name__

    def describe(self):
        params = ", ".join(f"{k}={v!r}" for k, v in vars(self).items() if not k.startswith("_"))
        return f"{type(self).__name__}({params})"


def build_hook_table(actions):
    """作用点ごとの作用のリスト。名前やメソッドの誤りはここで止める。"""
    table = {hook: [] for hook in HOOKS}
    for action in actions:
        if not action.hooks:
            raise ValueError(f"{action.name()}: hooks が空")
        for hook in action.hooks:
            if hook not in table:
                raise ValueError(f"{action.name()}: 未知の作用点 {hook!r}。選べるのは {HOOKS}")
            if not callable(getattr(action, method_name(hook), None)):
                raise ValueError(f"{action.name()}: 作用点 {hook!r} のメソッド {method_name(hook)} がない")
            table[hook].append(action)
    return table


def describe_actions(actions):
    if not actions:
        return "actions: none"
    return "actions: " + ", ".join(f"{a.name()} {list(a.hooks)}" for a in actions)
