"""保存と実行条件ファイルのテスト(一時フォルダに書き出す)。"""
import json
import re
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence

import helpers  # noqa: F401
from simulation.config import InitConfig, OutputConfig, PhysicsConfig
from simulation.main import initialize
from simulation.runner import run


class TestOutput(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, init=None, **kw):
        out = OutputConfig(steps=25, show=False, progress_every=0, output_dir=self.dir, **kw)
        sim = initialize(init or InitConfig(rng_seed=4), PhysicsConfig(), verbose=False)
        run(sim, out)
        return sim

    def test_tif_and_json_roundtrip(self):
        sim = self._run(save_tif=True, record_every=10)
        with Image.open(self.dir / "run_raw.tif") as im:
            frames = [np.array(p) for p in ImageSequence.Iterator(im)]
        meta = json.loads((self.dir / "run_raw.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["steps"], [0, 10, 20, 25])        # 最後のステップも記録
        self.assertEqual(len(frames), len(meta["steps"]))
        last = np.flipud(frames[-1]).astype(int) - 2             # arr[y, x] に戻す
        self.assertTrue(np.array_equal(last, sim.state.display()))

    def test_png_step_info(self):
        self._run(save_png=True)
        with Image.open(self.dir / "run_final.png") as im:
            self.assertEqual(im.text["step"], "25")

    def test_conditions_file(self):
        sim = self._run(init=InitConfig())                       # シード自動生成
        text = (self.dir / "run_conditions.txt").read_text(encoding="utf-8")
        seed = int(re.search(r"乱数シード : (\d+)", text).group(1))
        self.assertEqual(seed, sim.rng_seed)
        self.assertIn("(自動生成)", text)
        self.assertIn("[結果]", text)
        self.assertIn("steps: 25", text)

    def test_timestamp_name(self):
        self._run(add_timestamp=True)
        names = [p.name for p in self.dir.iterdir()]
        self.assertTrue(any(re.match(r"run_\d{8}-\d{6}_conditions\.txt", n) for n in names))

    def test_no_conditions(self):
        self._run(save_conditions=False)
        self.assertEqual(list(self.dir.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
