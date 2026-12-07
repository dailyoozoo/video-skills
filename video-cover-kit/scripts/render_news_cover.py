#!/usr/bin/env python3
"""Cold-news editorial cover: real portrait + data-centre scene + BIS document.

Hierarchy follows the validated story-hook structure, translated to a news palette
instead of the black-gold tutorial look:
  1 oversized hook  ->  2 large foreground portrait  ->  3 short promise strip
  ->  4 one evidence object (BIS rule document).  Backdrop stays atmospheric only.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT_VF = "C:/Windows/Fonts/NotoSansSC-VF.ttf"
FONT_LATIN = "C:/Windows/Fonts/arialbd.ttf"
FONT_MONO = "C:/Windows/Fonts/consola.ttf"

INK = (9, 10, 15)
PAPER = (242, 246, 255)
KLEIN = (59, 130, 246)
WARN = (239, 68, 68)


def font(size, weight="Black"):
    f = ImageFont.truetype(FONT_VF, int(size))
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def latin(size, path=FONT_LATIN):
    try:
        return ImageFont.truetype(path, int(size))
    except Exception:
        return ImageFont.truetype(FONT_VF, int(size))


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load_scene(path, W, H, darken=0.34, blur=0.007):
    im = Image.open(path).convert("RGB")
    # cover-fit
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.Resampling.LANCZOS)
    left = (im.width - W) // 2
    top = (im.height - H) // 2
    im = im.crop((left, top, left + W, top + H))

    # Depth of field: a sharp rack wall reads as stock photography. Softening it
    # turns the backdrop into atmosphere instead of a competing subject.
    soft = im.filter(ImageFilter.GaussianBlur(max(2.0, W * blur)))
    im = Image.blend(im, soft, 0.82)

    arr = np.asarray(im).astype(float) * darken
    arr[:, :, 0] *= 0.86
    arr[:, :, 1] *= 0.93
    arr[:, :, 2] *= 1.16
    arr[:, :, 2] += 6.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def vignette(W, H, strength=0.75, power=2.4):
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = W * 0.52, H * 0.42
    d = np.sqrt(((xx - cx) / (W * 0.78)) ** 2 + ((yy - cy) / (H * 0.78)) ** 2)
    v = np.clip(d, 0, 1) ** power * strength
    return Image.fromarray((v * 255).astype(np.uint8), "L")


def place_person(person, W, H, box, glow=0.85, fade=0.74, side=(0.58, 1.04)):
    """Composite the real portrait so it sits *inside* the scene.

    Two tricks remove the sticker feel: the lower body dissolves into the dark
    floor (fade), and a horizontal ramp makes one side fall into shadow (side),
    imitating a single off-camera light instead of flat studio fill.
    """
    cx, top, hr, align = box
    ph = int(H * hr)
    pw = int(person.width * ph / person.height)
    p = person.resize((pw, ph), Image.Resampling.LANCZOS)

    arr = np.asarray(p).astype(float)
    ramp = np.linspace(side[0], side[1], pw)[None, :, None]
    arr = arr.copy()
    arr[:, :, :3] = np.clip(arr[:, :, :3] * ramp, 0, 255)
    # Neutralise the warm studio key so the subject shares the cold scene light.
    arr[:, :, 0] *= 0.955
    arr[:, :, 1] *= 0.985
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.045 + 4.0, 0, 255)
    p = Image.fromarray(arr.astype(np.uint8), "RGBA")

    # Residual backdrop halo: tint the rim with scene light instead of a black
    # outline, so the silhouette melts into the dark rather than being traced.
    a = p.split()[-1]
    inner = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2.4))
    ring = ImageChops.subtract(a, inner).filter(ImageFilter.GaussianBlur(1.6))
    dark = Image.new("RGBA", p.size, (14, 24, 48, 255))
    dark.putalpha(ring.point(lambda v: int(v * 0.46)))
    p = Image.alpha_composite(p, dark)

    if fade < 1.0:
        m = np.asarray(p.split()[-1]).astype(float)
        yy = np.arange(ph)[:, None]
        t = np.clip((yy - ph * fade) / max(1.0, ph * (1 - fade)), 0, 1)
        m = m * (1.0 - t ** 1.45)
        p.putalpha(Image.fromarray(m.astype(np.uint8), "L"))

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = int(W * cx - pw / 2) if align == "center" else int(W * cx)
    y = int(H * top)

    subj = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    subj.paste(p, (x, y), p)

    if glow > 0:
        # Light bleed from the subject into the air around it. Elliptical pools look
        # pasted; following the actual silhouette makes the subject light its scene.
        a_full = subj.split()[-1]
        bleed = a_full.filter(ImageFilter.MaxFilter(31)).filter(
            ImageFilter.GaussianBlur(max(8, W * 0.020)))
        light = Image.new("RGBA", (W, H), KLEIN + (0,))
        light.putalpha(bleed.point(lambda v: int(v * 0.17 * glow)))
        layer = Image.alpha_composite(layer, light)

    return Image.alpha_composite(layer, subj)


def text_block(draw, xy, text, f, fill, stroke=0, stroke_fill=None, spacing=0, tracking=0):
    x, y = xy
    for ch in text:
        if stroke:
            draw.text((x, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        else:
            draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking
    return x


def draw_hook(layer, W, H, lines, cfg, kicker=""):
    """Oversized hook with editorial framing: a thin rule + kicker, no glossy outline."""
    d = ImageDraw.Draw(layer)
    pad = int(W * cfg.get("pad", 0.058))
    y = int(H * cfg.get("top", 0.055))
    base = H * cfg.get("size", 0.113)

    if kicker:
        kf = font(H * 0.0165, "Bold")
        kh = int(H * 0.0165 * 1.5)
        d.rectangle((pad, y + int(kh * 0.42), pad + int(W * 0.052), y + int(kh * 0.42) + max(2, int(H * 0.0032))),
                    fill=WARN)
        d.text((pad + int(W * 0.062), y), kicker, font=kf, fill=(214, 222, 236))
        y += int(kh * 1.55)

    for i, (txt, col, sc) in enumerate(lines):
        f = font(base * sc)
        track = -base * sc * 0.012
        # soft contact shadow keeps the hook readable without plastic outlines
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        x = pad
        for ch in txt:
            sd.text((x + 3, y + 9), ch, font=f, fill=(0, 0, 0, 190))
            x += sd.textlength(ch, font=f) + track
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(H * 0.010)))

        d = ImageDraw.Draw(layer)
        x = pad
        for ch in txt:
            d.text((x, y), ch, font=f, fill=col)
            x += d.textlength(ch, font=f) + track
        y += int(base * sc * 1.13)
    return y


def promise_strip(layer, W, H, y, text, cfg):
    """Thin editorial rule + white caption instead of a glossy colour block."""
    d = ImageDraw.Draw(layer)
    pad = int(W * cfg.get("pad", 0.058))
    fs = int(H * 0.0225)
    f = font(fs, "Bold")
    rule_h = max(3, int(H * 0.0042))
    d.rectangle((pad, y + int(fs * 0.55), pad + rule_h, y + int(fs * 1.95)), fill=WARN)
    d.text((pad + rule_h + int(W * 0.016), y), text, font=f, fill=(226, 233, 245))
    return y + fs * 2.1


def draw_bis_doc(W, H, box, angle=-7.5):
    """One evidence object: an official rule document, aged and pushed into shadow."""
    dw, dh = int(W * box[2]), int(H * box[3])
    doc = Image.new("RGBA", (dw, dh), (0, 0, 0, 0))
    d = ImageDraw.Draw(doc)
    d.rectangle((0, 0, dw, dh), fill=(228, 224, 212, 255))
    d.rectangle((0, 0, dw, int(dh * 0.052)), fill=(26, 30, 40, 255))
    fh = max(9, int(dh * 0.030))
    d.text((dw * 0.045, dh * 0.012), "BIS  -  BUREAU OF INDUSTRY AND SECURITY",
           font=latin(fh), fill=(226, 222, 212))
    d.text((dw * 0.045, dh * 0.080), "15 CFR Part 744  |  § 744.24", font=latin(int(fh * 1.22)),
           fill=(26, 30, 40))
    d.text((dw * 0.045, dh * 0.124), "INTERIM FINAL RULE  ·  ADVANCED COMPUTING",
           font=latin(int(fh * 0.82)), fill=(92, 94, 100))

    body = max(6, int(dh * 0.0165))
    y = int(dh * 0.174)
    widths = [0.90, 0.86, 0.92, 0.74, 0.88, 0.55, 0.90, 0.83, 0.94, 0.68,
              0.89, 0.80, 0.93, 0.62, 0.87, 0.91, 0.71, 0.88, 0.95, 0.58]
    i = 0
    while y < dh * 0.855:
        w = widths[i % len(widths)]
        d.rectangle((dw * 0.045, y, dw * (0.045 + w * 0.91), y + body * 0.55),
                    fill=(112, 112, 116))
        y += int(body * 1.75)
        i += 1
    sr = int(min(dw, dh) * 0.155)
    sx, sy = int(dw * 0.795), int(dh * 0.795)
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), outline=WARN + (205,), width=max(3, sr // 9))
    d.text((sx - sr * 0.62, sy - sr * 0.30), "BIS", font=latin(int(sr * 0.52)), fill=WARN + (215,))
    d.text((sx - sr * 0.66, sy + sr * 0.28), "744.24", font=latin(int(sr * 0.30)), fill=WARN + (195,))

    # age + shadow it so it sits on the floor instead of floating on top
    arr = np.asarray(doc).astype(float)
    arr[:, :, :3] *= 0.86
    grain = np.random.normal(0, 7.5, (dh, dw))[:, :, None]
    arr[:, :, :3] = np.clip(arr[:, :, :3] + grain, 0, 255)
    doc = Image.fromarray(arr.astype(np.uint8), "RGBA")

    # slight perspective: the far edge compresses, as if the sheet lies at an angle
    taper = int(dh * 0.020)
    doc = doc.transform(doc.size, Image.QUAD,
                        (0, taper, 0, dh - taper * 0.3, dw, dh, dw, int(taper * 0.5)),
                        resample=Image.Resampling.BICUBIC)

    doc = doc.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    return doc


def paste_doc(layer, W, H, box, angle=-7.5, shadow=True):
    doc = draw_bis_doc(W, H, box, angle)
    x, y = int(W * box[0]), int(H * box[1])
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", doc.size, (0, 0, 0, 175)), (x + 10, y + 18), doc)
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    layer.alpha_composite(doc, (x, y))
    return doc


def add_ambient_glow(im, W, H, color=KLEIN, strength=0.30):
    """A single off-frame cold light from the upper right, unifying scene and subject."""
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W * 1.02) / (W * 0.85)) ** 2 + ((yy - -H * 0.05) / (H * 0.95)) ** 2)
    fall = np.clip(1.0 - d, 0, 1) ** 2.1 * strength
    arr = np.asarray(im).astype(float)
    for c in range(3):
        arr[:, :, c] += fall * color[c]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def add_grain(im, amount=0.035):
    arr = np.asarray(im).astype(float)
    noise = np.random.normal(0, 255 * amount, arr.shape[:2])[:, :, None]
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8), "RGB")


def add_contrast(im, k=1.05, pivot=104.0):
    """Mild S-curve: lifts the haze left by the soft backdrop without crushing shadows."""
    arr = np.asarray(im).astype(float)
    arr = (arr - pivot) * k + pivot
    arr = np.clip(arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def route_a(W, H, person, scene, cfg, copy):
    """Portrait right-lower, document left-lower, hook across the top."""
    base = scene.copy().convert("RGBA")
    pbox = tuple(cfg.get("person", (0.605, 0.300, 0.735, "center")))
    base.alpha_composite(place_person(person, W, H, pbox, glow=cfg.get("glow", 0.85), fade=cfg.get("fade", 0.86)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_doc(layer, W, H, tuple(cfg.get("doc", (0.040, 0.640, 0.310, 0.300))), angle=cfg.get("doc_angle", -7.5))
    y = draw_hook(layer, W, H,
                  [(copy["l1"], PAPER, 1.0), (copy["l2"], WARN, 1.0)], cfg,
                  kicker=copy["kicker"])
    promise_strip(layer, W, H, y + H * 0.008, copy["strip"], cfg)
    return Image.alpha_composite(base, layer)


def route_b(W, H, person, scene, cfg, copy):
    """Portrait larger and higher; hook tucks against the shoulder."""
    base = scene.copy().convert("RGBA")
    base.alpha_composite(place_person(person, W, H, (0.585, 0.255, 0.805, "center"), fade=0.88))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cfg2 = dict(cfg); cfg2["top"] = 0.048; cfg2["size"] = 0.106
    y = draw_hook(layer, W, H,
                  [(copy["l1"], PAPER, 1.0), (copy["l2"], WARN, 1.0)], cfg2,
                  kicker=copy["kicker"])
    promise_strip(layer, W, H, y + H * 0.006, copy["strip"], cfg)
    paste_doc(layer, W, H, (0.058, 0.800, 0.240, 0.170), angle=-11)
    return Image.alpha_composite(base, layer)


def route_c(W, H, person, scene, cfg, copy):
    """Document is the second visual; portrait becomes the narrator at bottom-right."""
    base = scene.copy().convert("RGBA")
    base.alpha_composite(place_person(person, W, H, (0.690, 0.385, 0.660, "center"), fade=0.90))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_doc(layer, W, H, (0.032, 0.560, 0.410, 0.330), angle=-6.0)
    cfg2 = dict(cfg); cfg2["size"] = 0.100
    y = draw_hook(layer, W, H,
                  [(copy["l1"], PAPER, 1.0), (copy["l2"], WARN, 0.94)], cfg2,
                  kicker=copy["kicker"])
    promise_strip(layer, W, H, y + H * 0.006, copy["strip"], cfg)
    return Image.alpha_composite(base, layer)


def radial_base(W, H, hi=(24, 38, 68), lo=(4, 5, 9), cx=0.70, cy=0.26):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W * cx) / (W * 0.92)) ** 2 + ((yy - H * cy) / (H * 0.82)) ** 2)
    t = np.clip(d, 0, 1) ** 1.55
    arr = np.zeros((H, W, 3), dtype=float)
    for c in range(3):
        arr[:, :, c] = hi[c] + (lo[c] - hi[c]) * t
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def seal_block(layer, W, H, x, y, size, text="§ 744.24", sub="美国出口管理条例"):
    """Graphic evidence mark: a stamped clause number instead of a paper mock-up."""
    d = ImageDraw.Draw(layer)
    s = int(size)
    d.rectangle((x, y, x + s, y + s * 0.30), fill=WARN)
    d.text((x + s * 0.055, y + s * 0.052), text, font=latin(int(s * 0.135)), fill=(255, 255, 255))
    cf = font(int(s * 0.072), "Bold")
    d.text((x + s * 0.055, y + s * 0.345), sub, font=cf, fill=(158, 170, 190))
    d.line((x, y + s * 0.455, x + s, y + s * 0.455), fill=(70, 82, 104), width=max(1, int(H * 0.0012)))


def route_d(W, H, person, scene, cfg, copy):
    """Graphic magazine cover: gradient void, giant type, stamped clause mark."""
    base = radial_base(W, H, cx=0.72, cy=0.31).convert("RGBA")
    # whisper of the rack aisle so the void still reads as a data centre
    ghost = scene.convert("RGB").filter(ImageFilter.GaussianBlur(W * 0.016))
    ghost = ghost.point(lambda v: int(v * 0.34))
    base = Image.blend(base.convert("RGB"), ghost, 0.26).convert("RGBA")

    base.alpha_composite(place_person(person, W, H, (0.645, 0.283, 0.738, "center"),
                                      fade=0.91, glow=0.60, side=(0.66, 1.10)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cfg2 = dict(cfg); cfg2["size"] = 0.122; cfg2["top"] = 0.070
    y = draw_hook(layer, W, H,
                  [(copy["l1"], PAPER, 1.0), (copy["l2"], WARN, 1.0)], cfg2,
                  kicker=copy["kicker"])
    promise_strip(layer, W, H, y + H * 0.006, copy["strip"], cfg)
    seal_block(layer, W, H, int(W * 0.058), int(H * 0.795), W * 0.40)
    return Image.alpha_composite(base, layer)


ROUTES = {"a": route_a, "b": route_b, "c": route_c, "d": route_d}
RATIOS = {"3-4": (1200, 1600), "4-3": (1600, 1200), "16-9": (1920, 1080), "9-16": (1080, 1920)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--person", required=True)
    ap.add_argument("--scene", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--routes", default="a,b,c")
    ap.add_argument("--ratio", default="3-4")
    ap.add_argument("--darken", type=float, default=0.60)
    args = ap.parse_args()

    W, H = RATIOS[args.ratio]
    person = Image.open(args.person).convert("RGBA")
    scene = load_scene(args.scene, W, H, args.darken)

    # vignette + cool rim on the scene
    v = vignette(W, H, 0.82, 2.2)
    scene = Image.composite(Image.new("RGB", (W, H), (4, 5, 9)), scene, v)

    cfg = json.loads(Path(args.out).with_suffix(".json").read_text(encoding="utf-8")) \
        if Path(args.out).with_suffix(".json").exists() else {}

    copy = {
        "l1": "云端算力",
        "l2": "也要许可证",
        "strip": "1200万TPP红线 · 90天补办期",
        "kicker": "BIS 新规",
    }
    copy.update(cfg.get("copy", {}))
    hook_cfg = {"pad": 0.058, "top": 0.062, "size": 0.113}
    hook_cfg.update(cfg.get("hook", {}))

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    for r in args.routes.split(","):
        r = r.strip()
        if not r:
            continue
        im = ROUTES[r](W, H, person, scene, hook_cfg, copy).convert("RGB")
        im = add_ambient_glow(im, W, H, strength=0.15)
        im = add_contrast(im, 1.055, 100.0)
        im = add_grain(im, 0.026)
        p = outdir / f"route_{r}.jpg"
        im.save(p, quality=95)
        thumb = im.resize((180, 240), Image.Resampling.LANCZOS)
        thumb.save(outdir / f"route_{r}_thumb.jpg", quality=92)
        print(r, "->", p, im.size)


if __name__ == "__main__":
    main()
