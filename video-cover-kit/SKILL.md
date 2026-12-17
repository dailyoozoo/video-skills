---
name: video-cover-kit
description: 视频封面与标题简介制作技能。This skill should be used when the user asks to 制作/生成/改版 视频封面（四比例 3:4、4:3、16:9、9:16）、生成各平台标题与简介文案（B站/抖音/小红书/视频号/YouTube，含第一条置顶评论引导）、对已有封面做质检校版（缩略图可读性、字压人、字号溢出）、或把 AI 生图/正片关键帧处理成封面衬底（洗角标、裁比例、压暗托字）。触发词：封面、标题简介、文案、缩略图、cover、thumbnail。
---
# Video Cover Kit · 视频封面 + 标题简介

## Overview

为视频（评测/新闻解读/古诗/唯美等）产出可直接发布的封面与文案：

- **封面**：四比例（3:4 / 4:3 / 16:9 / 9:16）一次出齐 + 180px 质检缩略图，两条成熟版式（极简两行 / 新闻四层）
- **文案**：一篇 `文案_<片名>_<版本>.md`（分平台标题表 + 各平台简介 + 第一条置顶评论（极简互动型）+ 发布检查提醒）
- 全链路纯 Python/Pillow，本机零积分可完成（AI 生图衬底为可选项）

流程总览：**定母题 → 备衬底 → 渲染四比例 → 质检校版 → 写文案 MD → 交付**。
详细规则与历史踩坑见 `references/SOP.md`，先读它再动手。
高点击率 AI/科技短视频标杆视觉库（6 张参考图 + 3 大爆款视觉体系：斜切霓虹刷痕 / 波普撕纸网点 / 赛博毛玻璃三连卡与破框构图）见 `references/style-benchmarks/BENCHMARKS.md`，定母题与选版式前必参考。

## 工作流

### 第 1 步：定母题（必写进方案）

- 母题必须与内容绑定（脚本/正片里明确的具体物件、场景），禁止凭「AI/科技片」默认联想冷蓝晶体+晶格+光纤。
- 有正片时衬底与正片同源：抽 3–4 张关键帧确认画风，优先级 图生图重绘 > 关键帧封面化重构 > 文生图复刻。
- 与最近 3 支片至少在「主体类型/色温/构图机位/光质/质感」拉开两项，禁止复用同一张衬底。

### 第 2 步：备衬底与人物素材（按优先级）

- **人物照片优先级**：① **优先从用户云盘人物素材库取材**（按中/英文人名检索）或直接取当前正片高清人物帧；② **同人物不同期视频必须轮换不同照片**，禁止反复复用同一张肖像，并按主题情绪选贴合神态；③ **优先正面高清照**（避免纯侧面头像，禁止 AI 生成名人肖像）；④ **仅当素材库与正片均无合适高清正面照时，再从公开新闻源/网络下载**。

| 场景 | 做法 |
|---|---|
| 人物/新闻片 | 云盘素材库 / 正片高清人物帧优先（同人物轮换、正面照优先）→ 缺失再联网下载高清原图抠图 |
| 有正片衬底 | `ffmpeg -ss <t> -i <video> -frames:v 1 -q:v 2` 截关键帧，裁比例/抹字幕/压暗（详见 SOP） |
| AI 生图 | 1024×1536 生图 → `scripts/strip_badge.py` 洗右下角标并裁 3:4 → 1200×1600 |
| 零积分 | 任何深色材质图（有主体/多层细节），禁止纯渐变氛围底 |

### 第 3 步：渲染（选版式）

**极简两行**（唯美/古诗/评测片）——`scripts/render_cover_pillow.py`：

```bash
python scripts/render_cover_pillow.py --backdrop <衬底图> --config <json> --outdir <目录>
```

配置 JSON 字段与示例见 `references/renderer-config.md`（最小示例：`references/assets-sample/config_minimal_two_line.json`）。画面只留左下两行大字（第一行白片名、第二行荧光绿），角标/日期/来源留空即不绘。

**新闻四层**（新闻解读片）——`scripts/render_news_cover.py`，层级：极简红 kicker → 超大钩子两行 → 可选单行短副标 + 真实高清人物贴底 + 零模糊背景（不放左下印章块/条款块/多栏数据卡；优先真实官方原图而非 AI 生成名人，详见 `references/SOP.md` 第 7 节）。用法与四比例校版约束见 `references/renderer-config.md`。

### 第 4 步：校版 + 质检（硬约束）

1. **每个比例单独一份配置、单独校版，禁止等比缩放**。
2. 字号受宽度约束：单行像素宽 ≈ 字数×字号+pad ≤ 画布宽×0.94。
3. 卡片内混合中英文文字必须 `fit_font` 量 `textlength` 自适应，禁止按字数估宽。
4. 小字禁止压人物浅色头发/白衬衫；描边字实际高度 = 字号 + 2×描边宽，纵向间距链按此预留。
5. **质检必须落真实信息流尺寸**：270×480（竖）/ 480×270（横）/ 180×240。原图看不出的问题在这个尺度一眼就露。
6. 亮调正片禁止惯性压暗，可读性靠白字+深色描边；上下双带拼接亮度用实测均值闭环校准，不手调系数。

### 第 5 步：文案 MD

按 `references/copywriting.md` 的口径与模板，产出 `文案_<片名>_<版本>.md` 放进封面同目录：分平台标题表（含字数核验）→ 各平台简介（裸 ``` 代码块，**不带语言后缀**）→ **第一条置顶评论（极简互动型，1 条即可，用 `>` 引用块排在 4 个简介代码块之后，兼容下游解析器）** → 发布检查提醒。成品范例：`references/example-copywriting-gpt62.md`。

### 第 6 步：交付

- 定稿目录按片建 `covers_<片名>/finalN/`；每比例一张成品 + `thumb_180.jpg` 质检图
- 命名 `片名_版本_比例_宽x高.jpg`（如 `片名_v01_9-16_1080x1920.jpg`，下载后一眼识别尺寸）；四比例总览 `preview_sheet.jpg`（各格等比缩放，禁止强拉）
- `present_files` 呈现全部成品；质检结论如实写明残留问题

## 资源清单

| 路径 | 用途 |
|---|---|
| `scripts/render_cover_pillow.py` | 极简两行渲染器（四比例一次出齐 + preview_all） |
| `scripts/render_benchmark_pop_comic.py` | 波普撕纸网点渲染器（体系B，2026-12-17 新增）：四行倾斜刷痕标题 + 发光倾斜主视觉卡 + 指标条，四比例一次出齐 + 180px 缩略图 + preview_sheet |
| `scripts/render_benchmark_slash_neon.py` | 高点击斜切霓虹刷痕 + 3D 透视对比卡片渲染器（默认无通用角标，支持可选 `--channel-name`） |
| `scripts/render_news_cover.py` | 新闻四层渲染器（route_a~d，依赖 numpy） |
| `scripts/strip_badge.py` | AI 生图洗角标 + 裁比例（支持 --extend-bottom/--crop-top/--lift） |
| `references/style-benchmarks/BENCHMARKS.md` | 6 张高点击率 AI/科技短视频封面参考图库与 3 大爆款视觉体系拆解（斜切霓虹/波普网点/毛玻璃卡片与破框） |
| `references/SOP.md` | 完整流程、硬约束、历史否决案与踩坑（动手前必读） |
| `references/renderer-config.md` | 两个渲染器的配置字段、CLI 用法、字体说明 |
| `references/copywriting.md` | 文案口径通则 + 平台字数上限 + 文案 MD 模板（含第一条置顶评论） |
| `references/example-copywriting-gpt62.md` | 文案 MD 成品范例 |
| `references/assets-sample/config_minimal_two_line.json` | 极简渲染器最小配置示例 |

## 注意

- `render_news_cover.py` 字体路径写死 Windows（`C:/Windows/Fonts/...`）且证据卡文案写死 BIS 示例，Linux 上直接跑会报错/出错误文案。跑前在本地副本把字体换成 NotoSansCJK-Bold.ttc（index=2）并把证据卡文案改成本片内容，不要改 skill 原文件冒充上游修复（2026-12-17 劲牌封面实测）。
- 做封面前先查 SONG 的 Drive skill 文件夹有没有比本地更新的 video-cover-kit zip，有则三方合并（保留本地独有规则与字体修复）再渲染（2026-12-17 本地漏装波普渲染器教训）。

- 依赖：Python 3 + Pillow（`render_news_cover.py` 另需 numpy）；中文字体用系统字体（Windows 微软雅黑/Noto Sans SC，脚本内置候选链，跨平台说明见 `references/renderer-config.md`）。
- 本包不含发布上传链路；封面与文案交付后由发布工具（如 autopub）另行消费，文案 MD 中的代码块格式已与其解析器兼容。
