# 渲染器配置与用法

## 1. render_cover_pillow.py（极简两行）

四比例（3:4 / 4:3 / 16:9 / 9:16）一次出齐，另附 `preview_all.jpg` 总览拼图与 `render_manifest.json`。

```bash
python render_cover_pillow.py --backdrop <衬底图> --config <config.json> --outdir <输出目录>
# 可选 --ratios 3-4,4-3,16-9,9-16（默认全部四个）
```

### 配置 JSON 字段

| 字段 | 默认 | 说明 |
|---|---|---|
| `headline` | 必填 | 两行大字数组，必须是 2 个元素；第一行白、第二行强调色 |
| `accent` | `#B8FF3E` | 第二行/装饰线强调色（荧光绿） |
| `text_primary` | `#F5F8FC` | 第一行文字色 |
| `veil_mode` | `classic` | `classic`：深底版式，下半压到 0.92；`soft`：浅色/唯美版式，下缘最高 0.36 + 左侧 0.16 轻暗晕托字，不盖死画面 |
| `veil_strength` | 1.0 | 暗晕强度倍数 |
| `veil_dark` | `#050912` | 暗晕颜色；唯美片推荐 `#12324C` |
| `text_stroke_ratio` | 0（不描边） | 描边宽 = 画布宽 × 此值；浅底白字推荐 0.0042 |
| `text_stroke_color` | `#0B2133` | 描边颜色，取衬底深色近似值 |
| `landscape_focus` | 0.28 | 横版取景纵向中心（0~1）；竖构图衬底主体在中下部时取 0.38–0.54 |
| `brand` / `date` / `source` | 空（不绘） | 可选角标/来源层；极简模式留空即只剩两行大字 |

最小示例见 `assets-sample/config_minimal_two_line.json`。

### 行为要点

- 四比例各自原生重排（1200×1600 / 1600×1200 / 1920×1080 / 1080×1920），横版按 `landscape_focus` 重新取景，不拉伸。
- 两行大字自动 `fit_font` 适配宽度，但**跨比例最佳效果仍需每个比例单独调配置**（字号起点、描边、暗晕手感不同）。
- 字体候选链：Windows 微软雅黑粗体 → 黑体 → macOS PingFang → Linux DejaVu；找不到会报错，可改脚本顶部 `FONT_CANDIDATES`。

## 2. render_news_cover.py（新闻四层）

四层层级：红 kicker → 超大钩子两行 → 数字/承诺副标题（strip）→ 证据物+真人。冷调新闻纪实配色（深空黑 + 克莱因蓝 + 警示红）。

```bash
python render_news_cover.py --person <抠图人像RGBA> --scene <衬底图> --out <输出目录> \
  [--routes a,b,c,d] [--ratio 3-4] [--darken 0.60]
```

- 同目录存在与 `--out` 同名的 `.json`（如 `--out covers_xxx/v01/3-4` 对应 `3-4.json`）时自动读取，覆盖文案与版式参数。
- **每个比例单独一份 JSON、单独校版，禁止等比缩放**——一条命令出一个尺寸。
- JSON 结构：

```json
{
  "copy": {
    "kicker": "BIS 新规",
    "l1": "云端算力",
    "l2": "也要许可证",
    "strip": "1200万TPP红线 · 90天补办期"
  },
  "hook": { "pad": 0.058, "top": 0.062, "size": 0.113 }
}
```

- `hook.size` 是钩子字号占画布高比例；实测参考：16:9 用 0.113+（横版画布矮要加大），9:16 用 0.096 左右（0.113 会溢出右边缘）。以「单行像素宽 ≤ 画布宽×0.94」为准自行校。
- route_a（主推）：真人右下、公文左下、字左上；人像尺寸/位置参数亦从同名 JSON 读取。route_d：杂志风渐变底 + 巨型字 + 条款块（内含硬编码示例文案位，改文案用 `copy`）。
- 人像需预先抠图（RGBA PNG）；无真人时用证据物卡片（推文卡/价格签/红色条款块）补位，卡内文字必须 `fit_font` 自适应。
- 依赖：Pillow + numpy。

## 3. strip_badge.py（洗角标）

AI 生图右下角常带浅色角标，此脚本自动检测 bbox 并用正上方等高区域羽化覆盖。

```bash
python strip_badge.py <输入图> <输出图> [--ratio 3:4] [--size 1200x1600] \
  [--extend-bottom] [--crop-top N] [--lift N]
```

- `--ratio/--size`：洗完顺带裁成目标比例（AI 生图 1024×1536 → 3:4 → 1200×1600）。
- `--extend-bottom`：镜像延伸地面，用于把主体相对上移、给底部文字腾空间。
- 注意：构图贴底、物件压到最底边时**不要**用裁底再等比还原（会放大画面、切断底部物件），改用局部修补。
