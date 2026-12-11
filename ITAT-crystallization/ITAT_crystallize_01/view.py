"""保存したマルチページ TIF をスライダー付きで見るビューア。

    python view.py output/run_raw.tif

操作:
    スライダー        好きなステップへ移動
    スペース / ボタン  再生・一時停止
    ← / →            1 フレーム戻る / 進む
    Home / End        最初 / 最後へ
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
from PIL import Image, ImageSequence

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simulation.visualization.render import VMAX, VMIN  # noqa: E402


def load(path):
    path = Path(path)
    with Image.open(path) as im:
        frames = [np.array(page) for page in ImageSequence.Iterator(im)]

    meta_path = path.with_suffix(".json")
    meta = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    steps = meta.get("steps") or list(range(len(frames)))
    return frames, steps, meta


def main(path, fps=20):
    frames, steps, meta = load(path)
    is_raw = meta.get("tif_mode", "raw") == "raw" and frames[0].ndim == 2
    cmap = meta.get("cmap", "bwr")
    n = len(frames)

    def to_display(f):
        # raw は 状態コード(0..4) = display + 2 で保存されている
        return f.astype(np.int16) + VMIN if is_raw else f

    fig, ax = plt.subplots(figsize=(6, 6.6))
    fig.subplots_adjust(bottom=0.15)
    kw = dict(cmap=cmap, vmin=VMIN, vmax=VMAX) if is_raw else {}
    img = ax.imshow(to_display(frames[0]), interpolation="nearest", **kw)
    ax.set_xticks([])
    ax.set_yticks([])
    title = ax.set_title("")

    ax_slider = fig.add_axes([0.12, 0.05, 0.62, 0.03])
    slider = Slider(ax_slider, "frame", 0, n - 1, valinit=0, valstep=1)
    ax_btn = fig.add_axes([0.80, 0.035, 0.12, 0.06])
    button = Button(ax_btn, "Play")

    state = {"playing": False}

    def show(i):
        i = int(i)
        img.set_data(to_display(frames[i]))
        text = f"step = {steps[i]}   ({i + 1}/{n})"
        counts = meta.get("counts")
        if counts:
            c = counts[i]
            text += f"\ncrystal A={c.get('crystal_A', '-')}  B={c.get('crystal_B', '-')}"
        title.set_text(text)
        fig.canvas.draw_idle()

    slider.on_changed(show)

    def set_playing(flag):
        state["playing"] = flag
        button.label.set_text("Pause" if flag else "Play")
        fig.canvas.draw_idle()

    def toggle(_event=None):
        if not state["playing"] and slider.val >= n - 1:
            slider.set_val(0)   # 最後まで来ていたら頭から
        set_playing(not state["playing"])

    button.on_clicked(toggle)

    def tick(_frame):
        if state["playing"]:
            if slider.val >= n - 1:
                set_playing(False)   # 最後で止まる(ループしない)
            else:
                slider.set_val(slider.val + 1)
        return []

    def on_key(event):
        if event.key == " ":
            toggle()
        elif event.key == "right":
            slider.set_val(min(slider.val + 1, n - 1))
        elif event.key == "left":
            slider.set_val(max(slider.val - 1, 0))
        elif event.key == "home":
            slider.set_val(0)
        elif event.key == "end":
            slider.set_val(n - 1)

    fig.canvas.mpl_connect("key_press_event", on_key)

    show(0)
    _ani = FuncAnimation(fig, tick, interval=int(1000 / fps), cache_frame_data=False)
    plt.show()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], fps=int(sys.argv[2]) if len(sys.argv) > 2 else 20)
