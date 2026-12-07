---
name: explainer-video-pipeline
description: 制作、续跑或修改有来源的科普、科技新闻和商业讲解视频，包括事实核查、脚本、整篇配音、词级字幕对齐、真实素材、图表、渲染、质检和云盘归档。
metadata:
  upstream: https://github.com/pinosong/explainer-video-pipeline-skill
  category: Create
---

# 科普与科技新闻视频制作（Explainer Video Pipeline）

交付事实可追溯、信息清楚、音画同步、能够持续修改的竖屏讲解成片（默认 `1080×1920` · `30fps` · `-14.4 LUFS` · `TP <= -0.9 dBTP` · 全项 `PASS`）。

## Step 0 · 启动必读

动工前先核对并读取本包内实际存在的权威文档：
1. **`VIDEO_PRODUCTION_MEMORY.md`**（或根目录 `AI_SHORT_VIDEO_SOP_MANUAL.md`）：全局 12 条固定规则（含素材缺失必选门禁、极客暗黑聚焦、网页全宽无盲框、4.8–5.0 字/秒舒适语速、口播纯器乐 BGM 铁律、可变字体与零豆腐块）与交付前双重硬验收清单。
2. **`references/agent-handoff.md`**：时间轴 JSON 契约（`timeline.json`）及本包自带 3 个核心 Python 工具（`build_subtitles.py`、`render_video.py`、`inspect_video.py`）的调用规范。

按需参考：
- `references/production-lessons.md`：历史实战案例档案、2026-12 六大高发踩坑速查与 12 项交付自检清单。
- `references/news-style.md` / `references/research-and-assets.md` / `references/audio-and-alignment.md` / `references/quality-and-revisions.md`。

## 实战红线（每次动工前必须守住）

- **素材缺失必选门禁**：遇到 403/反爬/缺图时，先全网寻找更一手替代（官网公告、GitHub 原仓、人物/硬件实拍）；若仍找不到，**必须暂停并列出清单请用户截屏补齐后再渲染**，绝不用占位假卡蒙混。支持主动增补高价值实证素材。
- **网页 100% 全宽 & 零盲贴/滚动黄框**：所有网页截图保留完整水平宽度（`0..iw`）并从顶部 `y=0` 完整起裁；**严禁硬编码估算坐标贴黄色高亮框**，**严禁在滚动画面叠静止高亮框**，不画假滚动条。行情涨跌一律用 2x 抗锯齿动态 K 线/分时折线图。
- **Whisper 质检 & 4.8–5.0 字/秒舒适语速**：单次合成 `Charon` 原音后必跑 `faster-whisper`，零额度裁掉开头可能误读的风格提示词，语速稳在 **4.8–5.0 字/秒**（绝不赶成 5.6+ 字/秒），分镜切点严格对齐词级时间戳。
- **口播 100% 纯器乐 BGM & `TP=-1.5`**：口播严禁使用带人声/哼唱轨道（封禁 `V-06`/`V-08`），全段选用纯器乐（`H-03`/`V-05`/`V-02`/`V-01`/`H-02`/`N-02`/`O-01`）+ 160ms 侧链闪避 + `loudnorm=I=-14.4:TP=-1.5:LRA=7`。
- **渲染细节**：极客暗黑聚焦风格优先采用章节常驻双引号主标题 + 视觉减法；`NotoSansSC.ttf` 显式设字重 `set_variation_by_axes([760])`；矢量绘制箭头/蓝标杜绝 Unicode 豆腐块；沙箱无头 Chromium 抓图加 `--ignore-certificate-errors` 并用持久 CDP（不用易卡死的 `--virtual-time-budget`）。

## 端到端标准生产路径（对齐本包实际可执行脚本）

> 说明：检索取材、TTS 配音、Whisper 对齐、前景画板（plates）绘制与混音母带由 Agent 按规范执行；字幕压制、最终视频合成与 16/16 技术质检由本包 `scripts/` 中经过实测验证的 3 个 Python 工具完成。

1. **研究、脚本与素材门禁**：
   - 核实一手信源并产出隔离的朗读稿（`say`）与显示字幕稿（`sub`），禁用“今天/昨天/昨晚”等相对时间词。
   - 若用户发来被平台拦截的分享链接（如 `share.gemini.google/*`），直接请用户粘贴正文。
   - 并发采集全部一手网页/PDF/人物/行情素材；若遇缺失严格执行“先全网寻替代 → 找不到暂停请用户补齐”门禁。
2. **单次整篇配音、Whisper 质检与纯器乐混音**：
   - 单次合成整篇 `Charon` 原音，立刻跑 `faster-whisper` 查并裁掉误读的开头提示词，调速至 **4.8–5.0 字/秒** 并导出词级时间戳。
   - 选用纯器乐 BGM 分段配乐（禁用 `V-06`/`V-08`）+ 160ms 侧链闪避 + `loudnorm=I=-14.4:TP=-1.5:LRA=7`，产出覆盖完整片尾的 48kHz 归一母带 `master-v01.wav`。
3. **绘制画板（Plates）与编写时间轴（`timeline-v01.json`）**：
   - 按 Whisper 时间戳编写 `timeline-v01.json`（格式见 `examples/news-job/timeline.json` 与 `references/agent-handoff.md`），预制全部 `1080×1920` 全幅静帧或带透明窗口的前景 `plates/`（网页 100% 全宽、零盲框、2x 抗锯齿 K 线）。
4. **调用本包核心脚本生成字幕、渲染成片与技术质检**：
   ```bash
   # 1) 按真实字体测宽生成无黑底平衡字幕（ASS/SRT）
   python3 scripts/build_subtitles.py video_jobs/<slug>/build/timeline-v01.json \
     --font assets/fonts/NotoSansSC.ttf \
     --font-name "Noto Sans SC" \
     --out video_jobs/<slug>/output/subtitles/v01

   # 2) 合成 1080x1920 30fps 成片（强制校验音频时长与字体目录）
   python3 scripts/render_video.py \
     --job video_jobs/<slug> \
     --timeline video_jobs/<slug>/build/timeline-v01.json \
     --subtitles video_jobs/<slug>/output/subtitles/v01/captions.ass \
     --master video_jobs/<slug>/assets/audio/master-v01.wav \
     --font-dir assets/fonts \
     --output video_jobs/<slug>/output/<slug>-v01.mp4

   # 3) 完整解码、响度与逐镜中点抽帧质检
   python3 scripts/inspect_video.py video_jobs/<slug>/output/<slug>-v01.mp4 \
     --timeline video_jobs/<slug>/build/timeline-v01.json \
     --out video_jobs/<slug>/review/v01
   ```
5. **双重硬验收与交付**：
   - 确认 `inspect_video.py` 全项 `PASS`，并从最终编码的 `.mp4` 抽取 12 帧接触表逐帧肉眼目检（确认无切字、无歪框/悬空框、无豆腐块、无越界字幕、音画帧级对齐、纯器乐无人声干扰）后再交付。
