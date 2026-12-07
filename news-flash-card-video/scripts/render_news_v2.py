import argparse
import json
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def load_font(path, size, index=2):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(path, size)


def hex_to_rgb(hex_str, default=(56, 189, 248)):
    if not hex_str:
        return default
    s = hex_str.lstrip("#")
    if len(s) != 6:
        return default
    return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def fit_cover(img, tw, th, cy=0.5):
    iw, ih = img.size
    s = max(tw / iw, th / ih)
    nw, nh = int(round(iw * s)), int(round(ih * s))
    r = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = max(0, min(nh - th, int(round((nh - th) * cy))))
    return r.crop((left, top, left + tw, top + th))


def build_aurora_bg():
    bg = Image.new("RGB", (W, H), (5, 7, 13))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-180, -160, 720, 620], fill=(14, 116, 144, 52))
    gd.ellipse([420, 1260, 1280, 2120], fill=(88, 28, 135, 58))
    gd.ellipse([180, 420, 900, 1180], fill=(30, 58, 138, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=140))
    return Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB")


def draw_top_title(canvas, line1, line2, accent_rgb):
    d = ImageDraw.Draw(canvas, "RGBA")
    f1 = load_font(FONT_BOLD, 62, 2)
    f2 = load_font(FONT_BOLD, 54, 2)
    if line1:
        b1 = d.textbbox((0, 0), line1, font=f1)
        w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
        x1, y1 = (W - w1) // 2, 152
        d.rounded_rectangle([x1 - 28, y1 - 12, x1 + w1 + 28, y1 + h1 + 20], radius=16, fill=(14, 18, 30, 210), outline=(45, 58, 86, 180), width=2)
        d.text((x1 - b1[0], y1 - b1[1]), line1, font=f1, fill=(248, 250, 252, 255))
    if line2:
        b2 = d.textbbox((0, 0), line2, font=f2)
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
        x2, y2 = (W - w2) // 2, 256
        d.rounded_rectangle([x2 - 28, y2 - 12, x2 + w2 + 28, y2 + h2 + 20], radius=16, fill=(14, 18, 30, 210), outline=accent_rgb + (190,), width=2)
        d.text((x2 - b2[0], y2 - b2[1]), line2, font=f2, fill=accent_rgb + (255,))


def draw_bottom_area(canvas, mode, payload):
    d = ImageDraw.Draw(canvas, "RGBA")
    if mode == "single_line" and payload:
        f = load_font(FONT_BOLD, 34, 2)
        parts = [(seg["text"], hex_to_rgb(seg.get("color", "#E2E8F0"), (226, 232, 240))) for seg in payload]
        widths = [d.textbbox((0, 0), t, font=f)[2] for t, _ in parts]
        total_w = sum(widths)
        x, y = (W - total_w) // 2, 1456
        d.rounded_rectangle([max(36, x - 30), y - 16, min(W - 36, x + total_w + 30), y + 54], radius=14, fill=(12, 16, 28, 205))
        cx = x
        for (txt, col), tw in zip(parts, widths):
            d.text((cx, y), txt, font=f, fill=col + (255,))
            cx += tw
    elif mode == "center_text" and payload:
        f = load_font(FONT_BOLD, 31, 2)
        y = 1412
        for line in payload[:6]:
            w = d.textbbox((0, 0), line, font=f)[2]
            d.text(((W - w) // 2, y), line, font=f, fill=(241, 245, 249, 255))
            y += 44
    elif mode == "left_bar" and payload:
        f = load_font(FONT_BOLD, 31, 2)
        y = 1418
        d.rounded_rectangle([54, y, 62, y + len(payload[:4]) * 48 - 10], radius=4, fill=(56, 189, 248, 255))
        for line in payload[:4]:
            d.text((84, y), line, font=f, fill=(241, 245, 249, 255))
            y += 48


def build_opinion_card(spec, sw, sh):
    bg_path = spec.get("bg_image")
    dark = Image.new("RGB", (sw, sh), (10, 12, 24))
    if bg_path and os.path.exists(bg_path):
        im_bg = fit_cover(Image.open(bg_path).convert("RGB"), sw, sh, cy=0.35)
        base = Image.blend(dark, im_bg, float(spec.get("bg_opacity", 0.16)))
    else:
        base = dark
    sheen = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.ellipse([-120, -100, 560, 500], fill=(56, 189, 248, 42))
    sd.ellipse([480, 420, 1120, 1080], fill=(168, 85, 247, 52))
    sheen = sheen.filter(ImageFilter.GaussianBlur(radius=90))
    im = Image.alpha_composite(base.convert("RGBA"), sheen).convert("RGB")
    d = ImageDraw.Draw(im)

    title = spec.get("title", "我的观点")
    ft = load_font(FONT_BOLD, 54, 2)
    tw = d.textbbox((0, 0), title, font=ft)[2]
    d.text(((sw - tw) // 2, 72), title, font=ft, fill=(248, 250, 252))
    d.rounded_rectangle([(sw - 120) // 2, 148, (sw + 120) // 2, 154], radius=3, fill=(250, 204, 21))

    oy = 216
    for entry in spec.get("lines", []):
        txt = entry["text"]
        col = hex_to_rgb(entry.get("color", "#F8FAFC"), (248, 250, 252))
        d.text((68, oy), txt, font=load_font(FONT_BOLD, 37, 2), fill=col)
        oy += 76

    disc = spec.get("disclaimer", "个人观点 · 仅供参考")
    if disc:
        fdc = load_font(FONT_REG, 24, 2)
        dw = d.textbbox((0, 0), disc, font=fdc)[2]
        d.rounded_rectangle([(sw - dw) // 2 - 28, sh - 124, (sw + dw) // 2 + 28, sh - 74], radius=24, fill=(15, 23, 42), outline=(100, 116, 139), width=1)
        d.text(((sw - dw) // 2, sh - 114), disc, font=fdc, fill=(180, 196, 216))
    return im


def load_video_clip_frames(video_path, dur, sw, sh, start_s=0.0):
    n_frames = max(1, int(round(dur * FPS)))
    cmd = [
        "ffmpeg", "-v", "error", "-ss", f"{start_s:.3f}", "-t", f"{dur:.3f}",
        "-i", video_path,
        "-vf", f"fps={FPS},scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = sw * sh * 3
    frames = []
    for i in range(0, len(raw) - frame_bytes + 1, frame_bytes):
        frames.append(Image.frombytes("RGB", (sw, sh), raw[i : i + frame_bytes]))
    return frames[:n_frames] if frames else [Image.new("RGB", (sw, sh), (10, 14, 24))]


def main():
    parser = argparse.ArgumentParser(description="Render V2 Aurora three-track vertical news flash video.")
    parser.add_argument("--config", required=True, help="Path to V2 JSON config.")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    sx, sy, sw, sh, sr = 44, 412, 992, 956, 30
    stage_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(stage_mask).rounded_rectangle([0, 0, sw, sh], radius=sr, fill=255)
    bg_base = build_aurora_bg()

    bottom_mode = cfg.get("bottom_mode", "single_line")
    trans_dur = float(cfg.get("transition_duration", 0.14))

    scenes = []
    cur_t = 0.0
    for sc in cfg["scenes"]:
        dur = float(sc["duration"])
        kind = sc.get("type", "photo")
        if kind == "frame_seq":
            files = sorted([os.path.join(sc["dir"], fn) for fn in os.listdir(sc["dir"]) if fn.endswith(".png")])
            data = [Image.open(fp).convert("RGB").resize((sw, sh), Image.Resampling.LANCZOS) for fp in files]
        elif kind == "video":
            data = load_video_clip_frames(sc["path"], dur, sw, sh, start_s=float(sc.get("start_s", 0.0)))
        elif kind == "opinion_card":
            data = build_opinion_card(sc, sw, sh)
        else:
            data = fit_cover(Image.open(sc["path"]).convert("RGB"), sw, sh, cy=float(sc.get("center_y", 0.5)))

        scenes.append({
            "start": cur_t, "end": cur_t + dur, "dur": dur,
            "kind": kind, "data": data, "zoom": bool(sc.get("zoom", False)),
            "accent": hex_to_rgb(sc.get("accent_color", "#38BDF8")),
            "t1": sc.get("title_line1", cfg.get("title_line1", "")),
            "t2": sc.get("title_line2", cfg.get("title_line2", "")),
            "bottom": sc.get("bottom", cfg.get("bottom")),
        })
        cur_t += dur

    total_dur = cur_t
    total_frames = int(round(total_dur * FPS))
    out_mp4 = cfg["output_mp4"]
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    inspect_dir = cfg.get("inspect_dir")
    if inspect_dir:
        os.makedirs(inspect_dir, exist_ok=True)

    def get_stage(idx, local_p):
        sc = scenes[idx]
        if sc["kind"] in ("frame_seq", "video"):
            arr = sc["data"]
            return arr[min(len(arr) - 1, max(0, int(local_p * len(arr))))]
        im = sc["data"]
        if sc["zoom"]:
            z = 1.0 + 0.035 * local_p
            cw, ch = sw / z, sh / z
            cx, cy = sw / 2.0, sh / 2.0
            return im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((sw, sh), Image.Resampling.BILINEAR)
        return im

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-", "-i", cfg["audio_wav"],
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total_dur:.3f}", "-movflags", "+faststart", out_mp4
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    samples = {int(round((sc["start"] + sc["dur"] * 0.65) * FPS)): f"scene_{i+1:02d}.png" for i, sc in enumerate(scenes)}

    for fi in range(total_frames):
        t = fi / FPS
        s_idx = len(scenes) - 1
        for i, sc in enumerate(scenes):
            if sc["start"] <= t < sc["end"]:
                s_idx = i
                break
        sc = scenes[s_idx]
        local_t = t - sc["start"]
        local_p = min(1.0, local_t / sc["dur"])

        cur_stage = get_stage(s_idx, local_p)
        if s_idx > 0 and local_t < trans_dur:
            prev_stage = get_stage(s_idx - 1, 1.0)
            e = ease_out_cubic(local_t / trans_dur)
            off = int(round(sw * e))
            stage = Image.new("RGB", (sw, sh), (5, 7, 13))
            stage.paste(prev_stage, (-off, 0))
            stage.paste(cur_stage, (sw - off, 0))
        else:
            stage = cur_stage

        frame = bg_base.copy()
        draw_top_title(frame, sc["t1"], sc["t2"], sc["accent"])
        frame.paste(stage, (sx, sy), stage_mask)
        fd = ImageDraw.Draw(frame, "RGBA")
        fd.rounded_rectangle([sx - 6, sy - 6, sx + sw + 6, sy + sh + 6], radius=sr + 5, outline=sc["accent"] + (75,), width=6)
        fd.rounded_rectangle([sx - 2, sy - 2, sx + sw + 2, sy + sh + 2], radius=sr + 1, outline=sc["accent"] + (235,), width=3)
        draw_bottom_area(frame, bottom_mode, sc["bottom"])

        if inspect_dir and fi in samples:
            frame.save(os.path.join(inspect_dir, samples[fi]))
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg failed: {err}")
    print("Rendered V2:", out_mp4)


if __name__ == "__main__":
    main()
