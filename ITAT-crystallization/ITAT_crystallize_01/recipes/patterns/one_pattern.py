"""one_pattern.py: patterns.md の模様を 1 つ選び、画面で見ながら育てる。

実行例:
    python recipes/patterns/one_pattern.py checker2
    python recipes/patterns/one_pattern.py dstripe2r --kT 3
    python recipes/patterns/one_pattern.py mixed --seed 5 --steps 20000 --no-show

模様の名前: checker, vstripe, hstripe, vstripe2, hstripe2, checker2, dstripe2, dstripe2r, mixed
設定は patterns.md の「共通の設定」と同じ(既定は kT=4、乱数シード 1、10000 ステップ)。
出力: recipes/patterns/output/single/(画像と実行条件ファイル)
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataclasses import replace

from patterns_all import BASE_INIT, BASE_OUTPUT, PATTERNS, make_settings  # noqa: E402
from simulation.main import initialize  # noqa: E402
from simulation.runner import run  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="patterns.md の模様を 1 つ育てる")
    parser.add_argument("pattern", choices=list(PATTERNS))
    parser.add_argument("--kT", type=float, default=4.0)
    parser.add_argument("--seed", type=int, default=1, help="乱数シード")
    parser.add_argument("--steps", type=int, default=BASE_OUTPUT.steps)
    parser.add_argument("--no-show", action="store_true", help="画面に表示せずに計算する")
    args = parser.parse_args()

    _, physics, output = make_settings({"pattern": args.pattern, "kT": args.kT})
    init = replace(BASE_INIT, rng_seed=args.seed)
    output = replace(output, steps=args.steps, show=not args.no_show, progress_every=1000,
                     output_dir=BASE_OUTPUT.output_dir / "single",
                     name=f"{args.pattern}_kT{args.kT:g}_seed{args.seed}")
    run(initialize(init, physics), output)


if __name__ == "__main__":
    main()
