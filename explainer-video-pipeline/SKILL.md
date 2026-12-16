---
name: explainer-video-pipeline
description: 制作、续跑或修改有来源的科普、科技新闻和商业讲解视频，包括事实核查、脚本、整篇配音、词级字幕对齐、真实素材、图表、渲染、质检和云盘归档。
metadata:
  category: Create
  upstream: https://github.com/pinosong/explainer-video-pipeline-skill
---
# 科普与科技新闻视频制作（Explainer Video Pipeline）

交付事实可追溯、信息清楚、音画同步、视觉风格灵活多变且能够持续修改的讲解成片（支持 `1080×1920` 9:16、`1080×1440` 3:4 视频号防遮挡画幅及 `1920×1080` 16:9 横屏科普 · `30fps` · `-14.4 LUFS` · `TP <= -0.9 dBTP` · 全项 `PASS`）。

## Step 0 · 启动必读与云端公共资产库

动工前先核对并读取本包内实际存在的权威文档与云端资产索引：
1. **云端公共资产库（优先调用，详见 `references/research-and-assets.md` 与 `references/audio-and-alignment.md`）**：
   - **人物与实拍素材库 (`people/`)**：[Google Drive `people/` 目录](https://drive.google.com/drive/folders/1S3U2YOmDXOaFvkChbH7IgBqLAmxVvpAd)（位于[共享根目录](https://drive.google.com/drive/folders/1nQgsXjZQ-aXmOSSIB4C8dv0im34Iu5N6)下）及 [people_素材场景标注索引表](https://docs.google.com/spreadsheets/d/1yz6Q7y_nUAXn4OYzKjf5JxvmhoDA7ENJKmXz-M9cqfI/edit)（60 项已标注：31 可直接用 / 7 需裁切 / 11 玩梗点缀可用）。**封面与人物 B-roll 优先查表选用，库里没有再上网搜**；`>10 MB` 片段用 `https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t` 直链下载。
   - **扩充云端 BGM 曲库**：[Google Drive BGM 根目录](https://drive.google.com/drive/folders/1yiT8Q3nVfj9nBoCTZoMYczSJ2D7QS-OD) 及 [BGM 精细化曲库标注与选曲指南](https://docs.google.com/document/d/1CPuTi4leOoQX1ji5kSK_m2IZBzJfg4RmnDZaGBAdpRs/edit)，覆盖 `N/D/H/E/O/V-01..V-19/C` 与 4 大长曲目录（24 首纯器乐：`01_科技电子_T系列` 含新增 58.1s `T-06` / `02_人物传记与商业_B系列` / `03_史诗高潮_S系列` / `04_悬疑暗战_M系列`）。
2. **`VIDEO_PRODUCTION_MEMORY.md`**（本包保留；或云盘 `AI口播短视频制作实战经验与避坑SOP（Agent通用参考手册）` `1bUC_ixnyKfIsMsJ8W9IfaGJ0zv-BM8JpGMWjmNjP-ic`）：全局固定规则、风格模板库与交付前双重硬验收清单。
3. **`references/agent-handoff.md`**：时间轴 JSON 契约（`timeline.json`）及本包自带 3 个核心 Python 工具（`build_subtitles.py`、`render_video.py`、`inspect_video.py`）的调用规范。

按需参考：
- `references/news-style.md`：多风格视觉参考库（含 2026-12-14 竞品标杆技法：3:4 防遮挡、22–31s 极速干货冲刺、画面内静态重点标注，以及亮调/国风/等轴测/周报串烧等非暗黑风格的灵活适配与近 3 期防同质化原则）。
- `references/production-lessons.md`：历史实战案例档案、2026-12 六大高发踩坑速查与 12 项交付自检清单。
- `references/research-and-assets.md` / `references/audio-and-alignment.md` / `references/quality-and-revisions.md`。

## 实战红线（每次动工前必须守住）

- **锁死质量红线、松绑表现风格**：严格守住一手信源、零遮挡、舒适语速、纯器乐混音与双重验收底线；但**严禁把每期视频都做成千篇一律的暗黑极客模板**——按选题气质在 `references/news-style.md` 提供的多风格积木（3:4 防遮挡 / 22–31s 极速冲刺 / 极客暗黑深度 / 亮调杂志 / 国风唯美 / 等轴测原理拆解 / 60–120s 周报串烧）中自由组合，并尽量与近 3 期拉开视觉色温与 BGM。
- **素材优先调用与缺失门禁**：人物与 B-roll 先查 `people_素材场景标注索引表`，缺料再全网寻找一手替代（官网公告、GitHub 原仓、硬件实拍）；若仍找不到，**必须暂停并列出清单请用户截屏补齐后再渲染**，绝不用占位假卡蒙混。严肃新闻的轻松/反转节点可择优插入 2–4 秒 `玩梗/点缀可用` AI 恶搞短片提升传播度，并用口播/字幕明确语境。
- **网页 100% 全宽 & 零盲贴/滚动黄框**：所有网页截图保留完整水平宽度（`0..iw`）并从顶部 `y=0` 完整起裁；**严禁硬编码估算坐标贴黄色高亮框**，**严禁在滚动画面叠静止高亮框**，不画假滚动条（静态完整居中特写可配精准数据徽章/红框标注）。行情涨跌一律用 2x 抗锯齿动态 K 线/分时折线图。
- **配音音色与情绪（2026-12-16 定版，细则见 `references/audio-and-alignment.md`）**：默认 Gemini 3.8 Flash TTS 内置男声 `Charon`（key 读本目录 `.env`，永不入库），像专业科技/财经博主平实聊干货，沉稳利落、重音分明，禁播音腔/喊麦/油腻煽情；语气强度靠短句、感叹、反问与共鸣落点改稿带出，不靠风格指令（正文只传纯朗读文本，指令会被读出来）。单次合成后必跑 `faster-whisper` 核首尾与词级时间戳，句间停顿压至 260ms 内，语速 **4.8–5.0 字/秒**，查末尾 0.2 秒尾噪并在静默谷底裁切加 30ms 淡出；BGM 要有存在感，揭晓与结尾处推高。
- **口播 100% 纯器乐 BGM & 全池轮换 & `TP=-1.5`**：口播严禁使用带人声/哼唱轨道（封禁 `V-06`/`V-08`），全段在扩展白名单（`N/D/H/E/O/C` + 纯器乐 `V-01/V-02/V-04/V-05/V-09` + 2026-12-14 新增 `V-11..V-19` & `T-06` + `T/B/S/M` 23 首纯器乐，如 58.1s 律动铺底 `T-06`、平缓铺底 `T-04`/`B-02`、宏观纪录片 `S-05`/`S-06`/`S-07`、商战反转 `M-01`–`M-07`）中按情绪轮换选曲 + 160ms 侧链闪避 + `loudnorm=I=-14.4:TP=-1.5:LRA=7`（注意 `B-04`/`S-01`/`S-05`/`M-01` 原曲仅 `-21` 至 `-29 dB`，混音前须先各自响度归一）。
- **渲染细节**：极客暗黑深度风格可采用章节常驻双引号主标题 + 视觉减法（可选积木，非每期必套）；`NotoSansSC.ttf` 显式设字重 `set_variation_by_axes([760])`；矢量绘制箭头/蓝标杜绝 Unicode 豆腐块；沙箱无头 Chromium 抓图加 `--ignore-certificate-errors` 并用持久 CDP（不用易卡死的 `--virtual-time-budget`）。

## 端到端标准生产路径（对齐本包实际可执行脚本）

> 说明：检索取材、TTS 配音、Whisper 对齐、前景画板（plates）绘制与混音母带由 Agent 按规范执行；字幕压制、最终视频合成与 16/16 技术质检由本包 `scripts/` 中经过实测验证的 3 个 Python 工具完成。

1. **研究、脚本与素材门禁**：
   - 核实一手信源并产出隔离的朗读稿（`say`）与显示字幕稿（`sub`），禁用“今天/昨天/昨晚”等相对时间词。
   - 若用户发来被平台拦截的分享链接（如 `share.gemini.google/*`），直接请用户粘贴正文。
   - 优先检索 `people_素材场景标注索引表` 复用已标注人物图/B-roll，再并发采集其余一手网页/PDF/行情素材；若遇缺失严格执行“先全网寻替代 → 找不到暂停请用户补齐”门禁。
2. **单次整篇配音、Whisper 质检与纯器乐混音**：
   - 单次合成整篇 `Charon` 原音，立刻跑 `faster-whisper` 查并裁掉误读的开头提示词，调速至 **4.8–5.0 字/秒** 并导出词级时间戳。
   - 选用纯器乐 BGM 分段配乐（禁用 `V-06`/`V-08`，积极轮换 `T/B/S/M`、`V-11..V-19` 与 `N/D/H/E/O/V/C`）+ 160ms 侧链闪避 + `loudnorm=I=-14.4:TP=-1.5:LRA=7`，产出覆盖完整片尾的 48kHz 归一母带 `master-v01.wav`。
3. **绘制画板（Plates）与编写时间轴（`timeline-v01.json`）**：
   - 按 Whisper 时间戳编写 `timeline-v01.json`（格式见 `examples/news-job/timeline.json` 与 `references/agent-handoff.md`），预制全部全幅静帧或带透明窗口的前景 `plates/`（网页 100% 全宽、零盲框、2x 抗锯齿 K 线）。
4. **调用本包核心脚本生成字幕、渲染成片与技术质检**：
   ```bash
   # 1) 按真实字体测宽生成无黑底平衡字幕（ASS/SRT）
   python3 scripts/build_subtitles.py video_jobs/<slug>/build/timeline-v01.json \
     --font assets/fonts/NotoSansSC.ttf \
     --font-name "Noto Sans SC" \
     --out video_jobs/<slug>/output/subtitles/v01

   # 2) 合成成片（1080x1920 或 1080x1440 等，强制校验音频时长与字体目录）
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

- **视觉关键帧与云盘样片索引**：内置 2 套口播标杆 3 段关键帧拼图位于 `references/style-keyframes/A1..A2*.jpg`，精选 4 条云盘样片直链与看点索引见 `references/news-style.md`（平时按文字规则快速出片，需校准 3:4 留白或快冲标注质感时按需查看）。

- **脚本前找角度与 5 维自评门禁**：写口播脚本前，先按 `references/news-style.md` 的 4 招找角度法切出 2–3 个候选角度，按「反差/突发情绪张力、具象结果、微信群转发欲、破圈锚点、画面实证硬度」（各 20 分，满分 100）自评打分；85+ 主推，<70 标红重切角度，确认主推角度与开场钩子后再动笔写完整口播稿。

- **口播稿写作底层方法论**：写稿遵循 `references/news-style.md` 中的五项原则（开场先立张力、术语即译不连堆黑话、用可感知尺度替代抽象形容词、短句呼吸感靠删废话提密度、按题材变化语气），严禁照抄竞品固定口癖或填空句式。
