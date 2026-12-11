"""状態配列 → 画像配列 の変換(matplotlib のウィンドウは使わない)。

状態配列は arr[y, x](行 0 = y の最小 = 下)。画像ファイルは 1 行目が上なので、
to_raw / to_rgb は上下を反転して「画面の見た目どおり(上が y の大きい側)」で返す。
"""
import matplotlib
import numpy as np

# display() の値の範囲: 結晶B=-2, 自由B=-1, 空=0, 自由A=+1, 結晶A=+2
VMIN = -2
VMAX = 2

# raw TIF での状態コード (= display + 2)
RAW_CODES = {
    0: "crystal B",
    1: "free B",
    2: "empty",
    3: "free A",
    4: "crystal A",
}


def to_raw(display):
    return np.flipud(display - VMIN).astype(np.uint8)


def to_rgb(display, cmap="bwr", scale=1):
    colormap = matplotlib.colormaps[cmap]
    normed = (np.flipud(display) - VMIN) / (VMAX - VMIN)
    rgb = (colormap(normed)[..., :3] * 255).astype(np.uint8)
    if scale > 1:
        rgb = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return rgb
