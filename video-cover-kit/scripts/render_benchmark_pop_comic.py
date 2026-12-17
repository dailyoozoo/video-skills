#!/usr/bin/env python3
"""
Pop-Comic Benchmark B Cover Renderer (06_comic_halftone_product_card.jpg)
- Electric-blue jagged torn-paper corners + manga halftone dots
- Tilted dynamic 4-line brush-stroke headline with mixed-size & color-pop numbers
- Glowing tilted neon showcase card (same-source video frame or hero visual) + 1-line metric bar
- Generates all 4 ratios (3:4, 4:3, 16:9, 9:16) independently + 180px thumbnails + preview_sheet.jpg + qc_feed_sheet.jpg
"""

import argparse
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

INK_BG = (7, 9, 15)
ELEC_BLUE = (20, 68, 255)
LEMON_YELLOW = (255, 232, 20)
HOT_MAGENTA = (255, 34, 148)
NEON_CYAN = (64, 178, 255)
WHITE = (255, 255, 255)
BLACK = (10, 12, 18)


def find_font():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("No CJK bold font found in FONT_CANDIDATES.")


FONT_PATH = find_font()


def get_font(size: int):
    idx = 2 if FONT_PATH.endswith("NotoSansCJK-Bold.ttc") else 0
    return ImageFont.truetype(FONT_PATH, max(16, int(size)), index=idx)


def draw_jagged_torn_corner(canvas_rgba: Image.Image, corner: str, size_w: int, size_h: int):
    W, H = canvas_rgba.size
    rng = np.random.default_rng(42 if corner == "tl" else 99)
    steps = 44
    tear_thick = max(14, int(size_h * 0.10))

    if corner == "tl":
        pts_edge = [(i / steps * size_w, (1.0 - i / steps) * size_h + rng.uniform(-size_h * 0.05, size_h * 0.05)) for i in range(steps + 1)]
        poly_white = [(0, 0), (size_w + tear_thick, 0)] + [(x, y + tear_thick) for (x, y) in reversed(pts_edge)] + [(0, size_h + tear_thick)]
        poly_blue = [(0, 0), (size_w, 0)] + list(reversed(pts_edge)) + [(0, size_h)]
    else:
        pts_edge = [(W - size_w + i / steps * size_w, H - i / steps * size_h + rng.uniform(-size_h * 0.05, size_h * 0.05)) for i in range(steps + 1)]
        poly_white = [(W, H), (W - size_w - tear_thick, H)] + [(x, y - tear_thick) for (x, y) in pts_edge] + [(W, H - size_h - tear_thick)]
        poly_blue = [(W, H), (W - size_w, H)] + pts_edge + [(W, H - size_h)]

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.polygon(poly_white, fill=(250, 252, 255, 255))
    d.polygon(poly_blue, fill=(*ELEC_BLUE, 255))

    step = max(14, int(min(W, H) * 0.014))
    dot_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_layer)
    if corner == "br":
        for gx in range(W - int(size_w * 0.72), W, step):
            for gy in range(H - int(size_h * 0.78), H, step):
                dist = ((W - gx) / max(1, size_w * 0.72)) + ((H - gy) / max(1, size_h * 0.78))
                if dist < 1.1:
                    r = max(1.6, (1.1 - dist) * step * 0.34)
                    dd.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(175, 218, 255, 195))
    else:
        for gx in range(0, int(size_w * 0.65), step):
            for gy in range(0, int(size_h * 0.75), step):
                dist = (gx / max(1, size_w * 0.65)) + (gy / max(1, size_h * 0.75))
                if dist < 1.05:
                    r = max(1.6, (1.05 - dist) * step * 0.32)
                    dd.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(175, 218, 255, 185))

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(poly_blue, fill=255)
    d_arr = np.array(dot_layer)
    m_arr = np.array(mask)
    d_arr[:, :, 3] = ((d_arr[:, :, 3].astype(np.uint16) * m_arr.astype(np.uint16)) // 255).astype(np.uint8)
    overlay = Image.alpha_composite(overlay, Image.fromarray(d_arr))
    return Image.alpha_composite(canvas_rgba, overlay)


def draw_halftone_cluster(canvas_rgba: Image.Image, cx: int, cy: int, rad_x: int, rad_y: int, angle_deg=-25, color=(235, 244, 255), max_alpha=155):
    W, H = canvas_rgba.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    step = max(13, int(min(W, H) * 0.0135))
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    for gx in range(max(0, cx - rad_x), min(W, cx + rad_x), step):
        for gy in range(max(0, cy - rad_y), min(H, cy + rad_y), step):
            dx, dy = gx - cx, gy - cy
            rx = (dx * ca + dy * sa) / max(1, rad_x)
            ry = (-dx * sa + dy * ca) / max(1, rad_y)
            dist = math.hypot(rx, ry)
            if dist < 1.0:
                strength = (1.0 - dist) ** 1.35
                r = strength * step * 0.36
                if r >= 1.1:
                    d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(*color, int(max_alpha * strength)))
    return Image.alpha_composite(canvas_rgba, layer)


def make_brush_strip(width: int, height: int, color_rgb, seed=7) -> Image.Image:
    rng = np.random.default_rng(seed)
    pad_x = int(height * 0.42)
    tw, th = width + pad_x * 2, height + 16
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad_x * 0.55, 8, tw - pad_x * 0.55, th - 8], radius=height // 4, fill=(*color_rgb, 255))
    for i in range(14):
        y = 10 + (th - 20) * (i / 13.0)
        bh = rng.uniform(height * 0.06, height * 0.14)
        ext_l = rng.uniform(0.05, 0.95) * pad_x
        ext_r = rng.uniform(0.05, 0.95) * pad_x
        d.rounded_rectangle([pad_x - ext_l, y - bh / 2, tw - pad_x + ext_r, y + bh / 2], radius=bh / 2, fill=(*color_rgb, 255))
    return im


def parse_highlight_line(text: str, base_col, pop_col, pop_scale: float):
    """Wrap pop-highlight segments in *...*, e.g. '含退休全员月涨 *500!*'."""
    if "*" not in text:
        return [(text, 1.0, base_col)]
    parts = []
    tokens = text.split("*")
    for i, tok in enumerate(tokens):
        if not tok:
            continue
        if i % 2 == 1:
            parts.append((tok, pop_scale, pop_col))
        else:
            parts.append((tok, 1.0, base_col))
    return parts


def render_tilted_comic_headline(target_w: int, l1: str, l2: str, l3: str, l4: str, tilt_deg=5.0, base_scale=1.0) -> Image.Image:
    pw, ph = int(target_w * 1.16), int(target_w * 0.92)
    plate = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(plate)
    cx = pw // 2

    def measure_mixed(parts, base_sz):
        total_w, max_h, metrics = 0, 0, []
        for txt, mult, col in parts:
            f = get_font(int(base_sz * mult))
            bb = d.textbbox((0, 0), txt, font=f)
            w, h = bb[2] - bb[0], bb[3] - bb[1]
            metrics.append((txt, f, col, bb, w, h))
            total_w += w
            max_h = max(max_h, h)
        return total_w, max_h, metrics

    def fit_base_size(parts, max_w, start_sz):
        sz = start_sz
        while sz > 24:
            tw, mh, met = measure_mixed(parts, sz)
            if tw <= max_w:
                return sz, tw, mh, met
            sz -= 2
        return 24, *measure_mixed(parts, 24)

    def draw_mixed_line(y_center, parts, max_w, start_sz, stroke_w=6, stroke_col=BLACK, brush_color=None, brush_seed=7, underline_pop=False):
        sz, tw, mh, met = fit_base_size(parts, max_w, start_sz)
        if brush_color is not None:
            strip = make_brush_strip(tw + 26, int(mh * 1.30), brush_color, seed=brush_seed)
            plate.alpha_composite(strip, (cx - strip.width // 2, int(y_center - strip.height // 2) + 4))
        cur_x = cx - tw // 2
        for idx, (txt, f, col, bb, w, h) in enumerate(met):
            y_pos = int(y_center + mh * 0.48 - h) - bb[1]
            if stroke_w > 0:
                d.text((cur_x - bb[0], y_pos), txt, font=f, fill=(*col, 255), stroke_width=stroke_w, stroke_fill=(*stroke_col, 255))
            else:
                d.text((cur_x - bb[0], y_pos), txt, font=f, fill=(*col, 255))
            if underline_pop and col == HOT_MAGENTA:
                uy = int(y_center + mh * 0.56)
                d.line([(cur_x - 4, uy + 4), (cur_x + w + 8, uy - 4)], fill=(*HOT_MAGENTA, 255), width=max(7, int(sz * 0.08)))
            cur_x += w
        return mh

    y = int(ph * 0.16)
    h1 = draw_mixed_line(y, [(l1, 1.0, WHITE)], int(target_w * 0.94), int(94 * base_scale), stroke_w=7)
    y += int(h1 * 1.24)
    h2 = draw_mixed_line(y, parse_highlight_line(l2, BLACK, BLACK, 1.24), int(target_w * 0.80), int(102 * base_scale), stroke_w=0, brush_color=LEMON_YELLOW, brush_seed=11)
    y += int(h2 * 1.32)
    h3 = draw_mixed_line(y, parse_highlight_line(l3, LEMON_YELLOW, HOT_MAGENTA, 1.38), int(target_w * 0.95), int(94 * base_scale), stroke_w=7, underline_pop=True)
    y += int(h3 * 1.26)
    draw_mixed_line(y, parse_highlight_line(l4, WHITE, LEMON_YELLOW, 1.15), int(target_w * 0.86), int(62 * base_scale), stroke_w=4, brush_color=ELEC_BLUE, brush_seed=23)

    rotated = plate.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)
    bbox = rotated.getbbox()
    return rotated.crop(bbox) if bbox else rotated


def build_glowing_showcase_card(hero_img_path: str, spec_text: str, card_w: int, card_h: int, tilt_deg=4.0) -> Image.Image:
    src = Image.open(hero_img_path).convert("RGB")
    src = ImageEnhance.Contrast(src).enhance(1.14)
    src = ImageEnhance.Sharpness(src).enhance(1.22)
    sc = max(card_w / src.width, card_h / src.height)
    nw, nh = int(round(src.width * sc)), int(round(src.height * sc))
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    ox, oy = (nw - card_w) // 2, int((nh - card_h) * 0.45)
    inner = resized.crop((ox, oy, ox + card_w, oy + card_h)).convert("RGBA")

    if spec_text:
        grad = np.zeros((card_h, card_w, 4), dtype=np.uint8)
        gh = int(card_h * 0.30)
        ramp = (np.linspace(0.0, 1.0, gh) ** 1.35 * 228).astype(np.uint8)
        grad[card_h - gh :, :, 0] = 8
        grad[card_h - gh :, :, 1] = 14
        grad[card_h - gh :, :, 2] = 32
        grad[card_h - gh :, :, 3] = ramp[:, None]
        inner = Image.alpha_composite(inner, Image.fromarray(grad))

        di = ImageDraw.Draw(inner)
        f_sz = max(24, int(card_w * 0.042))
        while f_sz > 18:
            f_spec = get_font(f_sz)
            bb = di.textbbox((0, 0), spec_text, font=f_spec)
            if bb[2] - bb[0] <= card_w * 0.90:
                break
            f_sz -= 2
        bb = di.textbbox((0, 0), spec_text, font=f_spec)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        di.text(((card_w - tw) // 2 - bb[0], card_h - th - int(card_h * 0.06) - bb[1]), spec_text, font=f_spec, fill=(248, 252, 255, 255))

    rad = max(22, int(card_w * 0.036))
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=rad, fill=255)
    rounded = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    rounded.paste(inner, (0, 0), mask)

    pad = 54
    framed = Image.new("RGBA", (card_w + pad * 2, card_h + pad * 2), (0, 0, 0, 0))
    glow = Image.new("RGBA", framed.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([pad - 4, pad - 4, pad + card_w + 4, pad + card_h + 4], radius=rad + 4, outline=(*ELEC_BLUE, 255), width=16)
    framed = Image.alpha_composite(framed, glow.filter(ImageFilter.GaussianBlur(radius=16)))

    glow2 = Image.new("RGBA", framed.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow2).rounded_rectangle([pad - 2, pad - 2, pad + card_w + 2, pad + card_h + 2], radius=rad + 2, outline=(*NEON_CYAN, 255), width=8)
    framed = Image.alpha_composite(framed, glow2.filter(ImageFilter.GaussianBlur(radius=6)))

    framed.alpha_composite(rounded, (pad, pad))
    ImageDraw.Draw(framed).rounded_rectangle([pad, pad, pad + card_w, pad + card_h], radius=rad, outline=(190, 232, 255, 245), width=4)

    rotated = framed.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)
    bbox = rotated.getbbox()
    return rotated.crop(bbox) if bbox else rotated


def add_cyan_horizon_flare(canvas_rgba: Image.Image, cx: int, cy: int, flare_w: int):
    W, H = canvas_rgba.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - flare_w // 2, cy - 10, cx + flare_w // 2, cy + 10], fill=(40, 145, 255, 165))
    d.ellipse([cx - flare_w // 5, cy - 5, cx + flare_w // 5, cy + 5], fill=(220, 245, 255, 235))
    return Image.alpha_composite(canvas_rgba, layer.filter(ImageFilter.GaussianBlur(radius=8)))


def make_pop_canvas(W: int, H: int, corner_scale=1.0) -> Image.Image:
    base = Image.new("RGBA", (W, H), (*INK_BG, 255))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.hypot((xx - W * 0.5) / (W * 0.65), (yy - H * 0.62) / (H * 0.55))
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    arr = np.array(base).astype(np.float32)
    arr[:, :, 0] += glow * 14
    arr[:, :, 1] += glow * 26
    arr[:, :, 2] += glow * 68
    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    base = draw_jagged_torn_corner(base, "tl", int(W * 0.30 * corner_scale), int(H * 0.095 * corner_scale))
    base = draw_jagged_torn_corner(base, "br", int(W * 0.52 * corner_scale), int(H * 0.125 * corner_scale))
    base = draw_halftone_cluster(base, int(W * 0.04), int(H * 0.58), int(W * 0.16), int(H * 0.16), angle_deg=-22)
    base = draw_halftone_cluster(base, int(W * 0.96), int(H * 0.68), int(W * 0.16), int(H * 0.16), angle_deg=24)
    return base


def main():
    ap = argparse.ArgumentParser(description="Pop-Comic Benchmark B 4-ratio cover renderer")
    ap.add_argument("--hero-img", required=True, help="Path to same-source video frame or hero image")
    ap.add_argument("--l1", required=True, help="Line 1 white comic headline")
    ap.add_argument("--l2", required=True, help="Line 2 yellow brush strip text (wrap *pop* for 1.24x)")
    ap.add_argument("--l3", required=True, help="Line 3 yellow+magenta pop text (wrap *pop* for 1.38x magenta)")
    ap.add_argument("--l4", required=True, help="Line 4 blue brush strip text (wrap *pop* for 1.15x yellow)")
    ap.add_argument("--spec", default="", help="Optional 1-line hard metric bar inside the glowing card")
    ap.add_argument("--prefix", required=True, help="Filename prefix, e.g. AI减负4.5天_v04")
    ap.add_argument("--outdir", required=True, help="Output directory")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    def render_3_4():
        W, H = 1200, 1600
        canvas = make_pop_canvas(W, H, 1.0)
        head = render_tilted_comic_headline(int(W * 0.90), args.l1, args.l2, args.l3, args.l4, 5.0, 1.0)
        if head.width > int(W * 0.95):
            sc = (W * 0.95) / head.width
            head = head.resize((int(head.width * sc), int(head.height * sc)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(head, ((W - head.width) // 2, 118))
        card = build_glowing_showcase_card(args.hero_img, args.spec, 980, 560, 4.0)
        cy = min(118 + head.height + 14, H - card.height - 135)
        canvas.alpha_composite(card, ((W - card.width) // 2, cy))
        return add_cyan_horizon_flare(canvas, W // 2, cy + card.height + 22, int(W * 0.68)).convert("RGB")

    def render_9_16():
        W, H = 1080, 1920
        canvas = make_pop_canvas(W, H, 0.95)
        head = render_tilted_comic_headline(int(W * 0.92), args.l1, args.l2, args.l3, args.l4, 5.0, 0.96)
        if head.width > int(W * 0.95):
            sc = (W * 0.95) / head.width
            head = head.resize((int(head.width * sc), int(head.height * sc)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(head, ((W - head.width) // 2, 210))
        card = build_glowing_showcase_card(args.hero_img, args.spec, 920, 535, 4.0)
        cy = 210 + head.height + 64
        canvas.alpha_composite(card, ((W - card.width) // 2, cy))
        return add_cyan_horizon_flare(canvas, W // 2, cy + card.height + 34, int(W * 0.70)).convert("RGB")

    def render_16_9():
        W, H = 1920, 1080
        canvas = make_pop_canvas(W, H, 0.88)
        head = render_tilted_comic_headline(880, args.l1, args.l2, args.l3, args.l4, 4.4, 0.95)
        if head.width > 900:
            sc = 900 / head.width
            head = head.resize((int(head.width * sc), int(head.height * sc)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(head, (68, (H - head.height) // 2 - 8))
        card = build_glowing_showcase_card(args.hero_img, args.spec, 820, 500, -3.4)
        cx, cy = W - card.width - 66, (H - card.height) // 2 - 12
        canvas.alpha_composite(card, (cx, cy))
        return add_cyan_horizon_flare(canvas, cx + card.width // 2, cy + card.height + 24, 620).convert("RGB")

    def render_4_3():
        W, H = 1600, 1200
        canvas = make_pop_canvas(W, H, 0.88)
        head = render_tilted_comic_headline(760, args.l1, args.l2, args.l3, args.l4, 4.4, 0.86)
        if head.width > 765:
            sc = 765 / head.width
            head = head.resize((int(head.width * sc), int(head.height * sc)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(head, (52, (H - head.height) // 2 - 8))
        card = build_glowing_showcase_card(args.hero_img, args.spec, 700, 440, -3.4)
        cx, cy = W - card.width - 48, (H - card.height) // 2 - 10
        canvas.alpha_composite(card, (cx, cy))
        return add_cyan_horizon_flare(canvas, cx + card.width // 2, cy + card.height + 24, 520).convert("RGB")

    outputs = {"3-4": render_3_4(), "4-3": render_4_3(), "16-9": render_16_9(), "9-16": render_9_16()}
    for ratio, im in outputs.items():
        w, h = im.size
        im.save(os.path.join(args.outdir, f"{args.prefix}_{ratio}_{w}x{h}.jpg"), quality=94, subsampling=0)
        im.resize((180, int(h * 180 / w)), Image.Resampling.LANCZOS).save(os.path.join(args.outdir, f"thumb_180_{ratio}.jpg"), quality=88)

    pad, cw, ch = 40, 760, 560
    sheet = Image.new("RGB", (cw * 2 + pad * 3, ch * 2 + pad * 3 + 70), (16, 18, 22))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 20), f"{args.prefix} · 四比例封面总览 (体系B 波普撕纸网点)", font=get_font(28), fill=WHITE)
    for idx, (k, label) in enumerate([("3-4", "3:4 小红书/视频号"), ("4-3", "4:3 推荐流横版"), ("16-9", "16:9 B站/YouTube"), ("9-16", "9:16 抖音/Shorts")]):
        r, c = divmod(idx, 2)
        cx, cy = pad + c * (cw + pad), 70 + pad + r * (ch + pad)
        im = outputs[k]
        sc = min((cw - 20) / im.width, (ch - 50) / im.height)
        nw, nh = int(im.width * sc), int(im.height * sc)
        sheet.paste(im.resize((nw, nh), Image.Resampling.LANCZOS), (cx + (cw - nw) // 2, cy + 40 + (ch - 40 - nh) // 2))
        d.text((cx + 10, cy + 6), label, font=get_font(24), fill=LEMON_YELLOW)
    sheet.save(os.path.join(args.outdir, "preview_sheet.jpg"), quality=92)


if __name__ == "__main__":
    main()
