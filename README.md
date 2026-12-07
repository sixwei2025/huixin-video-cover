<div align="center">

<img src="assets/showcase/hero-banner.jpg" alt="汇芯视频封面工坊 v3.0 — 24 套强可视化短视频封面矩阵与双画幅同步渲染引擎" width="100%" />

# 汇芯视频封面工坊（24 套千面千骨平面设计矩阵）
### `huixin-video-cover` · 彻底告别模板同质化！24 套独立平面构图骨相 × 9 秒直出 3:4 与 16:9 双画幅

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Specification-C8102E?style=flat-square)](https://agentskills.io)
[![Runtime](https://img.shields.io/badge/Runtime-Python%203%20%C2%B7%20Playwright%20%C2%B7%20Pillow-18181B?style=flat-square)](#二一句话快速开始)
[![Styles](https://img.shields.io/badge/Cover%20Matrix-24%20Styles%20(4%C3%976)-B45309?style=flat-square)](#一24-套强可视化封面全景画廊与正反对比)
[![License](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](LICENSE)

> 🔴 **作者：袁六伟 · 台州汇芯**｜一人 AI 公司创业者，学员 7000+，客户 100+，得到 / 华为分享老师  
> 📮 更多 AI 工具实测与自动化实战，关注 **公众号 / 视频号：袁六伟**

**专为抖音、视频号、小红书与 B 站打造的程序化短视频封面引擎。**  
融合 Twitter/X 高赞多材质封面系统、国际顶流视觉语言（*Nature*、*The Economist*、*Bloomberg*、*Johnny Harris*、*Vox*、*Bento*）与代码级双安全区渲染，把传统“纯黑底贴大字报”升级为 **4 大视觉军团 × 6 套 = 24 套强可视化封面矩阵**，每次渲染同步产出 **3:4 竖版独立封面 (`1080×1440`)** 与 **16:9 第 `0.01s` 居中首帧 (`1920×1080`)**。

```bash
# 方式 A：通过 skills CLI 一键安装（推荐）
npx skills add sixwei2025/huixin-video-cover

# 方式 B：克隆仓库
git clone https://github.com/sixwei2025/huixin-video-cover.git
```

[24套画廊与对比](#一24-套强可视化封面全景画廊与正反对比) · [一句话快速开始](#二一句话快速开始) · [四步流水线架构](#三流水线架构与自动质检拆解) · [高频翻车点根治](#四高频翻车点根治方案) · [目录结构与边界](#五仓库目录结构与诚实边界)

</div>

## 版本记录

当前版本：`v3.1.0` · 2026-12-07  
完整变化记录见 [CHANGELOG.md](CHANGELOG.md)。

---

## 新手安装：把链接发给 AI

打开 **WorkBuddy、Codex、Claude Code** 或其他支持技能安装的 AI 智能体，把下面这段话直接发到对话框，让它帮你安装：

```text
帮我安装这个仓库里的技能：
https://github.com/sixwei2025/huixin-video-cover
```

不需要自己先敲安装命令，按 AI 的提示完成即可。安装后可以接着问：“这个技能怎么用？带我给一条 AI 科普视频出 6 套封面对比。”

> 说明：本仓库为独立开源 **Agent Skill**（MIT 协议），需本机具备 Python 3、Playwright（或系统 Chrome）及 Pillow 环境；不包含桌面端安装包。

---

## 一、24 套强可视化封面全景画廊与正反对比

### 1. 实测直出：v3.1「千面千骨」24 套独立平面构图全景墙（`--render-all-24` 9 秒一次产出）
> 24 套风格完全独立的 HTML 构图骨架、5 种字体性格（粗黑/人文宋体/毛笔书法/等宽代码/数字）与 16+ 色彩家族——从 IBM 瑞士栅格、包豪斯三原色、国际橙粗野大字报、酸绿 Y2K、克莱因蓝、日系竖排杂志、50/50 双联画，到黑胶封套、实体门票、牛皮纸绝密档案、极客终端 CLI、Apple Bento 魔方与 iOS 备忘录荧光笔，一眼立分高下。

<p align="center">
  <img src="assets/showcase/grid-24-styles.jpg" alt="汇芯视频封面工坊 v3.0 全部 24 套风格全景对比墙" width="100%" />
</p>

### 2. 融合外部 AI 3D 视觉底图：3:4 竖版封面 + 16:9 第 0.01s 首帧实测

<p align="center">
  <img src="assets/showcase/demo-3d-3x4.jpg" alt="3:4 竖版 AI 3D 融合封面实测" width="32%" />
  &nbsp;&nbsp;
  <img src="assets/showcase/demo-3d-16x9.png" alt="16:9 第 0.01s 居中安全区首帧实测" width="63%" />
</p>

### 3. 普通 AI 封面做法 vs 汇芯封面工坊 v3.0

| 对比维度 | 普通 AI 生图 / 裸大字报做法 | 汇芯视频封面工坊 `v3.0` |
| :--- | :--- | :--- |
| **文字清晰度** | AI 直接画中文字经常缺笔画、乱码、歪斜 | **底层图 + 代码排版分离**：AI 只负责无字视觉大片，HTML/Chrome 负责 100% 锐利零乱码汉字 |
| **背景视觉密度** | 死黑底或纯色块贴字，像廉价大字报 | **24 套强可视化矩阵**：支持 `--bg` 融合 3D/实拍大片，无外部图也自带 24 套高精程序化视觉引擎 |
| **多平台画幅兼容** | 抖音 3:4 好看，发 B 站 16:9 居中裁切直接截掉标题 | **居中双安全区**：全部文案水平+垂直居中，自动出 `1080×1440` + `1920×1080` 和谐虚化延展首帧 |
| **人物出镜风控** | 讲别人案例也误贴博主自己头像，被观众吐槽张冠李戴 | **头像边界守门**：23 套风格默认纯可视化零头像，仅个人 IP 杂志风在显式传入去背人像时渲染 |
| **选图效率** | 一张张改图反复导出，耗时半小时 | **单浏览器实例批处理**：`--batch 6` / `--render-all-24` 几秒出全套并自动拼高清对比墙 |

---

## 二、一句话快速开始

| 你对 AI 智能体说的话 | 自动执行的动作 |
| :--- | :--- |
| `列出全部 24 套视频封面风格` | 执行 `--list` 展示 4 大视觉军团 × 6 套风格矩阵 |
| `给我输出 3D 科研分子风的无字底图 Prompt，选题是生命科学` | 执行 `--prompt sci-3d-molecular --topic "..."` 输出专业生图提示词 |
| `给这期《AI会帮你活到120岁》批量出 6 套不同风格封面对比` | 执行 `--batch 6` 同步渲染 6 套 3:4 + 16:9 双画幅并拼 `grid_6.jpg` |
| `用这张 3D 背景图合成最终封面和 16:9 首帧` | 执行 `--style sci-3d-molecular --bg ./bg.jpg` 出成品双画幅 |

```bash
# 安装轻量依赖
pip3 install pillow playwright

# 1. 查看全部 24 套风格矩阵
python3 scripts/render_cover_v3.py --list

# 2. 获取某套风格的电影级 AI 无字底图 Prompt
python3 scripts/render_cover_v3.py --prompt sci-3d-molecular --topic "AI breakthroughs in life sciences"

# 3. 融合外部 AI 视觉大片底图，渲染单套 3:4 封面 + 16:9 首帧
python3 scripts/render_cover_v3.py \
  --style sci-3d-molecular \
  --bg ./cover_bio_bg.jpg \
  --title-top "AI会帮你" \
  --title-accent "活到120岁" \
  --kicker "1971 — 2026 生命科学核爆" \
  --subtitle "1年干完生命科学50年1000倍" \
  --metric "1000×" \
  --out ./covers_out

# 4. 一键批量生成 6 套跨军团对比图（自动拼 6 宫格）
python3 scripts/render_cover_v3.py --batch 6 --title-top "AI会帮你" --title-accent "活到120岁" --out ./covers_6

# 5. 一键生成全部 24 套全景画廊墙（约 9 秒）
python3 scripts/render_cover_v3.py --render-all-24 --show-style-tag --out ./covers_24
```

---

## 三、流水线架构与自动质检拆解

<p align="center">
  <img src="assets/showcase/pipeline-architecture.jpg" alt="汇芯视频封面工坊 v3.0 四步流水线与全局质检护栏架构" width="100%" />
</p>

| 步骤 | 核心模块 | 关键动作与校验规则 | 输出产物 |
| :--- | :--- | :--- | :--- |
| **01 · 赛道路由** | `references/presets_v3.json` | 4 大军团（暗黑科技数据 / 调查纪实故事 / 立体微缩版画 / 实战对比转化）共 24 套预设与 AI 底图 Prompt 模板 | 匹配风格与无字底图 Prompt |
| **02 · 双引擎底图** | `_procedural_svg_stage` / `--bg` | 有外部大片时叠加径向暗角与取景框防抢字；无外部图时启用 24 套程序化高精 SVG 视觉底图 | 强可视化底图层 |
| **03 · 居中安全排版** | `build_cover_html` | 根据主标题字数自动动态计算防溢字号，严格水平+垂直居中，提醒主文案控制在 ≤15 字 | `1080×1440` 高清竖版封面 |
| **04 · 双画幅与拼墙** | `make_16x9_opening` / `make_contact_sheet` | 将 3:4 封面嵌入 16:9 正中 `810×1080` 安全区并和谐高斯虚化延展双翼；批量时自动拼接 6/24 宫格对比墙 | `_3x4.jpg` + `_16x9_opening.png` + `grid_*.jpg` |

---

## 四、高频翻车点根治方案

1. **B 站 16:9 裁切把标题砍掉一半**：传统封面习惯把大字贴顶或贴底，发 B 站横屏流会被拦腰截断。v3.0 强制所有主标题、副标题、眉标收敛在 3:4 画布中央核心区，实测同时完整适配抖音/视频号 3:4 与 B 站 16:9。
2. **16:9 视频第 0.01 秒左右出现丑陋黑边**：直接把 3:4 图贴在纯黑 16:9 画布上显得廉价。本引擎采用原图高斯模糊 + 压暗延展作为左右两翼并加柔和居中投影，全屏观感统一高级。
3. **AI 直接生成含字封面导致错别字返工**：把视觉创意和文字排版解耦——用 `--prompt` 让 AI 专注生成 100% 无字的 3D/摄影/版画底图，再由本脚本 0.3 秒套上零误差矢量字体。
4. **单张启停浏览器导致批量渲染极慢**：v3.0 复用同一个 Playwright Chromium 实例，24 套全高清双画幅 + 24 宫格画廊总耗时压在 10 秒以内。

---

## 五、仓库目录结构与诚实边界

```text
huixin-video-cover/
├── SKILL.md                                     # 技能主协议（兼容 npx skills add）
├── skills/huixin-video-cover/SKILL.md           # 标准子目录技能入口
├── scripts/render_cover_v3.py                   # 24 套双画幅高速渲染引擎
├── references/presets_v3.json                   # 24 套风格注册表与 AI 无字底图 Prompt 库
├── assets/showcase/
│   ├── hero-banner.jpg                          # 1600×700 首屏视觉横幅
│   ├── pipeline-architecture.jpg                # 1600×680 流水线架构图
│   ├── grid-24-styles.jpg                       # 24 套全量风格实测对比墙
│   ├── demo-3d-3x4.jpg                          # AI 3D 底图融合 3:4 实测样本
│   └── demo-3d-16x9.png                         # 16:9 第 0.01s 安全区首帧实测样本
├── CHANGELOG.md
├── LICENSE                                      # MIT License
└── README.md
```

- **诚实边界**：本工具自带 24 套程序化可视化 SVG 底图可离线零成本直出；若追求 3D 分子、实拍静物、立体微缩等写实光影大片，建议配合 `--prompt` 先用你常用的生图模型（Gemini / Flux / Midjourney 等）生成无字底图，再通过 `--bg` 传入本引擎完成精准排版与双画幅封装。本开源仓库不包含任何个人肖像资产，需人像出镜时请通过 `--portrait` 传入你自己的透明底去背人像 PNG。

---

## 关于作者与汇芯开源生态矩阵

**袁六伟 · 台州汇芯创始人**｜得到 / 华为分享老师 · 多家企业 AI 落地顾问 · 一人 AI 公司实战派  
累计带出实战学员 **7000+**，服务企业商单客户 **100+**（覆盖近 **20** 个行业）。关注微信公众号 / 视频号：**袁六伟**。

| 开源仓库 | 核心定位 | 协议 |
| :--- | :--- | :---: |
| [`sixwei2025/huixin-video-cover`](https://github.com/sixwei2025/huixin-video-cover) | **汇芯视频封面工坊 v3.0（本仓库）**：24 套强可视化双画幅封面矩阵 | MIT |
| [`sixwei2025/hxbaokuan-sync`](https://github.com/sixwei2025/hxbaokuan-sync) | 汇芯爆款桌面端连接器：本地 AI 产出视频/文章零暗号自动归档 | MIT |
| [`sixwei2025/dark-infographic-video-skill`](https://github.com/sixwei2025/dark-infographic-video-skill) | 暗黑数据可视化科普短视频自动化引擎 | MIT |
| [`sixwei2025/3d-map-video-skill`](https://github.com/sixwei2025/3d-map-video-skill) | 3D 地形地球俯冲讲史与商业地理短视频产线 | MIT |
| [`sixwei2025/trending-news-video-skill`](https://github.com/sixwei2025/trending-news-video-skill) | 热点新闻深扒与商业调查短视频总控 | MIT |
| [`sixwei2025/auto-tutorial-skill`](https://github.com/sixwei2025/auto-tutorial-skill) | 真实软件操作取证与推拉运镜教程视频引擎 | MIT |
| [`sixwei2025/talking-head-video-skill`](https://github.com/sixwei2025/talking-head-video-skill) | 全风格 AI 口播短视频产线全家桶 | MIT |
| [`sixwei2025/psych-kepu-video-skill`](https://github.com/sixwei2025/psych-kepu-video-skill) | 扁平卡通心理与认知科普短视频引擎 | MIT |
| [`sixwei2025/wechat-cover-skill`](https://github.com/sixwei2025/wechat-cover-skill) | 微信公众号六套杂志风封面渲染工坊 | MIT |
| [`sixwei2025/workbuddy-wechat-autopilot`](https://github.com/sixwei2025/workbuddy-wechat-autopilot) | 公众号九步全自动写稿、排版、质检与草稿箱投递 | MIT |
| [`sixwei2025/huixin-skills-manager`](https://github.com/sixwei2025/huixin-skills-manager) | 汇芯本地技能管家桌面端（统一管理多 AI 员工 Skill） | MIT |
| [`sixwei2025/local-video-hub`](https://github.com/sixwei2025/local-video-hub) | 本地短视频资产中心（视频版 Obsidian） | MIT |
