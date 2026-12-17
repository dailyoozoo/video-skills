---
name: news-flash-card-video
description: Create 9:16 or 3:4 vertical silent breaking-news and tech/finance flash videos (6-22s) using the V2 Aurora-dark three-track engine (per-scene dynamic headlines, neon-framed full visuals/MP4 clips/upward K-line animations, minimal single-line or frameless bottom text, optional closing "我的观点" glass card only when an opinion is actually called for) or flexible benchmark-inspired visual styles (full-screen dynamic video + frameless paging text, FACT CHECKED 5-bullet card, 3:4 anti-occlusion geek layout, 7s comment-screenshot twist), prioritizing the user's Google Drive people/ media library and mood-matched BGM from the expanded Google Drive BGM library (V-01..V-19 / N/D/H/E/O/C + T/B/S/M series). Use when the user gives a news topic or event and asks for a short vertical news video, silent news card video, "无口播新闻视频", "快讯视频", "突发新闻短视频", "滚动素材新闻视频", or "上方标题+中间素材+下方新闻内容".
---
# news-flash-card-video (V2.3)

Produce high-retention vertical silent breaking-news and tech/finance flash videos (`1080x1920` 9:16 or `1080x1440` 3:4 for WeChat Channels anti-occlusion, 30fps, H.264/AAC) modeled on top-performing viral AI/finance news formats — while staying visually varied rather than repeating one rigid mold.

## Architecture, Benchmark Styles & Flexibility

Consult `references/reference-benchmarks.md` for curated Google Drive benchmark videos (including the 2026-12-14 6-creator / 60-video WeChat Channels benchmark library), the prioritized `people/` asset library, and mix-and-match visual techniques before designing a new video.

**Anti-Repetition Principle (Keep Styles Fresh)**: Lock only the quality red lines (firsthand verified facts, zero clipping/UI occlusion, crisp readability, normalized real BGM, frame-by-frame visual inspection). Keep visual skin, aspect ratio, bottom layout, and BGM **modular and varied** — across any 3 consecutive videos, vary at least two of: aspect ratio/skin, bottom text layout, or BGM mood so the channel never feels like a repetitive template factory.

### Default Mode: V2 Aurora Three-Track Engine (`scripts/render_news_v2.py`)

- **Aurora Deep-Black Skin**: Pure deep-black base (`#05070D`) with subtle cyan/purple corner aurora glow and a crisp neon-framed center stage (`992x956`) — clean, modern, and far more readable than heavy engineering grids.
- **Per-Scene Dynamic Headlines**: Top 2-line glass-pill headline changes dynamically on each scene (every 2–4 seconds) to keep viewers hooked through a multi-act narrative.
- **Non-Uniform Beat-Synced Pacing**: Each scene specifies its own `duration` (e.g., `2.4s` hook -> `2.6s` evidence -> `4.4s` dynamic video/K-line climax -> `3.7s` optional opinion/comment twist) with crisp `0.14s` fast slide transitions.
- **Multi-Modal Center Stage**: Seamlessly mix `photo` (real photos/screenshots with bold metric overlays or highlight boxes), `video` (real product/game demo MP4 clips or curated `people/` B-roll), `frame_seq` (upward-only animated K-line bull runs), and `opinion_card` (**optional** frosted glass closing takeaway — only include when the user asks for commentary/viewpoints or the topic clearly needs an opinion wrap-up; omit by default for pure news flashes).
- **Flexible Benchmark Visual Techniques (Mix & Match by Topic, see `references/reference-benchmarks.md`)**:
  1. **Full-Screen Dynamic B-Roll + Frameless Paging Big Text** (风口财经 style): Best for macro finance, stock surges, or major announcements — full-bleed motion video/K-line background + bottom dark vignette + alternating yellow/white frameless text flipping every 2–4s.
  2. **FACT CHECKED 5-Bullet Rapid Fact Card** (AI奇点观测局 style): Best for multi-fact digests/policy rules — `新闻速览 / FACT CHECKED` trust header + 5 crisp 12–18 char vertical-bar facts (high save rate).
  3. **3:4 Anti-Occlusion Geek Layout** (`1080x1440`, GeekTechs / AI.Easy style): Best for WeChat Channels — naturally avoids bottom caption and right interaction-bar overlap, pairs cleanly with infographics/comic explainers and seamless 3:4 cover reuse.
  4. **7s Comment-Screenshot Punchline Ending** (科技圈大咖 / AI.Easy style): Best for tech drama or ironic news — end the final 1.5–2s with a sharp real comment/tweet punchline screenshot to drive group shares.
- **Minimal Bottom Text (`bottom_mode`)**: Choose from `single_line` (default clean centered caption with keyword highlight), `center_text` (frameless centered white summary lines on pure dark bottom), or `left_bar` (3–4 compact lines with an accent left bar that flip per scene).

### Classic Mode (Optional): V1 Grid-Card Engine (`scripts/render_news_card.py`)

Use only when the user explicitly requests the classic dark architectural grid with a fixed 3-point bottom editorial card.

## Workflow

### Step 1: Fact-Check & Design a Multi-Act Hook

1. Verify primary sources (official blogs, filings, GitHub, real-time stock data via `google_finance`). Never use relative time words like "今天/昨天".
2. Structure the story with contrast/reversal and internet-native clarity (e.g., CEO reversal hook -> counter-intuitive tech breakthrough -> real hardware/evidence -> upward-only dynamic K-line or demo video -> optional comment punchline or "我的观点" card if requested).

### Opinion Card Rule (SONG, 2026-12-12)

- The closing "我的观点" card is **optional, never mandatory**. Do not add it to every video by default.
- **Intro / explainer / factual news videos** (e.g. introducing a new model, product, or feature): skip the opinion card unless the user asks for one. End on the last fact scene, an availability/pricing card, or a plain factual recap instead. Forcing an opinion onto an introduction only drags the pacing.
- Add the opinion card only when the brief calls for a take: the user explicitly asks for 观点/点评, the story is controversy- or debate-driven, or there is a genuine judgment the user wants on record.
- When in doubt, follow the user's request for that specific video; no request for an opinion means no opinion card.

### Step 2: Gather High-Impact Real Visuals & Dynamic Climax

1. **Prioritize Curated `people/` Media Library First**: Before searching the web for tech/finance figures or B-roll, check `people_素材场景标注索引表` (`1yz6Q7y_nUAXn4OYzKjf5JxvmhoDA7ENJKmXz-M9cqfI`, inside `people/` folder `1S3U2YOmDXOaFvkChbH7IgBqLAmxVvpAd` under shared root `1nQgsXjZQ-aXmOSSIB4C8dv0im34Iu5N6`). It catalogs 60 audited photos/clips across `jensen_huang`, `elon_musk`, `sam_altman`, `donald_trump`, `liang_wenfeng`, `dario_amodei`, and `_通用玩梗与空镜` (`1_5GvH-WebwQPnm3tJUkcaYTJh5dJHEFy`). For clips `>10 MB`, download directly in the VM via `https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t` (with the `Google-Agent` User-Agent).
2. **Selective AI Parody / Meme Hooks**: In lighthearted, ironic, or reversal news moments, you may selectively insert 2–4s clips tagged `玩梗/点缀可用` to boost shareability — clearly framed via top headline or bottom text so viewers know it is playful commentary, never factual footage.
3. **Real Evidence & Upward K-Lines**: Prefer 100% real photos, official screenshots, hardware shots, and real demo MP4 clips over generic composite cards. For stock/finance surges, generate an **upward-only bull-run animated K-line sequence** (`frame_seq`) with live surging price readout and peak shockwave pulse.

### Step 3: Select BGM (Expanded Drive `BGM` Library First)

Never synthesize BGM locally with Python or ffmpeg tones. Read `references/bgm-catalog.md` (synced with Google Doc `1CPuTi4leOoQX1ji5kSK_m2IZBzJfg4RmnDZaGBAdpRs` in Drive folder `1yiT8Q3nVfj9nBoCTZoMYczSJ2D7QS-OD`) and actively rotate across **all 11 series (`V-01..V-19 / N / D / H / E / O / C + T-01..T-06 / B / S / M`)** rather than repeating the same few tracks:

- **Cross-Creator Viral Picks (2026-12-14 Verified Pure-Instrumental)**:
  - Breaking macro/tech authority: `V-11` (11.1s urgent pizzicato strings, 5× viral hit)
  - Everyday AI product / geek flash: `V-12` (10.7s punchy tech bass pluck, 8× viral hit)
  - 12–18s tech demo / architecture: `V-13` (16.5s dark synthwave) or `V-14` (15.1s bright progressive electronic)
  - 7–9s stock surge / policy drop: `V-15` (8.5s heavy rock brass), `V-17` (8.2s war-drum 3.8s Drop), `V-18` (7.5s dark phonk bass), `V-19` (7.5s soaring electric guitar rock)
  - Lighthearted tech news / trivia: `V-16` (13.0s upbeat funk jazz sax)
  - 20–58s long visual story without voiceover: `T-06` (58.1s clean chill trap)
- **Classic High-Energy Picks**: `V-06` (1.6s heavy Drop), `V-08` (hype surge), `V-05` (breaking crisis), `V-09` (minimal tech), `V-10` (meme/chat), `V-01`/`V-02`/`V-03`/`V-04`, plus climax slices of `T/B/S/M`, `C-01`–`C-08`, and `N/D/H/E/O` originals.

**Mandatory Loudness Normalization**: Orchestral/cinematic tracks (`B-04`, `S-01`, `S-05`, `M-01`) are mastered much quieter (`-21` to `-29 dB`) than electronic/epic tracks (`S-03`, `T-02`, `M-02`, `M-06` at `-6.9` to `-8.5 dB`). Always normalize to `-15.5` to `-16 LUFS` (`loudnorm=I=-15.5:TP=-1.5:LRA=11`) at 48kHz stereo with crisp fade-in (`0.10-0.18s`) and fade-out (`0.75-0.85s`).

### Benchmark Execution Rules (verified against competitor originals, 2026-12-15)

These came from frame-by-frame checks of the collected competitor videos (风口财经 / AI奇点观测局 / AI.Easy / GeekTechs). They override looser wording elsewhere in this skill:

1. **Look at the keyframes first**: before rendering, open the matching `references/style-keyframes/B*.jpg` and build to that layout. Do not invent a layout from the text rules alone; deliver only after a side-by-side check against the benchmark.
2. **Fixed title**: in benchmark styles (B1/B2/B3) the 2–3 line headline + strip stay identical from first frame to last; only the center stage changes. Per-scene changing headlines belong only to the V2 Aurora engine mode.
3. **Center pace ~1s per visual**: a 6–9s flash carries 7–9 center visuals. A 2s+ static scene reads as a slideshow next to competitors.
4. **Real visuals first, designed cards last**: person / screenshot / demo recording / chart for every center slot. Before drawing a card, search reviews and official demos for GIFs or screen recordings of the actual product in use. Designed cards only for big numbers and option lists that have no real visual.
5. **Bottom block is persistent**: FACT CHECKED 5 lines (or the bottom paragraph) stay on screen the whole video, optionally highlighting the current line. Never show it for only one scene.
6. **Platform safe zone (9:16)**: all key text ends above **85% of frame height** (y ≤ 1632 on 1080×1920); the bottom 15% is platform caption/music UI. Keep key text left of x=880 to clear the right interaction rail. Competitors measured: AI奇点 bottom block ends ~87%, AI.Easy ~80%, 风口财经 ~82%. 3:4 avoids this by centering, which is why GeekTechs can write to the edge.

### 劲牌十版教训 (SONG corrections, 2026-12-17)

One news item went v1-v10 because each fix changed the layout without first measuring the competitor or completing the material inventory. These rules are hard gates, checked before the first render:

1. **Measure the competitor's motion, not just its layout**: scene count and seconds per scene, camera direction and speed, how text enters (eased fade-rise vs hard cut), what stays pinned. A 13s competitor with 4 scenes at ~3s each is not a 12-scene 1s-cut flash; copying its skin at the wrong rhythm reads as a shaking slideshow. Whole-page zoom/pan that moves title and bottom text is banned; the frame stays pinned, only the center visual moves, single direction, slow.
2. **Complete the material inventory before designing**: pull every image from the source article(s) and list them; search for the people, workplace, product, building and posts the story names. State plainly how many real images exist (劲牌 had exactly 3 public ones) instead of padding. One asset, one use: never reuse the same image across scenes, and check embedded content — a meeting photo containing the same PPT slide counts as a duplicate.
3. **Never fabricate social proof**: employee/comment cards use real screenshots or verbatim quotes with source named. Re-titling one screenshot as three different evaluations is fabrication, even if the words are real. If real screenshots do not exist, say so and design around it.
4. **Choose narrative vs fixed frame by the story**: policy + numbers + emotion stories get multi-act progression (hook -> policy -> the math -> real voices -> question); the fixed-frame FACT layout is for pure fast facts. Do not default to the fixed frame because it is easier. When the story has a calculable angle (headcount x raise vs revenue), compute it from verified figures and show the math; never copy a competitor's unverified number.
5. **Present assets whole**: screenshots, bottles and posts that carry readable content are contain-fitted (blurred backdrop + full original), never cover-cropped into truncation.
6. **Animation is eased, frame-rendered**: text and cards fade in with a slight rise and easing; data bars grow smoothly. Hard-cut appearance reads as broken.
7. **Safe zone checked per scene**: every scene's lowest key text ends above 85% height and left of x=880, including closing questions and bottom lines, verified on rendered frames, not assumed from the template.
8. **Cover is its own skill, latest version**: covers come from `video-cover-kit` SOP, never a cropped video frame. Before making covers, check SONG's Drive skill folder for a newer cover-kit zip than the installed one and merge it three-way (preserve local-only rules and fixes) before rendering.
9. **Delivery folder holds only the live version**: superseded videos/covers/copy move to an archive outside the delivery folder the moment a new version ships; the copy file header names the current film and cover set. A folder with v1-v10 invites posting the wrong file.

### Step 4: Render & Inspect

1. Prepare a V2 JSON config (see `references/config_v2_template.json`) and run:
   `python3 scripts/render_news_v2.py --config <config.json>` (or custom Pillow/FFmpeg render when using 3:4 or full-screen dynamic paging layouts).
   - **Engine boundary (verified 2026-12-14)**: `render_news_v2.py` is fixed at `1080x1920`; the 3:4, full-screen paging, FACT CHECKED, and comment-twist layouts are style references, not config switches in this script. Build those with a custom Pillow/FFmpeg render and inspect them at the actual output size; do not claim the V2 config supports them until the script is extended and tested.
2. Verify via `ffprobe` (`1080x1920` or `1080x1440`, `30/1 fps`, `h264 yuv420p`, `aac 48kHz stereo`) and `volumedetect` (`mean_volume` `-15` to `-19 dB`, `max_volume <= -1.0 dB`).
3. Visually inspect every scene frame (`scene_01.png` .. `scene_0N.png`) to confirm zero clipping, crisp framing, and clean bottom/right safe zone before delivering.

- **视觉关键帧与云盘样片索引**：内置 4 套核心风格 3 段关键帧拼图位于 `references/style-keyframes/B1..B4*.jpg`，精选 8 条云盘样片直链与看点索引见 `references/reference-benchmarks.md`（出片前必看对应 B* 关键帧并按其版式做，交付前逐项对照，见上方 Benchmark Execution Rules 第 1 条；云盘样片索引用于校准版式质感与节奏）。

- **动工前找角度与 5 维自评门禁**：收到选题/新闻后，先按 `references/reference-benchmarks.md` 的 4 招找角度法切出 2–3 个候选角度，按「反差/突发情绪张力、具象结果、微信群转发欲、破圈锚点、画面实证硬度」（各 20 分，满分 100）自评打分；85+ 主推，<70 标红换角或劝退，给出最高分角度与开场钩子后再进入渲染。
