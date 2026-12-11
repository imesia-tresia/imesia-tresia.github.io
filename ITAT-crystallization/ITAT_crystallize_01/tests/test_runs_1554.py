"""studies/runs_1554(ver1.3.07.08)の読み戻しと結合のテスト。合否だけを確かめる。data/runs_1554 がなければ飛ばす。"""
import sys
import unittest
from pathlib import Path

import numpy as np

import helpers  # noqa: F401

STUDY = Path(__file__).resolve().parents[1] / "studies" / "runs_1554"
sys.path.insert(0, str(STUDY))
import analyse_runs as ar  # noqa: E402
from simulation.analysis.order import classify  # noqa: E402

HAVE = all(d.exists() for _, d in ar.EXPS.values())


@unittest.skipUnless(HAVE, "data/runs_1554(ver1.3.03〜1.3.06 の出力)がない")
class TestRuns(unittest.TestCase):
    def test_load_runs_count_and_keys(self):
        runs = ar.load_runs()
        self.assertEqual(len(runs), 1554)
        self.assertEqual(len({(r["version"], r["condition"], r["seed"]) for r in runs}), 1554)
        self.assertEqual({r["version"] for r in runs}, set(ar.EXPS))
        self.assertTrue(all(Path(r["path"]).exists() for r in runs[::50]))

    def test_read_crystal_matches_summary(self):
        """読み戻した結晶の数と D(向きの確認を兼ねる)が summary.csv と一致する(各版の最初の 3 回)。"""
        runs = ar.load_runs()
        for ver in ar.EXPS:
            for r in [x for x in runs if x["version"] == ver][:3]:
                cr = ar.read_crystal(r["path"])
                self.assertEqual(cr.shape, (100, 100))
                self.assertTrue(set(np.unique(cr)) <= {-1, 0, 1})
                self.assertEqual(int((cr != 0).sum()), int(r["s_crystal"]))
                o = classify(cr)
                self.assertAlmostEqual(round(o["dd"] - o["du"], 3), float(r["s_D"]), places=6)

    def test_old_version_not_left_on_path(self):
        ar.read_crystal(ar.load_runs()[0]["path"])
        self.assertFalse(any(Path(p).name == "ver1.3.06" for p in sys.path))

    def test_join_audit(self):
        rows = [{k: v for k, v in r.items() if k != "path"} for r in ar.load_runs()]
        ar.join_audit(rows)
        self.assertTrue(all(r["m_full4"] == r["m_full4"] for r in rows))      # すべて対応がつく(nan がない)


if __name__ == "__main__":
    unittest.main()
