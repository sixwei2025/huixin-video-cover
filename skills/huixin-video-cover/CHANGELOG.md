# 更新记录

## v5.0.0 · 2026-12-07

- **全面接入 Google Flow (`gflow-cli`) 生图引擎（`scripts/gflow_bridge.py`）**：
  - 原生支持 `nano2`（Nano Banana 2.1，默认）、`nano-pro`（Nano Banana Pro）与 `nano2-lite`（全部消耗 **0 Veo 积分**，走每日图片配额）。
  - **双模式并存**：`--mode hybrid`（默认：gflow 画定制 3:4 无字底图/手绘小人/电影分镜/实景摄影 + 本地精准叠加中文大字，100% 零崩字）与 `--mode direct`（Nano Banana Pro 一步原生直出电影级图文融合海报 + 自动 16:9 居中首帧裁切与选图画廊）。
  - 支持 `--ref` 参考图（`i2i` 真实光影人物融图，彻底消灭假贴纸抠图感）、`--character @Name` 锁定角色、`--count 1~4` 批量抽卡、`--upscale 2k` 免费高清放大及 `--print-prompt` 预览。
  - 开源友好优雅降级：未安装或未登录 `gflow-cli` 时自动导出定制 Prompt 并回退本地离线渲染。
- **统一收口引擎（`scripts/render_cover_v5.py` & `scripts/render_cover.py`）与两套全新院线风格**：
  - 正式启用内置 `MaShanZheng-Regular.ttf` 马善政毛笔书法体，新增 **`cinema-calligraphy`（院线电影书法海报 + 朱砂红印章）** 与 **`cinema-triptych`（院线三联画幅海报，自动生成 3 张互补电影分镜剧照）**，形成「8 套抖音/院线主力引擎 + 6 套 v4.0 平面设计 = 14 套全场景矩阵」。
  - **零 Playwright 强制依赖双后端**：有 Playwright 时优先走 Playwright，未安装 Playwright 时自动切本机系统 Chrome Headless 零依赖后端，同样执行浏览器真实 DOM 文字边界安全区实测，补齐此前 v4.1 缺失的 `quality-report.json`、`index.html` 画廊与 `contact-sheet.jpg`。
- **真跑实测与全套自动化测试**：新增 `scripts/test_cover_v5.py`，实测验证无 Playwright 与有 Playwright 双环境 100% 通过；真跑 6 套 Nano Banana 2.1 / Pro 实测样张刷新 `assets/showcase/gflow-v5-showcase.jpg`、`hero-banner.jpg` 与 `pipeline-architecture.jpg`。

## v4.1.0 · 2026-12-07

- **新增抖音原生爆款封面引擎（`scripts/render_cover_douyin.py`）**：基于抖音「AI教程 / 科技科普」高赞实拍样本提炼 6 套零网页卡片味风格（`white-cartoon` 白底双层字+手绘小人、`cinema-sticker` 电影写实大片+亮黄4字贴纸、`editorial-portrait` 完整工作室实景人物摄影+无框大字、`cinema-3d` 暗黑3D大片+白金巨字、`neon-dark` 纯黑荧光黄绿巨字、`soft-gradient` 清新蓝紫柔渐变粗黑红字）。
- **新增 AI 原画黄金 Prompt 配方库（`references/douyin-prompts-v4.1.md`）**：固化 60% 顶部留白手绘小人、电影级无字写实大片、自然光影实景人物摄影三套 Prompt 模板，彻底告别僵硬贴纸抠图与 AI 崩字。
- **零 Playwright 强制依赖**：`render_cover_douyin.py` 直接调用本地 Chrome / Chromium 无头渲染并引用本地 Noto 字体，同步输出 `1080×1440` 竖版封面、`1920×1080` 真实居中裁切首帧与 `180×240` 手机缩略图。
- **更新脱敏展示图**：新增 `assets/showcase/douyin-v4.1-showcase.jpg` 6 宫格实测样张；完整保留 v4.0 六类内容设计与 v3 24 套历史预设，零破坏兼容。

## v4.0.0 · 2026-12-07

- 默认设计入口改为六类内容设计，旧v3命令和24个预设ID保留。
- 新增四张原创无字主题图、两套原创几何设计与本地Noto中文字体（含OFL许可）。
- 按内容关键词匹配风格，显式内容类型优先；全部文案≤15字，超长不截断。
- 真实测量文字边界；按16:9真实中心区域输出首帧，不再拼贴窄竖卡。
- 导出1080×1440封面、1920×1080首帧、180×240缩略图、可编辑HTML与画廊、JSON检查报告。
- 补充设计来源、许可与实际成图对比，修复v3相对输出路径报错。
- 新增匹配、输入保护与实际出图测试；安装子目录携带完整脚本和素材。
- 兼容：v3参数不变；v4参数请使用独立新入口，不承诺旧脚本自动获得新排版。

# Changelog

All notable changes to **汇芯视频封面工坊 (`huixin-video-cover`)** will be documented in this file.

## [3.2.0] - 2026-12-07

### Added
- **公司教程 / 本人实操专属三件套（吸收 `gbro-cover-design` + `vane-gpt-image-skills`）**：新增 `#19 gbro-giant-desk`（巨人俯视微缩工位 + 亮黄警示条）、`#20 gbro-dual-cards`（左暗灰痛点小卡 vs 右亮黄结果大卡近大远小对比）、`#23 gbro-collage-yellow`（红蓝撞色撕纸黄标大字报），均原生支持透明去背本人头像与零错字矢量大字。
- **智能内容调配路由器（`--content "<视频标题/摘要>"`）**：无需记忆风格编号，传入视频内容即可按 5 大内容维度（公司教程实操 / 硬科技科学 / 商战财经 / 人物历史深扒 / 心理人文哲思）自动匹配最适合的 6 套并遵守真人头像边界铁律。
- **去俗套视觉黑名单（吸收 `ai_goge`）**：在 `presets_v3.json` 中固化禁止「发光蓝大脑、头顶亮灯泡、漫天钞票、廉价全息粒子」等低质符号。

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
