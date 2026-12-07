# video-skills

三个视频制作技能（Agent Skills），每个文件夹是一个独立技能，含 `SKILL.md`、参考文档与脚本：

| 文件夹 | 用途 |
|---|---|
| `video-cover-kit/` | 视频封面与标题简介：四比例封面（3:4 / 4:3 / 16:9 / 9:16）+ 质检缩略图 + 分平台文案 MD |
| `explainer-video-pipeline/` | 口播科普 / 科技新闻讲解视频：事实核查、整篇配音、词级字幕对齐、渲染与质检 |
| `news-flash-card-video/` | 无口播快讯视频：9:16 竖屏静音快讯（7–22 秒），V2 Aurora 三轨引擎 + V1 网格卡 |

## 关于封面标杆图（.jpg.b64）

`video-cover-kit/references/style-benchmarks/` 里的 6 张标杆图以 Base64 文本形式存放（文件名后缀 `.jpg.b64`），内容与原图逐字节一致。克隆后运行一次即可还原：

```bash
python3 video-cover-kit/references/style-benchmarks/restore_images.py
```

## 出处

- `explainer-video-pipeline` 源自上游项目（见其 `SKILL.md` 中的 upstream 标注），保留原署名。
- 其余技能为收集整理的本地技能包，此仓库仅作公开发布与备份。
