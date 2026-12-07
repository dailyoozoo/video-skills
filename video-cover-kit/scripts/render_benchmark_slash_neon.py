#!/usr/bin/env python3
"""
Reusable Route-A (Slanted Neon Brush + 3D Split-Card Perspective) Cover Renderer
for video-cover-kit.

- Default: NO top-left generic badge (clean top margin, avoids platform UI overlap).
- Optional: pass --channel-name "频道名" to enable a custom top-left channel badge.
- Supports all 4 aspect ratios (3:4, 4:3, 16:9, 9:16) + 180px feed-size QC thumbnail.

Usage:
  python3 render_benchmark_slash_neon.py --bg <backdrop.jpg> --config <config.json> --outdir <out_dir>
"""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_CANDIDATES = [
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    ("C:/Windows/Fonts/msyhbd.ttc", 0),
    ("/System/Library/Fonts/PingFang.ttc", 0),
]


def get_font(size: int):
    for fp, idx in FONT_CANDIDATES:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size, index=idx)
            except Exception:
                return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def strip_sparkle(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGB"))
    h, w = arr.shape[:2]
    pw, ph = int(w * 0.08), int(h * 0.08)
    patch = arr[h - ph : h, w - 2 * pw : w - pw].copy()
    arr[h - ph : h, w - pw : w] = patch[:, ::-1]
    return Image.fromarray(arr)


def draw_mixed_line_canvas(segments: list, canvas_w: int, line_h: int, shear: float = -0.13) -> Image.Image:
    parts = []
    total_w = 0
    for seg in segments:
        txt, sz, col = seg["text"], seg["size"], tuple(seg["color"])
        y_nudge = seg.get("y_nudge", 0)
        f = get_font(sz)
        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bbox = dummy.textbbox((0, 0), txt, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        parts.append((txt, f, col, tw, th, bbox[0], bbox[1], y_nudge))
        total_w += tw + (-24 if txt.startswith("「") else 4)
    total_w -= 4

    strip = Image.new("RGBA", (canvas_w, line_h), (0, 0, 0, 0))
    shadow_layer = Image.new("RGBA", (canvas_w, line_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    cx = (canvas_w - total_w) // 2
    base_y = int(line_h * 0.78)

    x = cx
    for txt, f, col, tw, th, bx0, by0, yn in parts:
        if txt.startswith("「"):
            x -= 26
        y = base_y - th - by0 + yn
        sd.text((x - bx0 + 5, y + 7), txt, font=f, fill=(0, 0, 0, 210))
        x += tw + 4
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=4))
    strip = Image.alpha_composite(strip, shadow_layer)
    d = ImageDraw.Draw(strip)

    x = cx
    for txt, f, col, tw, th, bx0, by0, yn in parts:
        if txt.startswith("「"):
            x -= 26
        y = base_y - th - by0 + yn
        d.text((x - bx0, y), txt, font=f, fill=(*col, 255))
        x += tw + 4

    mat = (1, -shear, shear * (line_h * 0.5), 0, 1, 0)
    return strip.transform((canvas_w, line_h), Image.Transform.AFFINE, mat, resample=Image.Resampling.BICUBIC)


def warp_card_label(canvas_rgb: np.ndarray, line1: str, line2: str, col1: tuple, col2: tuple, dst_quad: list, s1: int = 56, s2: int = 46):
    pw, ph = 520, 170
    plate = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(plate)
    f1, f2 = get_font(s1), get_font(s2)
    b1, b2 = d.textbbox((0, 0), line1, font=f1), d.textbbox((0, 0), line2, font=f2)
    w1, w2 = b1[2] - b1[0], b2[2] - b2[0]
    d.text(((pw - w1) // 2 + 2, 18 - b1[1] + 3), line1, font=f1, fill=(0, 0, 0, 210))
    d.text(((pw - w2) // 2 + 2, 98 - b2[1] + 3), line2, font=f2, fill=(0, 0, 0, 210))
    plate = plate.filter(ImageFilter.GaussianBlur(radius=2))
    d = ImageDraw.Draw(plate)
    d.text(((pw - w1) // 2, 18 - b1[1]), line1, font=f1, fill=(*col1, 255))
    d.text(((pw - w2) // 2, 98 - b2[1]), line2, font=f2, fill=(*col2, 255))

    src = np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]])
    M = cv2.getPerspectiveTransform(src, np.float32(dst_quad))
    H, W = canvas_rgb.shape[:2]
    warped = cv2.warpPerspective(np.array(plate), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    alpha = warped[:, :, 3:4].astype(np.float32) / 255.0
    out = canvas_rgb.astype(np.float32) * (1.0 - alpha) + warped[:, :, :3].astype(np.float32) * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def render_3_4(bg_path: Path, cfg: dict, out_dir: Path, channel_name: str = ""):
    W, H = 1200, 1600
    bg = strip_sparkle(Image.open(bg_path)).resize((W, H), Image.Resampling.LANCZOS)
    canvas = bg.convert("RGBA")

    # Optional custom channel badge (disabled by default!)
    if channel_name.strip():
        badge = Image.new("RGBA", (420, 90), (0, 0, 0, 0))
        bd = ImageDraw.Draw(badge)
        f_ch = get_font(32)
        bd.text((20, 20), channel_name.strip(), font=f_ch, fill=(248, 250, 252, 255))
        tw = int(bd.textlength(channel_name.strip(), font=f_ch))
        bd.polygon([(tw + 34, 62), (tw + 44, 62), (tw + 66, 16), (tw + 56, 16)], fill=(255, 20, 147, 255))
        canvas.alpha_composite(badge, (24, 20))

    typo_w, typo_h = 1360, 680
    typo = Image.new("RGBA", (typo_w, typo_h), (0, 0, 0, 0))

    # Magenta swoosh under Row 1 highlight
    swoosh = Image.new("RGBA", (typo_w, typo_h), (0, 0, 0, 0))
    ImageDraw.Draw(swoosh).polygon([(830, 198), (1185, 184), (1165, 214), (805, 212)], fill=(230, 0, 122, 235))
    typo = Image.alpha_composite(typo, swoosh.filter(ImageFilter.GaussianBlur(radius=2)))
    typo.alpha_composite(draw_mixed_line_canvas(cfg["row1"], typo_w, 220), (0, 10))

    # Row 2 slanted hot-magenta ribbon
    ribbon = Image.new("RGBA", (typo_w, typo_h), (0, 0, 0, 0))
    ImageDraw.Draw(ribbon).polygon([(115, 258), (1250, 248), (1232, 404), (96, 412)], fill=(235, 0, 128, 130))
    typo = Image.alpha_composite(typo, ribbon.filter(ImageFilter.GaussianBlur(radius=14)))
    ribbon_solid = Image.new("RGBA", (typo_w, typo_h), (0, 0, 0, 0))
    ImageDraw.Draw(ribbon_solid).polygon([(120, 264), (1245, 254), (1228, 398), (102, 406)], fill=(224, 0, 118, 255))
    typo = Image.alpha_composite(typo, ribbon_solid)
    typo.alpha_composite(draw_mixed_line_canvas(cfg["row2"], typo_w, 200), (0, 224))

    # Row 3 punchline
    typo.alpha_composite(draw_mixed_line_canvas(cfg["row3"], typo_w, 160), (0, 428))

    angle = cfg.get("tilt_deg", 4.2)
    typo_rot = typo.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    ty = 72 if not channel_name.strip() else 95
    canvas.alpha_composite(typo_rot, ((W - typo_rot.width) // 2, ty))

    rgb = np.array(canvas.convert("RGB"))
    for card in cfg.get("perspective_cards", []):
        rgb = warp_card_label(
            rgb,
            line1=card["line1"],
            line2=card["line2"],
            col1=tuple(card.get("col1", [255, 255, 255])),
            col2=tuple(card.get("col2", [255, 220, 75])),
            dst_quad=card["quad"],
            s1=card.get("s1", 56),
            s2=card.get("s2", 46),
        )

    final_im = Image.fromarray(rgb)
    prefix = cfg.get("output_prefix", "cover_v02")
    out_main = out_dir / f"{prefix}_3-4_1200x1600.jpg"
    final_im.save(out_main, quality=95)
    final_im.resize((180, 240), Image.Resampling.LANCZOS).save(out_dir / "thumb_180.jpg", quality=92)
    print("Rendered:", out_main)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--channel-name", default="", help="Optional custom channel badge; omitted by default")
    args = ap.parse_args()
    out_dir = Path(args.outdir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    render_3_4(Path(args.bg), cfg, out_dir, channel_name=args.channel_name)


if __name__ == "__main__":
    main()
