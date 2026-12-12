---
name: news-flash-card-video
description: Create 9:16 vertical silent breaking-news and tech/finance flash videos (7-22s) using the V2 Aurora-dark three-track engine (per-scene dynamic headlines, neon-framed full visuals/MP4 clips/upward K-line animations, minimal single-line or frameless bottom text, optional closing "我的观点" glass card only when an opinion is actually called for) or classic V1 grid-card layout, paired with mood-matched BGM from the user's Google Drive BGM library (including V-series viral beat tracks). Use when the user gives a news topic or event and asks for a short vertical news video, silent news card video, "无口播新闻视频", "快讯视频", "突发新闻短视频", "滚动素材新闻视频", or "上方标题+中间素材+下方新闻内容".
---
# news-flash-card-video (V2)

Produce high-retention 9:16 vertical silent breaking-news and tech/finance flash videos (1080x1920, 30fps, H.264/AAC) modeled on top-performing viral AI news formats.

## Architecture & Visual Modes

Consult `references/reference-benchmarks.md` for curated Google Drive benchmark videos and pacing blueprints before designing a new video.

### Default Mode: V2 Aurora Three-Track Engine (`scripts/render_news_v2.py`)

- **Aurora Deep-Black Skin**: Pure deep-black base (`#05070D`) with subtle cyan/purple corner aurora glow and a crisp neon-framed center stage (`992x956`) — clean, modern, and far more readable than heavy engineering grids.
- **Per-Scene Dynamic Headlines**: Top 2-line glass-pill headline changes dynamically on each scene (every 2–4 seconds) to keep viewers hooked through a multi-act narrative.
- **Non-Uniform Beat-Synced Pacing**: Each scene specifies its own `duration` (e.g., `2.4s` hook -> `2.6s` evidence -> `4.4s` dynamic video/K-line climax -> `3.7s` opinion card) with crisp `0.14s` fast slide transitions.
- **Multi-Modal Center Stage**: Seamlessly mix `photo` (real photos/screenshots with bold metric overlays or highlight boxes), `video` (real product/game demo MP4 clips), `frame_seq` (upward-only animated K-line bull runs), and `opinion_card` (frosted glass closing takeaway with subtle meme watermark).
- **Minimal Bottom Text (`bottom_mode`)**: Replace heavy multi-box bottom cards with one of three high-retention modes:
  1. `single_line` (default): Clean single-line centered caption with keyword highlight, leaving generous breathing room and platform safe zone.
  2. `center_text`: Frameless centered white summary lines on pure dark bottom (ideal for 7–15s rapid fact drops).
  3. `left_bar`: 3–4 compact lines with an accent left bar that flip per scene.

### Classic Mode (Optional): V1 Grid-Card Engine (`scripts/render_news_card.py`)

Use only when the user explicitly requests the classic dark architectural grid with a fixed 3-point bottom editorial card.

## Workflow

### Step 1: Fact-Check & Design a Multi-Act Hook

1. Verify primary sources (official blogs, filings, GitHub, real-time stock data via `google_finance`).
2. Structure the story with contrast/reversal and internet-native humor (e.g., CEO reversal hook -> counter-intuitive tech breakthrough -> real hardware/evidence -> upward-only dynamic K-line or demo video -> optional sharp "我的观点" closing card, only when warranted; see Opinion Card Rule).

### Opinion Card Rule (SONG, 2026-12-12)

- The closing "我的观点" card is **optional, never mandatory**. Do not add it to every video by default.
- **Intro / explainer / factual news videos** (e.g. introducing a new model, product, or feature): skip the opinion card unless the user asks for one. End on the last fact scene, an availability/pricing card, or a plain factual recap instead. Forcing an opinion onto an introduction only drags the pacing.
- Add the opinion card only when the brief calls for a take: the user explicitly asks for 观点/点评, the story is controversy- or debate-driven, or there is a genuine judgment the user wants on record.
- When in doubt, follow the user's request for that specific video; no request for an opinion means no opinion card.

### Step 2: Gather High-Impact Real Visuals & Dynamic Climax

1. Prefer 100% real photos, official screenshots, hardware shots, meme hooks, and real demo MP4 clips over generic composite cards.
2. For stock/finance surges, generate an **upward-only bull-run animated K-line sequence** (`frame_seq`) with live surging price readout and peak shockwave pulse.

### Step 3: Select BGM (Drive `BGM` Library First)

Never synthesize BGM locally with Python or ffmpeg tones. Read `references/bgm-catalog.md` (synced with Google Doc `1CPuTi4leOoQX1ji5kSK_m2IZBzJfg4RmnDZaGBAdpRs` in Drive folder `1yiT8Q3nVfj9nBoCTZoMYczSJ2D7QS-OD`):

- **7–8s Rapid Flash / Drop**: Prefer `V-06` (1.6s heavy Drop), `V-08` (hype surge), `V-05` (breaking crisis), `V-09` (minimal tech), `V-10` (meme/chat).
- **10–16s Static+Dynamic Climax / Stock Surge**: Prefer `V-01` (15.8s Synthwave heavy drums), `V-04` (10.5s punchy business beat), `V-03` (16.1s light viral loop).
- **15–22s Multi-Act Breakdown + Opinion Card**: Prefer `V-02` (21.8s tech pulse with 14.5s Drop).
- **Commercial / Safe Original Long Tracks (30s)**: Prefer `N / D / H / E / O` Haimian Music originals in the same Drive folder.

Normalize audio to `-15.5` to `-16 LUFS` (`loudnorm=I=-15.5:TP=-1.5:LRA=11`) at 48kHz stereo with crisp fade-in (`0.10-0.18s`) and fade-out (`0.75-0.85s`).

### Step 4: Render & Inspect

1. Prepare a V2 JSON config (see `references/config_v2_template.json`) and run:
   `python3 scripts/render_news_v2.py --config <config.json>`
2. Verify via `ffprobe` (`1080x1920`, `30/1 fps`, `h264 yuv420p`, `aac 48kHz stereo`) and `volumedetect` (`mean_volume` `-15` to `-19 dB`, `max_volume <= -1.0 dB`).
3. Visually inspect every scene frame (`scene_01.png` .. `scene_0N.png`) to confirm zero clipping, crisp neon framing, and clean bottom safe zone before delivering.
