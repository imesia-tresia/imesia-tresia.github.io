"""フレームの記録と PNG / GIF / MP4 / TIF への保存。"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo

from simulation.analysis.order import classify
from simulation.visualization.render import RAW_CODES, to_raw, to_rgb


def wants_recording(output):
    return output.save_png or wants_frames(output)


def wants_frames(output):
    """途中のフレームまで必要な(= 動画系の)保存があるか。"""
    return output.save_gif or output.save_mp4 or output.save_tif


class FrameRecorder:
    def __init__(self, output):
        self.output = output
        self.frames = []
        self.steps = []
        self.counts = []
        self.orders = []
        self.initial = None   # (step, display)
        self.final = None

    def record(self, sim):
        self.frames.append(sim.state.display().astype(np.int8))
        self.steps.append(sim.step_count)
        self.counts.append(sim.state.counts())
        self.orders.append(classify(sim.state.crystal))

    def record_initial(self, sim):
        self.initial = (sim.step_count, sim.state.display().astype(np.int8))
        if wants_frames(self.output):
            self.record(sim)

    def maybe_record(self, sim):
        if not wants_frames(self.output):
            return
        if sim.step_count % self.output.record_every == 0:
            self.record(sim)

    def record_final(self, sim):
        """終了時の状態。record_every で割り切れない/途中で閉じた場合も最後のフレームを残す。"""
        self.final = (sim.step_count, sim.state.display().astype(np.int8))
        if wants_frames(self.output) and (not self.steps or self.steps[-1] != sim.step_count):
            self.record(sim)

    # ------------------------------------------------------------------
    def save(self):
        out = self.output
        out_dir = Path(out.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        saved = []

        if out.save_png:
            saved += self._save_png(out_dir)
        if self.frames:
            if out.save_gif:
                saved += self._save_gif(out_dir)
            if out.save_mp4:
                saved += self._save_mp4(out_dir)
            if out.save_tif:
                saved += self._save_tif(out_dir)
        return saved

    def _save_png(self, out_dir):
        out = self.output
        saved = []
        for label, snap in (("initial", self.initial), ("final", self.final)):
            if snap is None:
                continue
            step, display = snap
            path = out_dir / f"{out.name}_{label}.png"
            img = Image.fromarray(to_rgb(display, out.cmap, out.scale))
            # PNG のテキスト情報にステップ数を残す
            info = PngInfo()
            info.add_text("step", str(step))
            img.save(path, pnginfo=info)
            saved.append(path)
        return saved

    def _save_gif(self, out_dir):
        out = self.output
        path = out_dir / f"{out.name}.gif"
        images = [Image.fromarray(to_rgb(f, out.cmap, out.scale)) for f in self.frames]
        images[0].save(
            path,
            save_all=True,
            append_images=images[1:],
            duration=int(1000 / out.fps),
            loop=0,
        )
        return [path]

    def _save_mp4(self, out_dir):
        out = self.output
        try:
            import imageio.v2 as imageio
        except ImportError:
            print('MP4 を保存するには: pip install "imageio[ffmpeg]"  (MP4 はスキップしました)')
            return []

        path = out_dir / f"{out.name}.mp4"
        writer = imageio.get_writer(
            path,
            fps=out.fps,
            codec="libx264",
            quality=out.mp4_quality,
            pixelformat="yuv420p",   # Windows の標準プレーヤー等で再生できる形式
            macro_block_size=1,      # 勝手にリサイズさせない(偶数化は下で行う)
        )
        try:
            for f in self.frames:
                writer.append_data(_even_size(to_rgb(f, out.cmap, out.scale)))
        finally:
            writer.close()
        return [path]

    def _save_tif(self, out_dir):
        out = self.output
        path = out_dir / f"{out.name}_{out.tif_mode}.tif"
        if out.tif_mode == "raw":
            images = [Image.fromarray(to_raw(f)) for f in self.frames]
        elif out.tif_mode == "rgb":
            images = [Image.fromarray(to_rgb(f, out.cmap)) for f in self.frames]
        else:
            raise ValueError(f"未知の tif_mode: {out.tif_mode}")
        images[0].save(
            path,
            save_all=True,
            append_images=images[1:],
            compression="tiff_deflate",
        )

        # 各ページが何ステップ目か・状態コードの意味を横に保存
        meta = {
            "tif_mode": out.tif_mode,
            # 画像の向き: 1 行目 = 上(y が最大)。配列 [y, x] に戻すには np.flipud
            "orientation": "image rows top-to-bottom = y descending",
            "cmap": out.cmap,
            "codes": RAW_CODES if out.tif_mode == "raw" else None,
            "steps": self.steps,
            "counts": self.counts,
            "order": self.orders,
        }
        meta_path = path.with_suffix(".json")
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1),
                             encoding="utf-8")
        return [path, meta_path]


def _even_size(rgb):
    """H.264 (yuv420p) は縦横が偶数である必要があるので、奇数なら端を 1px 複製する。"""
    h, w = rgb.shape[:2]
    pad_h, pad_w = h % 2, w % 2
    if pad_h or pad_w:
        rgb = np.pad(rgb, ((0, pad_h), (0, pad_w), (0, 0)), mode="edge")
    return rgb
