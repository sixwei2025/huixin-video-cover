# Changelog

All notable changes to **汇芯视频封面工坊 (`huixin-video-cover`)** will be documented in this file.

## [3.1.0] - 2026-12-07

### Changed (Major Visual Differentiation Overhaul)
- **彻底废除统一居中模板，重构为 24 套「千面千骨」独立平面设计引擎**：融合 Twitter/X 平面设计师高赞分享（IBM 1969 Paul Rand 瑞士栅格、3:4 上下双联画 Diptych、极简建筑出版海报、涂黑书页）与国际经典流派（包豪斯红黄蓝几何、国际橙粗野主义大字报、酸涩荧光绿 Y2K、满屏克莱因蓝动态叠字、日系竖排宋体杂志、经济学人红顶刊、宣纸真毛笔书法、Blue Note 黑胶封套、实体锯齿门票撕口、牛皮纸绝密档案夹、35mm 电影宽银幕黑边、Risograph 错位套印、多层立体剪纸、极客黑客终端 CLI、彭博深蓝金财经大屏、Apple Bento 5 格魔方、左右闪电斜切对决、iOS 备忘录荧光笔划重点）。
- 每套风格均拥有完全独立的 HTML 构图骨架、5 大差异化字体性格（粗黑 / 宋体 / 毛笔书法 / 等宽代码 / 宽体数字）与 16+ 撞色家族，缩略图一眼立分高下。

## [3.0.0] - 2026-12-07

### Added
- **24 套强可视化短视频封面矩阵（4 大视觉军团 × 6 套）**：基于 Twitter/X 高赞多材质封面系统、国际顶级期刊/纪录片（Nature / The Economist / Bloomberg / Johnny Harris / Vox / Bento）与 GitHub 开源封面渲染范式全新重构。
- **结构化注册表 `references/presets_v3.json`**：内置全部 24 套风格的适配赛道、配色体系、真人头像边界规则与专属电影级 AI 无字底图 Prompt 模板（`--prompt <style> --topic "..."` 一键导出）。
- **全新高速渲染引擎 `scripts/render_cover_v3.py`**：
  - 复用单 Playwright Chromium 浏览器实例，约 9 秒批量产出 24 套 `3:4` (`1080×1440`) + `16:9` 第 `0.01s` 居中安全区首帧 (`1920×1080`，和谐虚化延展零死黑边)。
  - 彻底告别光秃秃裸大字报：支持 `--bg` 融合外部 AI 可视化大片/真实截图，无外部图时自动启用 24 套高精程序化 SVG 视觉底图引擎。
  - 新增 `--batch 6`、`--squad A/B/C/D`、`--track`、`--render-all-24` 与自动拼接 6 宫格 / 24 宫格对比画廊墙。
- **全面开源合规改造**：完成内外分流脱敏（开源包不含任何个人隐私照），补充 MIT `LICENSE`、`README.md` 与品牌视觉头图/架构图。

### Compatibility
- 完整保留 `scripts/render_cover_suite.py`（v2.1 历史预设与 `--package-cover` 模式），所有旧版视频产线脚本零破坏。

## [2.1.0] - 2026-12-01
- 新增 `ui-spotlight-zoom`、`before-after-split`、`biography-archive` 三套场景预设（共 15 套）。

## [2.0.0] - 2026-11-16
- 升级 3:4 独立封面与 16:9 第 0.01s 首帧双画幅同步渲染，引入水彩 AI 封面封装流程。
