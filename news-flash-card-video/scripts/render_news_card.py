import argparse
import json
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def load_font(path, size, index=2):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(path, size)


def hex_to_rgb(hex_str, default=(146, 224, 18)):
    if not hex_str:
        return default
    s = hex_str.lstrip("#")
    if len(s) != 6:
        return default
    return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))


def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        return 4 * t * t * t
    return 1 - pow(-2 * t + 2, 3) / 2


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1 - pow(1 - t, 3)


def fit_cover(img, target_w, target_h, center_y=0.5):
    iw, ih = img.size
    scale = max(target_w / iw, target_h / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    max_top = nh - target_h
    top = max(0, min(max_top, int(round(max_top * center_y))))
    return resized.crop((left, top, left + target_w, top + target_h))


def draw_slanted_text(canvas, pos, text, font, fill, shear=0.14):
    """Draw italic-sheared bold text cleanly onto RGB canvas."""
    if not text:
        return 0
    tmp_draw = ImageDraw.Draw(canvas)
    bbox = tmp_draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = int(th * abs(shear)) + 16
    pad_y = 12
    layer = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((pad_x - bbox[0], pad_y - bbox[1]), text, font=font, fill=fill + (255,))
    sheared = layer.transform(
        layer.size,
        Image.Transform.AFFINE,
        (1, shear, -shear * pad_y, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    canvas.paste(sheared, (pos[0] - pad_x, pos[1] - pad_y), sheared)
    return tw


def build_press_release_plate(spec, w, h, accent_bright):
    img = Image.new("RGB", (w, h), (248, 250, 252))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, w, 66], fill=(15, 23, 42))
    d.rectangle([0, 66, w, 72], fill=accent_bright)
    f_brand = load_font(FONT_BOLD, 28, index=0)
    f_sub = load_font(FONT_REG, 20, index=0)
    brand = spec.get("brand", "NEWSROOM")
    sub = spec.get("header_sub", "PRESS RELEASE")
    pad_l = 44 if w >= 1040 else 34
    d.text((pad_l, 17), brand, font=f_brand, fill=accent_bright)
    bw = d.textbbox((0, 0), brand, font=f_brand)[2]
    d.text((pad_l + 18 + bw, 22), f"|  {sub}", font=f_sub, fill=(220, 226, 232))

    f_date = load_font(FONT_BOLD, 20, index=0)
    d.text((pad_l, 86), spec.get("date_line", ""), font=f_date, fill=(100, 116, 139))

    f_h1 = load_font(FONT_BOLD, 34, index=0)
    y = 118
    for hl in spec.get("title_lines", [])[:2]:
        d.text((pad_l, y), hl, font=f_h1, fill=(15, 23, 42))
        y += 40
    d.line([(pad_l, 208), (w - pad_l, 208)], fill=(220, 228, 238), width=2)

    f_body = load_font(FONT_REG, 22, index=0)
    f_body_b = load_font(FONT_BOLD, 22, index=0)
    y = 224
    for entry in spec.get("body_lines", [])[:10]:
        text = entry.get("text", "")
        hi = bool(entry.get("highlight", False))
        if hi:
            bbox = d.textbbox((pad_l, y), text, font=f_body_b)
            d.rounded_rectangle([bbox[0] - 6, bbox[1] - 2, bbox[2] + 6, bbox[3] + 4], radius=5, fill=(254, 240, 138))
            d.text((pad_l, y), text, font=f_body_b, fill=(15, 23, 42))
        else:
            d.text((pad_l, y), text, font=f_body, fill=(51, 65, 85))
        y += 33

    quote = spec.get("quote", "")
    if quote:
        d.rounded_rectangle([pad_l, 558, w - pad_l, 608], radius=10, fill=(238, 246, 226), outline=accent_bright, width=2)
        f_q = load_font(FONT_BOLD, 21, index=2)
        d.text((pad_l + 18, 571), quote, font=f_q, fill=(28, 48, 16))
    return img


def build_static_frame(cfg, accent_bright, box_rect, middle_layout):
    box_x, box_y, box_w, box_h, box_r = box_rect
    bg_top = (11, 18, 32)
    bg_bot = (7, 11, 20)
    grid_minor = (28, 44, 70)
    grid_major = (48, 74, 112)
    grid_node = (96, 152, 196)
    card_bg = (15, 23, 38)
    card_header = (22, 34, 54)
    card_border = (52, 74, 108)
    accent_dark_bg = (
        max(12, int(accent_bright[0] * 0.16)),
        max(18, int(accent_bright[1] * 0.18)),
        max(16, int(accent_bright[2] * 0.16)),
    )
    accent_border = (
        max(30, int(accent_bright[0] * 0.55)),
        max(40, int(accent_bright[1] * 0.60)),
        max(30, int(accent_bright[2] * 0.55)),
    )
    badge_color = hex_to_rgb(cfg.get("badge_color", "#E03131"), (224, 49, 49))
    headline_style = cfg.get("headline_style", "editorial_italic")

    canvas = Image.new("RGB", (W, H), bg_top)
    d = ImageDraw.Draw(canvas)

    # 1. Base dark gradient + subtle top accent glow
    for y in range(H):
        t = y / float(H)
        r = bg_top[0] + (bg_bot[0] - bg_top[0]) * t
        g = bg_top[1] + (bg_bot[1] - bg_top[1]) * t
        b = bg_top[2] + (bg_bot[2] - bg_top[2]) * t
        if y < 380:
            glow = (1.0 - y / 380.0) * 0.22
            r += accent_bright[0] * glow * 0.5
            g += accent_bright[1] * glow * 0.8
            b += accent_bright[2] * glow * 0.6
        d.line([(0, y), (W, y)], fill=(int(r), int(g), int(b)))

    # 2. Crisp dark architectural grid ON TOP of gradient & glow
    for gx in range(0, W, 48):
        d.line([(gx, 0), (gx, H)], fill=grid_major if gx % 144 == 0 else grid_minor, width=2 if gx % 144 == 0 else 1)
    for gy in range(0, H, 48):
        d.line([(0, gy), (W, gy)], fill=grid_major if gy % 144 == 0 else grid_minor, width=2 if gy % 144 == 0 else 1)
    for gx in range(144, W, 144):
        for gy in range(144, H, 144):
            d.line([(gx - 7, gy), (gx + 7, gy)], fill=grid_node, width=2)
            d.line([(gx, gy - 7), (gx, gy + 7)], fill=grid_node, width=2)

    d.rectangle([0, 0, W, 6], fill=card_border)
    d.rectangle([0, 0, 340, 6], fill=accent_bright)

    # --- TOP HEADLINE ---
    if headline_style == "editorial_italic":
        watermark = cfg.get("watermark", cfg.get("top_meta", ""))
        if watermark:
            f_wm = load_font(FONT_REG, 24, index=2)
            wb = d.textbbox((0, 0), watermark, font=f_wm)
            d.text((W - 52 - (wb[2] - wb[0]), 54), watermark, font=f_wm, fill=(165, 180, 200))

        hl1 = cfg.get("headline_line1", "")
        hl2 = cfg.get("headline_line2_accent", "") + cfg.get("headline_line2_rest", "")
        gold = hex_to_rgb(cfg.get("editorial_gold", "#FACC15"), (250, 204, 21))
        f_hl1 = load_font(FONT_BOLD, 66, index=2)
        f_hl2 = load_font(FONT_BOLD, 56, index=2)

        b1 = d.textbbox((0, 0), hl1, font=f_hl1)
        x1 = max(52, (W - (b1[2] - b1[0])) // 2)
        draw_slanted_text(canvas, (x1, 118), hl1, f_hl1, (248, 250, 252), shear=0.14)

        b2 = d.textbbox((0, 0), hl2, font=f_hl2)
        x2 = max(52, (W - (b2[2] - b2[0])) // 2)
        draw_slanted_text(canvas, (x2, 208), hl2, f_hl2, gold, shear=0.14)

        sub = cfg.get("subtitle", "")
        if sub:
            f_sub = load_font(FONT_REG, 25, index=2)
            sb = d.textbbox((0, 0), sub, font=f_sub)
            d.text(((W - (sb[2] - sb[0])) // 2, 294), sub, font=f_sub, fill=(185, 200, 220))
    else:
        f_badge = load_font(FONT_BOLD, 26, index=2)
        badge_text = cfg.get("badge", "突发快讯")
        bb = d.textbbox((0, 0), badge_text, font=f_badge)
        bw = (bb[2] - bb[0]) + 44
        d.rounded_rectangle([52, 48, 52 + bw, 94], radius=8, fill=badge_color)
        d.text((74, 54), badge_text, font=f_badge, fill=(255, 255, 255))

        f_meta = load_font(FONT_REG, 24, index=2)
        meta_text = cfg.get("top_meta", "")
        if meta_text:
            mb = d.textbbox((0, 0), meta_text, font=f_meta)
            d.text((W - 52 - (mb[2] - mb[0]), 57), meta_text, font=f_meta, fill=(148, 163, 184))

        f_hl = load_font(FONT_BOLD, 62, index=2)
        d.text((52, 114), cfg.get("headline_line1", ""), font=f_hl, fill=(245, 248, 252))
        hl2_accent = cfg.get("headline_line2_accent", "")
        hl2_rest = cfg.get("headline_line2_rest", "")
        d.text((52, 194), hl2_accent, font=f_hl, fill=accent_bright)
        aw = d.textbbox((0, 0), hl2_accent, font=f_hl)[2] if hl2_accent else 0
        d.text((52 + aw + (4 if aw else 0), 194), hl2_rest, font=f_hl, fill=(245, 248, 252))

        f_sub = load_font(FONT_REG, 27, index=2)
        d.text((52, 282), cfg.get("subtitle", ""), font=f_sub, fill=(195, 210, 230))
        d.rounded_rectangle([52, 336, W - 52, 344], radius=4, fill=(32, 46, 70))

    # Middle stage border
    if middle_layout == "full_bleed":
        d.line([(0, box_y - 2), (W, box_y - 2)], fill=accent_border, width=2)
        d.line([(0, box_y + box_h + 1), (W, box_y + box_h + 1)], fill=card_border, width=2)
    else:
        d.rounded_rectangle(
            [box_x - 3, box_y - 3, box_x + box_w + 3, box_y + box_h + 3],
            radius=box_r + 2,
            fill=None,
            outline=card_border,
            width=3,
        )

    # --- BOTTOM EDITORIAL NEWS CARD (y=1088..1646, leaves 274px safe zone) ---
    bc = cfg.get("bottom_card", {})
    cx1, cy1, cx2, cy2 = 52, 1088, W - 52, 1646
    d.rounded_rectangle([cx1, cy1, cx2, cy2], radius=24, fill=card_bg, outline=card_border, width=2)

    d.rounded_rectangle([cx1 + 1, cy1 + 1, cx2 - 1, cy1 + 76], radius=23, fill=card_header)
    d.rectangle([cx1 + 1, cy1 + 48, cx2 - 1, cy1 + 76], fill=card_header)
    d.rectangle([cx1 + 1, cy1 + 74, cx2 - 1, cy1 + 78], fill=accent_bright)

    f_pill = load_font(FONT_BOLD, 22, index=2)
    pill_text = bc.get("pill", "新闻要点")
    pb = d.textbbox((0, 0), pill_text, font=f_pill)
    pw = (pb[2] - pb[0]) + 32
    d.rounded_rectangle([cx1 + 26, cy1 + 20, cx1 + 26 + pw, cy1 + 56], radius=7, fill=accent_bright)
    d.text((cx1 + 42, cy1 + 24), pill_text, font=f_pill, fill=(10, 18, 10))

    f_ctitle = load_font(FONT_BOLD, 28, index=2)
    d.text((cx1 + 44 + pw, cy1 + 21), bc.get("title", "核心内容"), font=f_ctitle, fill=(245, 248, 252))

    f_cmeta = load_font(FONT_REG, 21, index=0)
    cm = bc.get("meta", "")
    if cm:
        cmb = d.textbbox((0, 0), cm, font=f_cmeta)
        d.text((cx2 - 26 - (cmb[2] - cmb[0]), cy1 + 27), cm, font=f_cmeta, fill=(148, 163, 184))

    f_tag = load_font(FONT_BOLD, 23, index=2)
    f_txt = load_font(FONT_REG, 29, index=2)
    iy = cy1 + 102
    for item in bc.get("items", [])[:3]:
        tag = item.get("tag", "")
        l1 = item.get("line1", "")
        l2 = item.get("line2", "")
        d.rounded_rectangle([cx1 + 26, iy + 5, cx1 + 146, iy + 45], radius=8, fill=accent_dark_bg, outline=accent_border, width=1)
        d.text((cx1 + 39, iy + 10), tag, font=f_tag, fill=accent_bright)
        d.text((cx1 + 166, iy + 1), l1, font=f_txt, fill=(245, 248, 252))
        d.text((cx1 + 166, iy + 41), l2, font=f_txt, fill=(212, 222, 236))
        iy += 102

    quote = bc.get("quote", "")
    if quote:
        qy1, qy2 = cy2 - 108, cy2 - 26
        d.rounded_rectangle([cx1 + 26, qy1, cx2 - 26, qy2], radius=12, fill=accent_dark_bg, outline=accent_border, width=2)
        d.rounded_rectangle([cx1 + 26, qy1 + 12, cx1 + 34, qy2 - 12], radius=3, fill=accent_bright)
        f_q = load_font(FONT_BOLD, 27, index=2)
        d.text((cx1 + 52, qy1 + 23), quote, font=f_q, fill=(235, 248, 224))

    return canvas


def get_slide_frame(slide_img, is_zoom, progress, box_w, box_h):
    if not is_zoom:
        return slide_img.copy()
    sw, sh = slide_img.size
    zoom = 1.0 + 0.055 * progress
    cw = box_w / zoom
    ch = box_h / zoom
    cx, cy = sw / 2.0, sh / 2.0
    return slide_img.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((box_w, box_h), Image.Resampling.BILINEAR)


def compose_slide_with_caption(img, cap, src, scrim, f_cap, f_src, box_h):
    rgba = Image.alpha_composite(img.convert("RGBA"), scrim)
    md = ImageDraw.Draw(rgba)
    if cap:
        md.text((32, box_h - 76), cap, font=f_cap, fill=(255, 255, 255, 250))
    if src:
        md.text((32, box_h - 40), src, font=f_src, fill=(210, 220, 234, 225))
    return rgba.convert("RGB")


def apply_opening_zoom_blur(img, local_t, hook_dur=0.30):
    """Subtle radial/scale zoom-blur punch-in isolated strictly inside the middle stage."""
    if local_t >= hook_dur:
        return img
    p = ease_out_cubic(local_t / hook_dur)
    scale = 1.18 - 0.18 * p
    w, h = img.size
    nw, nh = int(round(w * scale)), int(round(h * scale))
    zoomed = img.resize((nw, nh), Image.Resampling.BILINEAR)
    left, top = (nw - w) // 2, (nh - h) // 2
    cropped = zoomed.crop((left, top, left + w, top + h))
    blur_r = (1.0 - p) * 6.5
    return cropped.filter(ImageFilter.GaussianBlur(radius=blur_r)) if blur_r > 0.3 else cropped


def transition_page_curl(prev_img, cur_img, e):
    """Diagonal page-peel wipe with soft fold edge highlight for document/announcement reveals."""
    w, h = prev_img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    # Peel diagonal advances from bottom-right to top-left
    diag_span = w + h
    cut = int(diag_span * e)
    poly = [(w, h), (w - cut, h), (w, h - cut)]
    md.polygon(poly, fill=255)
    out = Image.composite(cur_img, prev_img, mask)
    # Crisp light fold crease along the peel line
    od = ImageDraw.Draw(out)
    od.line([(w - cut, h), (w, h - cut)], fill=(235, 242, 252), width=4)
    return out


def transition_zoom_blur(prev_img, cur_img, e):
    """Fast center-push zoom blur transition between two slides."""
    w, h = prev_img.size
    peak = 1.0 - abs(2.0 * e - 1.0)  # peaks at e=0.5
    if e < 0.5:
        scale = 1.0 + 0.24 * (e * 2.0)
        base = prev_img
    else:
        scale = 1.24 - 0.24 * ((e - 0.5) * 2.0)
        base = cur_img
    nw, nh = int(round(w * scale)), int(round(h * scale))
    zoomed = base.resize((nw, nh), Image.Resampling.BILINEAR)
    cropped = zoomed.crop(((nw - w) // 2, (nh - h) // 2, (nw - w) // 2 + w, (nh - h) // 2 + h))
    blur_r = peak * 9.0
    return cropped.filter(ImageFilter.GaussianBlur(radius=blur_r)) if blur_r > 0.3 else cropped


def mix_transition_sfx(audio_wav, sfx_path, slide_starts, duration, out_wav):
    """Layer subtle transition SFX at slide boundaries onto the master BGM track."""
    if not sfx_path or not os.path.exists(sfx_path) or not slide_starts:
        return audio_wav
    inputs = ["-i", audio_wav]
    filters = ["[0:a]volume=1.0[bgm]"]
    mix_labels = ["[bgm]"]
    for idx, ts in enumerate(slide_starts, 1):
        inputs.extend(["-i", sfx_path])
        delay_ms = max(0, int(round(ts * 1000)))
        filters.append(f"[{idx}:a]aresample=48000,volume=0.22,adelay={delay_ms}|{delay_ms}[s{idx}]")
        mix_labels.append(f"[s{idx}]")
    filters.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]")
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "48000", "-ac", "2", "-t", f"{duration:.3f}", out_wav]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return out_wav


def main():
    parser = argparse.ArgumentParser(description="Render 9:16 silent news flash card video.")
    parser.add_argument("--config", required=True, help="Path to JSON configuration file.")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    duration = float(cfg.get("duration", 9.0))
    total_frames = int(round(FPS * duration))
    default_trans = cfg.get("transition", "scroll")
    trans_dur = float(cfg.get("transition_duration", 0.35))
    opening_zoom_blur = bool(cfg.get("opening_zoom_blur", True))
    accent_bright = hex_to_rgb(cfg.get("accent_color", "#92E012"), (146, 224, 18))
    middle_layout = cfg.get("middle_layout", "full_bleed")

    if middle_layout == "full_bleed":
        box_x, box_y, box_w, box_h, box_r = 0, 368, W, 696, 0
    else:
        box_x, box_y, box_w, box_h, box_r = 52, 368, 976, 696, 24

    slides_cfg = cfg["slides"]
    slide_dur = duration / len(slides_cfg)
    sw, sh = int(box_w * 1.08), int(box_h * 1.08)

    slides = []
    for s in slides_cfg:
        stype = s.get("type", "photo")
        trans = s.get("transition", default_trans)
        if stype == "press_release":
            im = build_press_release_plate(s, box_w, box_h, accent_bright)
            slides.append((im, False, s.get("caption", ""), s.get("source", ""), trans))
        else:
            raw = Image.open(s["path"]).convert("RGB")
            is_z = bool(s.get("zoom", True)); im = fit_cover(raw, sw if is_z else box_w, sh if is_z else box_h, center_y=float(s.get("center_y", 0.5)))
            slides.append((im, bool(s.get("zoom", True)), s.get("caption", ""), s.get("source", ""), trans))

    base_canvas = build_static_frame(cfg, accent_bright, (box_x, box_y, box_w, box_h, box_r), middle_layout)
    mask = Image.new("L", (box_w, box_h), 255 if box_r == 0 else 0)
    if box_r > 0:
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, box_w, box_h], radius=box_r, fill=255)

    scrim = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(box_h - 104, box_h):
        t_y = (y - (box_h - 104)) / 104.0
        a = int(215 * min(1.0, t_y * 1.35))
        sd.line([(0, y), (box_w, y)], fill=(10, 14, 24, a))

    f_cap = load_font(FONT_BOLD, 26, index=2)
    f_src = load_font(FONT_REG, 19, index=2)

    out_mp4 = cfg["output_mp4"]
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    inspect_dir = cfg.get("inspect_dir")
    if inspect_dir:
        os.makedirs(inspect_dir, exist_ok=True)

    # Optional SFX mix at slide transitions
    audio_input = cfg["audio_wav"]
    sfx_path = cfg.get("sfx_path")
    if sfx_path:
        slide_starts = [i * slide_dur for i in range(1, len(slides))]
        mixed_wav = os.path.join(os.path.dirname(os.path.abspath(out_mp4)), "_mixed_audio.wav")
        audio_input = mix_transition_sfx(audio_input, sfx_path, slide_starts, duration, mixed_wav)

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", audio_input,
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{duration:.3f}",
        "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    sample_indices = {int((i + 0.5) * slide_dur * FPS): f"frame_{i+1:02d}.png" for i in range(len(slides))}

    for f_idx in range(total_frames):
        t = f_idx / FPS
        slide_idx = min(int(t / slide_dur), len(slides) - 1)
        local_t = t - slide_idx * slide_dur
        local_p = min(1.0, local_t / slide_dur)

        cur_img, cur_zoom, cur_cap, cur_src, cur_trans = slides[slide_idx]
        cur_composed = compose_slide_with_caption(
            get_slide_frame(cur_img, cur_zoom, local_p, box_w, box_h),
            cur_cap,
            cur_src,
            scrim,
            f_cap,
            f_src,
            box_h,
        )

        if slide_idx == 0 and opening_zoom_blur:
            mid_final = apply_opening_zoom_blur(cur_composed, local_t, hook_dur=0.30)
        elif slide_idx > 0 and local_t < trans_dur:
            p_img, p_zoom, p_cap, p_src, _ = slides[slide_idx - 1]
            prev_composed = compose_slide_with_caption(
                get_slide_frame(p_img, p_zoom, 1.0, box_w, box_h),
                p_cap,
                p_src,
                scrim,
                f_cap,
                f_src,
                box_h,
            )
            e = ease_in_out_cubic(local_t / trans_dur)
            if cur_trans == "scroll":
                offset = int(round(box_w * e))
                mid_final = Image.new("RGB", (box_w, box_h), (10, 14, 24))
                mid_final.paste(prev_composed, (-offset, 0))
                mid_final.paste(cur_composed, (box_w - offset, 0))
            elif cur_trans == "page_curl":
                mid_final = transition_page_curl(prev_composed, cur_composed, e)
            elif cur_trans == "zoom_blur":
                mid_final = transition_zoom_blur(prev_composed, cur_composed, e)
            else:
                mid_final = Image.blend(prev_composed, cur_composed, e)
        else:
            mid_final = cur_composed

        frame = base_canvas.copy()
        frame.paste(mid_final, (box_x, box_y), mask)

        if cfg.get("headline_style", "editorial_italic") == "card_badge":
            fd = ImageDraw.Draw(frame)
            bar_w = int((W - 104) * ((f_idx + 1) / total_frames))
            if bar_w > 6:
                fd.rounded_rectangle([52, 336, 52 + bar_w, 344], radius=4, fill=accent_bright)

        if inspect_dir and f_idx in sample_indices:
            frame.save(os.path.join(inspect_dir, sample_indices[f_idx]))

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}): {err}")
    print("Rendered:", out_mp4)


if __name__ == "__main__":
    main()
