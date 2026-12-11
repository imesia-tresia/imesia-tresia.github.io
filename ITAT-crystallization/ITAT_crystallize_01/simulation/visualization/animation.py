"""画面へのリアルタイム表示。物理処理は sim.step() に任せる。"""
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from simulation.visualization.render import VMAX, VMIN


def show_snapshot(sim, output, title="initial state"):
    fig, ax = plt.subplots()
    ax.imshow(sim.state.display(), cmap=output.cmap, vmin=VMIN, vmax=VMAX,
              origin="lower")  # 行 0 = y=0 を下に
    ax.set_title(title)
    plt.show()


def run_live(sim, output, on_step=None):
    """steps 回 sim.step() を進めながら表示する。ウィンドウを閉じると途中で終わる。"""
    fig, ax = plt.subplots()
    img = ax.imshow(sim.state.display(), cmap=output.cmap, vmin=VMIN, vmax=VMAX,
                    origin="lower")  # 行 0 = y=0 を下に
    title = ax.set_title(f"step = {sim.step_count}")

    def init():
        return [img, title]

    def update(_frame):
        sim.step()
        if on_step is not None:
            on_step(sim)
        img.set_data(sim.state.display())
        title.set_text(f"step = {sim.step_count}")
        return [img, title]

    ani = FuncAnimation(
        fig,
        update,
        init_func=init,
        frames=output.steps,
        interval=output.interval,
        blit=False,
        repeat=False,
    )
    plt.show()
    return ani
