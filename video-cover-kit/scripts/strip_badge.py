#!/usr/bin/env python
"""衬底预处理通用工具：洗掉右下角平台角标、可选向下延伸画布、按目标比例重新取景。

用法示例：
  python strip_badge.py --input src.png --output backdrop_source.png \
      --ratio 3:4 --size 1200x1600 --extend-bottom 320 --crop-top 320

参数均以源图像素为单位；不写 --badge 时自动检测右下角的浅色角标文字。
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def detect_badge(arr):
    """在右下角找低饱和的浅色像素群，返回 (x0, y0, x1, y1)。"""
    h, w, _ = arr.shape
    x_start, y_start = int(w * 0.70), int(h * 0.92)
    reg = arr[y_start:, x_start:]
    mx, mn = reg.max(2), reg.min(2)
    mask = (reg.mean(2) > 65) & ((mx - mn) < 55)
    ys, xs = np.where(mask)
    if len(xs) < 40:
        return None
    pad = 14
    return (
        max(0, int(xs.min() + x_start) - pad),
        max(0, int(ys.min() + y_start) - pad),
        min(w, int(xs.max() + x_start) + pad),
        min(h, int(ys.max() + y_start) + pad),
    )


def erase_badge(im, box):
    """用角标正上方等高的一块画面覆盖，边缘做羽化，暗场地面几乎无痕。"""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    src_y0 = max(0, y0 - bh)
    patch = im.crop((x0, src_y0, x1, src_y0 + bh)).convert("RGB")
    if patch.size != (bw, bh):
        return im
    # 轻微模糊，避免把上方机柜硬纹理搬进地面
    patch = patch.filter(ImageFilter.GaussianBlur(1.2))
    mask = np.zeros((bh, bw), dtype=np.float32)
    fade = min(12, bh // 4, bw // 4)
    for y in range(bh):
        for x in range(bw):
            f = min(1.0, y / fade, x / fade, (bw - 1 - x) / fade)
            mask[y, x] = f
    mask = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8), "L")
    out = im.copy()
    out.paste(patch, (x0, y0), mask)
    return out


def extend_bottom(im, n):
    """把底部一段画面垂直镜像向下延伸，用于在竖构图里把主体相对上移。"""
    if n <= 0:
        return im
    w, h = im.size
    src_h = min(n, h)
    tail = im.crop((0, h - src_h, w, h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if src_h < n:  # 需要更长时循环拼接
        reps = (n + src_h - 1) // src_h
        tail = Image.new("RGB", (w, src_h * reps))
        for i in range(reps):
            piece = im.crop((0, h - src_h, w, h))
            piece = piece.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if i % 2 == 0 else piece
            tail.paste(piece, (0, i * src_h))
        tail = tail.crop((0, 0, w, n))
    out = Image.new("RGB", (w, h + n))
    out.paste(im, (0, 0))
    out.paste(tail, (0, h))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--ratio", default="3:4", help="输出宽高比，如 3:4")
    ap.add_argument("--size", default="1200x1600", help="输出像素尺寸 WxH")
    ap.add_argument("--badge", default=None, help="手动角标框 x0,y0,x1,y1")
    ap.add_argument("--extend-bottom", type=int, default=0)
    ap.add_argument("--crop-top", type=int, default=0)
    ap.add_argument("--lift", type=float, default=1.0, help="暗部提升系数，1.0 不提亮")
    args = ap.parse_args()

    im = Image.open(args.input).convert("RGB")
    arr = np.asarray(im).astype(int)
    box = tuple(int(v) for v in args.badge.split(",")) if args.badge else detect_badge(arr)
    if box:
        print("角标区域:", box)
        im = erase_badge(im, box)
    else:
        print("未检测到角标，跳过清洗")

    im = extend_bottom(im, args.extend_bottom)

    if args.lift != 1.0:
        a = np.asarray(im).astype(np.float32) / 255.0
        a = np.clip(a ** (1.0 / args.lift), 0, 1)
        im = Image.fromarray((a * 255).astype(np.uint8), "RGB")

    rw, rh = (int(v) for v in args.ratio.split(":"))
    crop_h = round(im.width * rh / rw)
    y0 = min(args.crop_top, max(0, im.height - crop_h))
    im = im.crop((0, y0, im.width, min(y0 + crop_h, im.height)))

    W, H = (int(v) for v in args.size.lower().split("x"))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    im.save(args.output)
    print("输出:", args.output, im.size, "| crop_top", y0, "| 延伸", args.extend_bottom)


if __name__ == "__main__":
    main()
