#!/usr/bin/env python3
"""通用封面渲染器（纯 Pillow，无 node/浏览器依赖）。

风格：图像衬底 + 简约文字。四比例各自原生重排，横版重新取景不拉伸。
用法：
  python render_cover_pillow.py --backdrop <图> --config <json> --outdir <目录>
配置示例见同目录 *_cover_config.json；所有文案、路径、尺寸均不写死在代码里。
"""
import argparse
import json
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

RATIOS = {
    "3-4": (1200, 1600),
    "4-3": (1600, 1200),
    "16-9": (1920, 1080),
    "9-16": (1080, 1920),
}

FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REGULAR_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def pick_font(candidates):
    for p in candidates:
        if os.path.exists(p):
            return p
    raise RuntimeError("未找到可用中文字体，请检查系统字体目录")


def hexrgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def load_backdrop(path, W, H, landscape, landscape_focus=0.28):
    im = Image.open(path).convert("RGB")
    scale = max(W / im.width, H / im.height)
    nw = max(W + 1, int(im.width * scale) + 1)
    nh = max(H + 1, int(im.height * scale) + 1)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    # 横版取景中心可由配置覆盖：竖构图衬底（3:4）主体常在中下部，
    # 默认 0.28 偏上会把人物下半身/坐骑裁掉，改成 0.42~0.46 更稳。
    cx = nw / 2
    cy = nh * (landscape_focus if landscape else 0.42)
    left = max(0, min(int(cx - W / 2), nw - W))
    top = max(0, min(int(cy - H / 2), nh - H))
    return im.crop((left, top, left + W, top + H))


def apply_veil(bg, W, H, strength=1.0, dark=(5, 9, 18), mode="classic"):
    """垂直 + 左侧压暗渐变。

    classic：原深底版式，下半压到 0.92，适合深色衬底。
    soft   ：浅色／唯美版式，只在下缘与左侧做轻雾状暗晕托住白字，
             不盖死画面；文字对比由描边承担。老配置不填 mode 即保持原行为。
    """
    col = Image.new("L", (1, H))
    for y in range(H):
        t = y / H
        if mode == "soft":
            s = max(0.0, min(1.0, (t - 0.52) / 0.48))
            s = s * s * (3.0 - 2.0 * s)
            a = 0.015 + (0.36 - 0.015) * s
        elif t < 0.30:
            a = 0.30 - (0.30 - 0.04) * (t / 0.30)
        elif t < 0.62:
            a = 0.04 + (0.30 - 0.04) * ((t - 0.30) / 0.32)
        else:
            a = 0.30 + (0.92 - 0.30) * ((t - 0.62) / 0.38)
        col.putpixel((0, y), int(min(1.0, a * strength) * 255))
    vmask = col.resize((W, H))

    row = Image.new("L", (W, 1))
    for x in range(W):
        t = x / W
        if mode == "soft":
            a = 0.16 * max(0.0, 1.0 - t / 0.62)
        else:
            a = 0.40 * max(0.0, 1.0 - t / 0.58) if t < 0.58 else 0.0
        row.putpixel((x, 0), int(min(1.0, a * strength) * 255))
    hmask = row.resize((W, H))

    mask = ImageChops.lighter(vmask, hmask)
    return Image.composite(Image.new("RGB", (W, H), dark), bg, mask)


def fit_font(font_path, lines, max_w, start, min_size=42):
    size = start
    while size > min_size:
        f = ImageFont.truetype(font_path, size)
        if max(f.getlength(t) for t in lines) <= max_w:
            return f, size
        size -= 2
    return ImageFont.truetype(font_path, min_size), min_size


def right_text(draw, xy_right, text, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    w = box[2] - box[0]
    draw.text((xy_right[0] - w, xy_right[1]), text, font=font, fill=fill)


def render_one(backdrop, cfg, ratio, outdir):
    W, H = RATIOS[ratio]
    landscape = W > H
    bold_path = pick_font(FONT_CANDIDATES)
    regular_path = pick_font(FONT_REGULAR_CANDIDATES)

    bg = load_backdrop(backdrop, W, H, landscape, cfg.get("landscape_focus", 0.28))
    bg = apply_veil(
        bg, W, H,
        cfg.get("veil_strength", 1.0),
        hexrgb(cfg.get("veil_dark", "#050912")),
        cfg.get("veil_mode", "classic"),
    )
    d = ImageDraw.Draw(bg)

    green = hexrgb(cfg.get("accent", "#B8FF3E"))
    white = hexrgb(cfg.get("text_primary", "#F5F8FC"))
    muted = hexrgb(cfg.get("text_muted", "#9CAAC2"))
    # 浅色／唯美衬底上靠细描边保证缩略图口径下两行大字仍一眼可读
    stroke_w = int(W * cfg.get("text_stroke_ratio", 0.0))
    text_kw = ({"stroke_width": stroke_w,
                "stroke_fill": hexrgb(cfg.get("text_stroke_color", "#0B2133"))}
               if stroke_w > 0 else {})
    pad = int(W * (0.060 if landscape else 0.065))
    # 极简模式：四层文字里的角标与来源留空即不绘制，画面只剩背景 + 两行大字。
    brand = cfg.get("brand", "")
    date = cfg.get("date", "")
    source = cfg.get("source", "")

    line_y = int(H * 0.052)
    if brand:
        # 第一层：左上品牌角标 + 荧光绿短线
        brand_font = ImageFont.truetype(regular_path, max(20, int(W * 0.021)))
        d.rectangle([pad, line_y, pad + int(W * 0.045), line_y + max(3, int(H * 0.0035))], fill=green)
        d.text((pad, line_y + int(H * 0.016)), brand, font=brand_font, fill=white)

    if date:
        # 第二层：右上日期 / 来源角标
        date_font = ImageFont.truetype(regular_path, max(19, int(W * 0.019)))
        right_text(d, (W - pad, line_y + int(H * 0.008)), date, date_font, muted)

    # 第三层：左下两行主标题（第二行强调色）——极简模式下是唯一文字
    lines = cfg["headline"]
    if len(lines) != 2:
        raise ValueError("headline 必须是两行")
    max_w = W - pad * 2 - (int(W * 0.22) if landscape else 0)
    start_size = int(min(W, H) * (0.082 if landscape else 0.098))
    title_font, size = fit_font(bold_path, lines, max_w, start_size)
    line_h = int(size * 1.22)
    bottom = int(H * (0.17 if landscape else 0.16))
    src_size = max(19, int(W * 0.019))
    src_font = ImageFont.truetype(regular_path, src_size)
    # 没有来源小字时，两行大字下移居中、不把版面撑高
    block_h = line_h * 2 + (int(H * 0.022) + src_size if source else 0)
    top_y = H - bottom - block_h
    d.text((pad, top_y), lines[0], font=title_font, fill=white, **text_kw)
    d.text((pad, top_y + line_h), lines[1], font=title_font, fill=green, **text_kw)

    # 第四层：标题下一行来源（可省略）
    if source:
        d.text((pad, top_y + line_h * 2 + int(H * 0.016)), source, font=src_font, fill=muted)

    jpg = os.path.join(outdir, f"cover_{ratio}.jpg")
    bg.save(jpg, quality=94, subsampling=0, progressive=True)
    return jpg, (W, H)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backdrop", required=True, help="有主体/材质/层次的深色衬底图")
    ap.add_argument("--config", required=True, help="文案与配色 JSON")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--ratios", default="3-4,4-3,16-9,9-16")
    args = ap.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    ratios = [r.strip() for r in args.ratios.split(",") if r.strip()]

    manifest = []
    for r in ratios:
        f, size = render_one(args.backdrop, cfg, r, str(outdir))
        manifest.append({"ratio": r, "file": f.replace("\\", "/"), "size": list(size)})

    # 总览拼图
    thumbs = []
    for m in manifest:
        im = Image.open(m["file"]).convert("RGB")
        im.thumbnail((300, 300), Image.Resampling.LANCZOS)
        thumbs.append((m["ratio"], im))
    gap = 20
    W = sum(t.width for _, t in thumbs) + gap * (len(thumbs) + 1)
    H = max(t.height for _, t in thumbs) + 56
    sheet = Image.new("RGB", (W, H), (24, 26, 28))
    sd = ImageDraw.Draw(sheet)
    label_font = ImageFont.truetype(pick_font(FONT_REGULAR_CANDIDATES), 18)
    x = gap
    for name, t in thumbs:
        sheet.paste(t, (x, 14))
        sd.text((x, H - 28), name, font=label_font, fill=(220, 220, 220))
        x += t.width + gap
    sheet.save(str(outdir / "preview_all.jpg"), quality=90)

    (outdir / "render_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in manifest:
        print(f"{m['ratio']}: {m['size'][0]}x{m['size'][1]} -> {m['file']}")
    print(f"preview_all.jpg -> {outdir / 'preview_all.jpg'}")


if __name__ == "__main__":
    main()
