# 视觉坐标、配色体系与 12 套内置声明式模板速查表

> 画幅固定 `1080×1920`、`30fps`；所有规则定义以 `/VIDEO_PRODUCTION_MEMORY.md` 为准。

---

## 一、双构图模式坐标标准

| 区域 | Mode A（数据/政策/评测海报镜） | Mode B（人物/重大事件/终局金句镜） |
|---|---|---|
| 背景底图 | 全屏稳态晴空实景（`brightness 0.90`，禁用 `zoompan`） | 同左，人物/现场高清大图作为绝对主角 |
| 顶部报头 `.masthead` | `top: 56px; left: 44px; width: 992px`（Kicker + 单行 `fitHeadline()` 主标题） | `top: 46px` 仅 Kicker 与标签（开场主标下移至 `top: 690px`） |
| 中央内容区 | `top: 215px; left: 44px; width: 992px; height: 1100px`（底边 `y = 1315px`） | 开场卡 `top: 690px`；倒数第二镜暖金金句 `top: 205px; height: 1110px` |
| 呼吸带 & 字幕区 | 留白 `>= 137px`；`108px` 单行无黑底字幕 `MarginV=360`（`y = 1452..1560px`） | 同左，绝不重叠 |
| 全局进度条 | FFmpeg 终混原生绘制（底边 `8px`，`#38BDF8@0.96`） | 同左 |

---

## 二、高定商业主题色盘（`theme` 字段）

- `royal`（默认）：皇家深蓝 `#0F172A -> #1E3A8A` + 电光蓝 `#2563EB`（架构/国际博弈/科技发布）
- `emerald`：华尔街金融翡翠绿 `#064E3B -> #059669`（财报增长/降本红利/绿电标准）
- `gold`：深蓝暗金 `#0F172A -> #92400E` + 琥珀金 `#D97706`（核心规则/历史意义/终局总结）
- `crimson`：**严格仅限 `crimson_alert` 模板**（`#7F1D1D -> #DC2626`，专用于 `1.0s` Beat-Drop 后的负面暴击/危机否决）

---

## 三、12 套内置声明式模板（`storyboard.json` -> `template`）

| 模板名 | 模式 | 适用场景 | 核心 `props` 字段 |
|---|---|---|---|
| `hero_fullbleed` | Mode B | 开场大合影/人物特写/突发事件 | `heroImage`, `photoCaption`, `badges[]`, `subtitle`, `stats[{value,label}]` |
| `photo_compare` | Mode A | 实拍照片 + 双栏选址/策略对比 | `image`, `imageCaption`, `columns[{label,title,desc,highlight}]`, `verdict` |
| `big_stat` | Mode A | 巨幕数字滚动 + 水平进度条展开 | `heroLabel`, `heroValue`, `heroNumeric`, `heroPrefix`, `heroSuffix`, `bars[{label,valueText,pct,color}]`, `verdict` |
| `crimson_alert` | Mode A | **Beat-Drop 后警示红危机/否决镜** | `cardTitle`, `alertLead`, `items[{badge,title,desc}]`, `verdict` |
| `list_cards` | Mode A | 2–4 条编号要点/通道/红利拆解 | `cardTitle`, `lead`, `items[{badge,title,metric,desc}]`, `verdict` |
| `screenshot_evidence` | Mode A | 官方网页/报告实拍截图 + 要点高亮 | `image`, `imageHeight`, `objectFit`, `bullets[]`, `verdict` |
| `rename_diff` | Mode A | 旧名称/旧规则删除线 ➔ 新规则高亮 | `oldLabel`, `oldText`, `oldBadge`, `newLabel`, `newText`, `newBadge`, `image`, `verdict` |
| `matrix_grid` | Mode A | 1+3 机制矩阵 / 2×2 四宫格拆解 | `lead`, `columns`, `cells[{badge,metric,title,desc,highlight}]`, `verdict` |
| `vs_duel` | Mode A | 皇家深蓝 vs 金融翡翠绿正面 PK | `left{tag,title,metric,points[]}`, `right{tag,title,metric,points[]}`, `verdict` |
| `timeline_relay` | Mode A | 2–3 阶段交棒/演进路线图 | `steps[{year,sub,title,desc}]`, `verdict` |
| `warm_gold_finale` | Mode B | **倒数第二镜正中暖金金句总结** | `eyebrow`, `quoteHtml`, `tags[]` |
| `custom_html` | 逃生舱 | 特殊交互图表 / 30fps 视频嵌入 | `stageHtml`, `scriptBody`（可配合 `fullMotion: true`） |
| `creator_outro` | 零拷贝 | **末句“关注我”自动切入原版关注页** | `isOutro: true`, `outroStartFrame: 20` |

> **极简角标原则**：所有模板的顶部 `tag` 与卡片头 `cardBadge` 均支持留空自动隐藏；除非携带关键业务锚点（金额/比例/日期），否则不填装饰词，**严禁**填写 `实录回放`、`实拍滑屏`、`真机实录`、`BEAT-DROP` 等制作过程词。
