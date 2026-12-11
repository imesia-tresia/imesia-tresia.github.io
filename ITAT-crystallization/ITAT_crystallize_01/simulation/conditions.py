"""実行条件の記録: 設定・乱数シード・環境・結果をテキストファイルにまとめる。

runner.run() が開始時に書き出し、終了時に結果を足して書き直す
(途中で止まっても、少なくとも条件は残る)。
"""
import dataclasses
import platform
from datetime import datetime
from importlib import metadata
from pathlib import Path

from simulation.interactions.cluster import describe_clusters
from simulation.interactions.energy import describe_interactions

PROGRAM_DIR = Path(__file__).resolve().parents[1]
PACKAGES = ("numpy", "matplotlib", "pillow", "imageio", "imageio-ffmpeg")


def conditions_path(output):
    return Path(output.output_dir) / f"{output.name}_conditions.txt"


def _versions():
    parts = [f"python {platform.python_version()}"]
    for name in PACKAGES:
        try:
            parts.append(f"{name} {metadata.version(name)}")
        except metadata.PackageNotFoundError:
            parts.append(f"{name} (なし)")
    return " / ".join(parts)


def _fields(obj, skip=()):
    """dataclass の各項目を「名前 = 値」の行にする。"""
    lines = []
    for f in dataclasses.fields(obj):
        if f.name in skip:
            continue
        lines.append(f"  {f.name} = {getattr(obj, f.name)!r}")
    return lines


def _perturbation(p):
    if hasattr(p, "describe"):
        return p.describe()
    params = ", ".join(f"{k}={v!r}" for k, v in vars(p).items())
    return f"{type(p).__name__}({params})"


def format_conditions(sim, output, started, result=None):
    init, physics = sim.init, sim.physics
    seed_note = "(指定)" if init is not None and init.rng_seed is not None else "(自動生成)"
    lines = [
        "# 実行条件",
        f"開始       : {started:%Y-%m-%d %H:%M:%S}",
        f"プログラム : {PROGRAM_DIR}",
        f"環境       : {_versions()}",
        f"乱数シード : {sim.rng_seed} {seed_note}",
        "  → InitConfig(rng_seed=この値) で同じ初期配置・同じ乱数列を再現できる",
        "",
        "[InitConfig]",
    ]
    lines += _fields(init) if init is not None else ["  (記録なし)"]

    lines += ["", "[PhysicsConfig]",
              f"  processes = {physics.processes!r}",
              f"  kinetics = {physics.kinetics!r}",
              f"  diffusion = {physics.diffusion!r}",
              f"  dissolution = {physics.dissolution!r}",
              f"  growth = {physics.growth!r}"]
    if physics.perturbations:
        lines.append("  perturbations =")
        lines += [f"    {_perturbation(p)}" for p in physics.perturbations]
    else:
        lines.append("  perturbations = []")
    if physics.actions:
        lines.append("  actions =   (O|Imesia⟩ の作用。[...] は作用点)")
        lines += [f"    {_perturbation(a)} {list(a.hooks)}" for a in physics.actions]
    else:
        lines.append("  actions = []")

    lines += ["", "[相互作用表] (dx, dy) は数学の座標(x 右, y 上)。エネルギーは負ほど安定",
              describe_interactions(physics.interactions),
              "", "[多体項]",
              f"  {describe_clusters(physics.clusters)}"]
    lines += [f"  {c!r}" for c in physics.clusters]

    lines += ["", "[OutputConfig]"]
    lines += _fields(output)

    lines += ["", "[結果]"]
    if result is None:
        lines.append("  (実行中、または途中で止まった)")
    else:
        lines += [f"  {k}: {v}" for k, v in result.items()]
    return "\n".join(lines) + "\n"


def write_conditions(sim, output, started, result=None):
    path = conditions_path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_conditions(sim, output, started, result), encoding="utf-8")
    return path
