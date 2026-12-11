"""まとめて実行する仕組み(simulation/batch.py)のテスト。

1. 1 回ずつ順に実行した場合と並列の場合で、各回の結果が完全に一致する
2. 失敗した回は記録され、ほかの回は最後まで終わる(順に / 並列 の両方)
3. 結果は cases の順番に並ぶ
4. --workers の読み取り
"""
import contextlib
import hashlib
import io
import unittest
from dataclasses import replace

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import cases as golden_cases
from simulation.batch import cli_workers, run_cases
from simulation.candidates.field import FieldAttach
from simulation.main import initialize


def sim_run(case):
    """T1 を短く計算し、最終状態の要約を返す(並列で子プロセスへ送るため、モジュールの外側で定義)。"""
    init, make_physics = golden_cases()["t1_metropolis"]
    actions = [FieldAttach(case["kappa"], "scale", target="dstripe2")] if case["kappa"] else []
    sim = initialize(replace(init, rng_seed=case["seed"]), make_physics(actions=actions), verbose=False)
    sim.run(case["steps"])
    s = sim.state
    digest = hashlib.sha1(s.crystal.tobytes() + s.grid.tobytes() + s.particle_state.tobytes()).hexdigest()
    return {"seed": case["seed"], "kappa": case["kappa"], "crystal": int((s.crystal != 0).sum()), "hash": digest}


def maybe_fail(case):
    if case["fail"]:
        raise RuntimeError(f"わざと失敗 {case['i']}")
    return {"i": case["i"]}


CASES = [{"seed": s, "kappa": k, "steps": 150} for k in (0.0, 2.0) for s in (1, 2, 3)]


def quiet(func, *args, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kw)


class TestBatch(unittest.TestCase):
    def test_serial_equals_parallel(self):
        serial, info1 = quiet(run_cases, sim_run, CASES, workers=1)
        parallel, info2 = quiet(run_cases, sim_run, CASES, workers=3)
        self.assertEqual(serial, parallel)
        self.assertEqual(len({r["hash"] for r in serial}), len(CASES))     # 回ごとに違う結果
        self.assertEqual((info1["mode"], info2["mode"]), ("serial", "parallel"))
        self.assertEqual((info1["failed"], info2["failed"]), (0, 0))
        self.assertGreaterEqual(info2["processes_used"], 2)

    def test_failures_recorded(self):
        cases = [{"i": i, "fail": i in (1, 4)} for i in range(6)]
        for workers in (1, 2):
            with self.subTest(workers=workers):
                rows, info = quiet(run_cases, maybe_fail, cases, workers=workers)
                self.assertEqual([r and r["i"] for r in rows], [0, None, 2, 3, None, 5])
                self.assertEqual((info["ok"], info["failed"]), (4, 2))
                self.assertEqual([f["index"] for f in info["failures"]], [1, 4])
                self.assertIn("わざと失敗 4", info["failures"][1]["error"])

    def test_cli_workers(self):
        self.assertEqual(cli_workers(16, []), 16)
        self.assertEqual(cli_workers(16, ["weak", "--workers", "4"]), 4)
        self.assertEqual(cli_workers(16, ["--workers=1"]), 1)
        with self.assertRaises(ValueError):
            cli_workers(16, ["--workers", "0"])


if __name__ == "__main__":
    unittest.main()
