<div align="center">

<img src="assets/showcase/hero-banner.jpg" alt="汇芯视频封面工坊 v5.0 · Google Flow Nano Banana 双模式引擎" width="100%" />

# 汇芯视频封面工坊
### `huixin-video-cover` · Google Flow (`gflow` / Nano Banana) 免费生图 × 14 套爆款封面双模式引擎

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-v5.0.0-C8102E?style=flat-square)](https://agentskills.io)
[![Image Engine](https://img.shields.io/badge/Google%20Flow-Nano%20Banana%202.1%20%2F%20Pro-0F766E?style=flat-square)](#二一键启用-gflow-生图与双模式速查)
[![Runtime](https://img.shields.io/badge/Runtime-Python%20%2B%20Chrome-18181B?style=flat-square)](#三快速开始与离线降级)
[![License](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](LICENSE)

> 🔴 **作者：袁六伟 · 台州汇芯**｜一人 AI 公司创业者，学员 7000+，客户 100+，得到 / 华为分享老师  
> 📮 更多 AI 工具实测与自动化实战，关注 **公众号 / 视频号：袁六伟**

**当前版本 `v5.0.0` · 2026-12-07** · [CHANGELOG](CHANGELOG.md) · [gflow 生图指南](references/gflow-guide-v5.md)

[实测成图](#一先看-gflow-nano-banana-真跑实测成图) · [双模式架构](#二一键启用-gflow-生图与双模式速查) · [快速开始](#三快速开始与离线降级) · [14 套风格矩阵](#四14-套全场景风格与安全区校验) · [目录与边界](#五目录结构与诚实边界)

</div>

## 新手安装：把链接发给 AI

打开 Antigravity、WorkBuddy、Codex 或其他支持 Agent Skills 的 AI 工具，直接把下面这段话发给它：

```text
帮我安装这个仓库里的技能：
https://github.com/sixwei2025/huixin-video-cover
```

本仓库是开源 **Agent Skill**，本地仅需 Python 3 + Pillow + 本机 Chrome（不再强制依赖 Playwright）；接入 `gflow-cli` 后可解锁 Google Flow **Nano Banana 2.1 / Pro 免费生图（0 Veo 积分）**。

```bash
npx skills add sixwei2025/huixin-video-cover
# 或克隆完整项目
git clone https://github.com/sixwei2025/huixin-video-cover.git
```

---

## 一、先看 `gflow` (Nano Banana) 真跑实测成图

### 🆕 v5.0 Google Flow 双模式实测 6 宫格（0 Veo 积分直出）

![汇芯视频封面工坊 v5.0 gflow Nano Banana 真跑实测 6 宫格](assets/showcase/gflow-v5-showcase.jpg)

> 以上 6 张均由本仓库 `scripts/render_cover.py --gflow` 真实调用 Google Flow **Nano Banana 2.1（`nano2`）** 与 **Nano Banana Pro（`nano-pro`）** 一键生成，全部通过真实 16:9 居中裁切安全区校验，**耗时 0 Veo 积分**（走 Google Flow 每日图片配额）。

### v5.0 相比 v4.x 彻底解决了什么？

| 旧版痛点（v4.1 及以前） | v5.0 改造方案 |
| :--- | :--- |
| 生图与排版完全断裂，得去外面画完图再传 `--bg` | **内置 `gflow_bridge.py`**：一句话自动编译定制 Prompt 并调用 `gflow`（Nano Banana 2.1 / Pro）出图 |
| 要么只能纯代码叠字，要么只能纯 AI 出图容易崩字 | **双模式并存**：`--mode hybrid`（默认零崩字混合引擎）+ `--mode direct`（Nano Banana Pro 电影级原生海报直出） |
| 仓库自带毛笔书法字体却一直闲置，缺院线电影高级感 | **新增 2 套院线大片引擎**：`cinema-calligraphy`（35mm 光影 + 马善政书法 + 朱砂印章）与 `cinema-triptych`（自动生 3 张互补分镜三联画幅） |
| 博主本人封面容易出现“假抠图贴纸感” | **支持 `--ref` i2i 实景人物融图**：自然融合工作室物理光影，胸前留净区绝不压脸 |
| `render_cover_v4` 强依赖 Playwright，无环境就报错 | **双渲染后端**：Playwright 优先，未装时自动切系统 Chrome Headless 零依赖后端，同样执行真实浏览器 DOM 安全区实测 |

---

## 二、一键启用 `gflow` 生图与双模式速查

![v5.0 Google Flow 双模式与安全区校验流程图](assets/showcase/pipeline-architecture.jpg)

### 两种生图模式对比

| 模式 | 默认模型 | 核心特点 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **`--mode hybrid`（默认）** | `nano2`（Nano Banana 2.1） | `gflow` 专职画无字 3:4 定制底图 / 手绘小人 / 三联分镜 / 实景摄影，代码精准叠居中大字并实测 16:9 边界 | **90% 日常主力**：100% 零错字、严格保指定标题原文、自带可编辑 HTML |
| **`--mode direct`** | `nano-pro`（Nano Banana Pro） | Google Flow 图像模型一步生成光影与字体原生融合的电影海报，再自动做 16:9 居中首帧与选图画廊 | 电影级视觉海报、创意手写/立体字融光影（交付前人工核验中文字形） |

> Google Flow 全部图像模型（`nano2` / `nano-pro` / `nano2-lite`）与 `--upscale 2k` 高清放大均走每日免费图片配额，**消耗 0 Veo 积分**。详见 [references/gflow-guide-v5.md](references/gflow-guide-v5.md)。

---

## 三、快速开始与离线降级

```bash
cd huixin-video-cover

# 0. 查看全部 14 套风格与可用 gflow 模型 / 检测本机 gflow 登录态
python3 scripts/render_cover.py --list
python3 scripts/render_cover.py --check-gflow

# 1. 院线电影书法海报（hybrid 混合模式 + Nano Banana 2.1，默认 0 Veo 积分）
python3 scripts/render_cover.py --gflow --style cinema-calligraphy \
  --title-top 中国2026 --title-accent 手温与星火 --seal 年度 --out ./covers

# 2. 院线三联画幅（自动生成 3 张互补电影分镜剧照拼三联）
python3 scripts/render_cover.py --gflow --style cinema-triptych \
  --title-top 时代影像 --title-accent 凡人微光 --seal 纪录 --out ./covers

# 3. 抖音 30.7万赞同款：白底双层粗字 + 62% 留白手绘小人
python3 scripts/render_cover.py --gflow --style white-cartoon \
  --title-top 一周学会 --title-accent WorkBuddy --out ./covers

# 4. 抖音 10万+科普同款：电影大片 + 亮黄 4 字贴纸
python3 scripts/render_cover.py --gflow --style cinema-sticker \
  --sticker 科学实锤 --title-top AI会帮你 --title-accent 活到120岁 --out ./covers

# 5. 本人工作室实景摄影融图（i2i 彻底消灭抠图贴纸感）
python3 scripts/render_cover.py --gflow --style editorial-portrait \
  --ref ./portrait.jpg --title-top WorkBuddy --title-accent 保姆级实战 --out ./covers

# 6. Nano Banana Pro 原生海报直出（一次抽 2 张进画廊对比挑图）
python3 scripts/render_cover.py --gflow --mode direct --model nano-pro --count 2 \
  --style cinema-calligraphy --title-top 中国2026 --title-accent 山河灯火 --seal 影像 --out ./covers_direct

# 7. 未安装 gflow 时：零素材离线出图 / 同题批量对比 6 套
python3 scripts/render_cover.py --batch douyin \
  --title-top WorkBuddy --title-accent 实战教程 --out ./compare
```

**开源无痛降级**：即使你的电脑尚未安装 `gflow-cli`，脚本仍可正常离线渲染（`neon-dark` / `soft-gradient` / `v4` 矢量与原创底图 / 本地 `--bg`），传 `--gflow` 时会自动把本次精准编译好的英文 Prompt 写入 `gflow_prompt.txt` 并优雅回退。

---

## 四、14 套全场景风格与安全区校验

### A. 抖音原生 & 院线大片主力引擎（8 套 · 零网页卡片味）

| 风格 ID | 中文名 | 适用内容 | 视觉特征 |
| :--- | :--- | :--- | :--- |
| `cinema-calligraphy` | 院线书法海报 | 年度纪录、人文历史、品牌大片 | 35mm 电影光影底图 + 马善政毛笔书法 + 朱砂红印章 |
| `cinema-triptych` | 院线三联画幅 | 年度复盘、宏大叙事、商业专题 | 3 张电影分镜纵向三拼 + 中央书法与印章 |
| `cinema-sticker` | 大片亮黄贴纸 | 科技科普、生命科学、热点深扒 | 电影写实大片 + 4 字亮黄斜贴纸 + 无框居中白字 |
| `white-cartoon` | 白底双层手绘 | AI 教程、WorkBuddy 实操、干货合集 | 纯白底 62% 留白 + 实心/空心双层粗字 + 底部手绘小人 |
| `cinema-3d` | 暗黑3D白金字 | 硬核科技、商业破局、未来趋势 | 满画幅暗黑 3D 视觉奇观 + 居中白金巨字 |
| `editorial-portrait` | 实景人物摄影 | 博主本人教程、个人 IP 口播 | `--ref` i2i 工作室自然光影融图 + 胸前无框大字（不压脸） |
| `neon-dark` | 暗夜荧光巨字 | 重磅干货、工具清单、极速出图 | 纯黑暗夜微光 + 荧光黄绿发光巨字 |
| `soft-gradient` | 清新柔渐变 | 系列教程、零素材极速出图 | 天蓝雾紫柔渐变 + 粗黑体与汇芯红强调 |

### B. v4.0 六类内容平面设计矩阵（6 套完整保留）

![六类内容封面实际输出](assets/showcase/v4-six-covers.jpg)

`sculpture`（科技雕塑）｜`editorial`（红黑编辑）｜`swiss`（瑞士构成）｜`ink`（东方留白）｜`signal`（认知印刷）｜`contrast`（切面对比），可直接在 `render_cover.py --style <id>` 或 `render_cover_v4.py` 中调用；`render_cover_v3.py` 24 套历史预设同步保留零破坏。

### 严格交付与安全区实测标准

- **总字数上限**：主标题 + 副标题合计严格 **≤15 字**，超长直接报错绝不自动截断。
- **真实 16:9 居中裁切计算**：`1080×1440` 竖图居中裁出 `16:9` 对应 `y=416.25..1023.75`。引擎在真实浏览器内测量每段文字的 `BoundingBox`，强制收敛在 `x=100..980, y=422..1018` 安全区内，确保抖音/视频号竖屏与 B 站横屏双端完整展示。
- **标准交付包**：每次运行同步生成 `*_3x4.jpg`（1080×1440）、`*_16x9.png`（1920×1080 真实居中裁切首帧）、`*_thumb.jpg`（180×240 手机缩略图）、可移植 `*.html`（零绝对路径、零外网字体）、`index.html` 交互选图画廊、`contact-sheet.jpg` 总览拼图与 `quality-report.json`。

---

## 五、目录结构与诚实边界

```text
huixin-video-cover/
├── SKILL.md / README.md / CHANGELOG.md / LICENSE / NOTICE
├── requirements.txt
├── scripts/
│   ├── render_cover.py          # v5.0 统一默认入口（兼容 v4 --demo）
│   ├── render_cover_v5.py       # v5.0 双模式总控渲染引擎（Playwright + Chrome 零依赖双后端）
│   ├── gflow_bridge.py          # Google Flow (gflow-cli) Nano Banana 生图桥接与 Prompt 编译器
│   ├── render_cover_douyin.py   # v4.1/v5.0 抖音原生兼容入口
│   ├── render_cover_v4.py       # v4.0 六类平面设计引擎
│   ├── render_cover_v3.py       # v3.x 历史 24 套预设
│   ├── test_cover_v5.py         # v5.0 双模式/安全区/离线降级自动化测试
│   └── test_cover_v4.py         # v4.0 回归测试
├── assets/
│   ├── art/                     # 原创无字概念底图
│   ├── fonts/                   # NotoSansSC / NotoSerifSC / MaShanZheng（均附 OFL 许可）
│   └── showcase/                # v5.0 gflow 真跑 6 宫格、头图、架构图与历史样张
├── references/
│   ├── gflow-guide-v5.md        # gflow Nano Banana 生图模型与双模式指南
│   ├── douyin-prompts-v4.1.md   # 抖音原画 Prompt 配方
│   ├── design-research-v4.md    # 设计研究来源
│   └── presets_v3.json          # v3 24 套预设注册表
└── skills/huixin-video-cover/   # 自包含 Skill 包（支持 npx skills add）
```

**诚实边界**：
- AI 生图依赖 `gflow-cli` 与 Google Flow 账号每日图片配额；未安装 `gflow` 时自动走离线渲染。
- `direct` 原生海报直出模式虽然视觉光影融合极强，但图像模型偶发个别中文笔画瑕疵，交付前请务必肉眼复核或切回默认的 `hybrid` 零崩字模式。
- 默认严禁贴本人头像；使用 `editorial-portrait` 时必须显式传入本人授权参考照 `--ref`。
- 自动化验证：`python3 scripts/test_cover_v5.py`（无 Playwright 与有 Playwright 双环境均已实测通过）与 `python3 scripts/test_cover_v4.py`。

---

## 关于作者与汇芯开源生态矩阵

**袁六伟 · 台州汇芯创始人**｜得到 / 华为分享老师 · 多家企业 AI 落地顾问 · 一人 AI 公司实战派  
累计带出实战学员 **7000+**，服务企业商单客户 **100+**（覆盖近 **20** 个行业）。关注微信公众号 / 视频号：**袁六伟**。

| 开源仓库 | 核心定位 | 协议 |
| :--- | :--- | :---: |
| [`sixwei2025/huixin-video-cover`](https://github.com/sixwei2025/huixin-video-cover) | **汇芯视频封面工坊 v5.0（本仓库）**：gflow Nano Banana 双模式生图 × 14 套爆款封面引擎 | MIT |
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
