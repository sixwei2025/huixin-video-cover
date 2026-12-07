<div align="center">

<img src="assets/showcase/hero-banner.jpg" alt="汇芯视频封面工坊 · 六类内容设计" width="100%" />

# 汇芯视频封面工坊
### `huixin-video-cover` · 让内容决定设计

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Specification-C8102E?style=flat-square)](https://agentskills.io)
[![Runtime](https://img.shields.io/badge/Runtime-Python%20%2B%20Chrome-18181B?style=flat-square)](#二一句话快速开始)
[![Checks](https://img.shields.io/badge/Core%20Rule-Crop%20Safety-B45309?style=flat-square)](#三生成与检查)
[![License](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](LICENSE)

> 🔴 **作者：袁六伟 · 台州汇芯**｜一人 AI 公司创业者，学员 7000+，客户 100+，得到 / 华为分享老师
> 📮 更多 AI 工具实测与自动化实战，关注 **公众号 / 视频号：袁六伟**

**当前版本 `v4.1.0` · 2026-12-07** · [CHANGELOG](CHANGELOG.md)

[实际成图](#一先看实际成图) · [快速开始](#二一句话快速开始) · [生成与检查](#三生成与检查) · [设计改进](#四这次具体改了什么) · [目录与边界](#五目录与诚实边界)

</div>

## 新手安装：把链接发给 AI

打开 Codex、WorkBuddy 或其他支持本地技能安装的 AI，把下面这段话发给它：

```text
帮我安装这个仓库里的技能：
https://github.com/sixwei2025/huixin-video-cover
```

安装的是 Skill，运行环境另需 Python、Playwright、Pillow 与 Chrome / Chromium。

```bash
npx skills add sixwei2025/huixin-video-cover
# 或克隆完整项目
git clone https://github.com/sixwei2025/huixin-video-cover.git
```

## 一、先看实际成图

### 🆕 v4.1 抖音原生爆款引擎（零网页卡片 · 实拍对标 3万~30.7万赞）

![抖音原生爆款引擎实测6图](assets/showcase/douyin-v4.1-showcase.jpg)

v4.1 基于抖音「AI教程 / 科技科普」高赞实拍墙提炼，**彻底砍掉方框卡片与僵硬贴纸抠图**，新增 `scripts/render_cover_douyin.py` 6 套抖音原生爆款引擎与 `references/douyin-prompts-v4.1.md` AI 无字原画/实景摄影 Prompt 配方：

| 抖音风格 ID | 对标真实高赞范式 | 适用内容 |
| --- | --- | --- |
| `white-cartoon` | 抖音 30.7万赞白底实心/空心双层粗字 + 底部手绘小人 | AI 教程、软件保姆级实操、干货合集 |
| `cinema-sticker` | 抖音 10万+ 电影写实/3D 大片 + 亮黄 4 字斜贴纸 + 无框白字 | 科技科普、生命科学、热点深扒 |
| `editorial-portrait` | 完整工作室实景人物摄影（自然光影绝不贴纸）+ 胸前无框大字 | 博主本人实操教程、个人 IP 口播 |
| `cinema-3d` | 满画幅暗黑 3D 视觉奇观 + 居中白金巨字 | 硬核科技、商业前沿、数据科普 |
| `neon-dark` | 抖音 4.3万赞纯黑暗夜微光 + 荧光黄绿发光巨字 | 重磅教程、深度复盘、极简干货 |
| `soft-gradient` | 抖音 4.9万赞清新天蓝紫柔渐变 + 极粗黑/汇芯红字 | 零素材极速出图、系列教程 |

```bash
# 抖音爆款引擎一键实测（使用系统 Chrome 无头渲染，零远程字体依赖）
python3 scripts/render_cover_douyin.py --list
python3 scripts/render_cover_douyin.py --style cinema-sticker --bg ./cinema.jpg \
  --sticker 科学实锤 --title-top AI会帮你 --title-accent 活到120岁 --out ./covers
python3 scripts/render_cover_douyin.py --batch \
  --title-top WorkBuddy --title-accent 最全实战教程 --sub "（保姆级 存下吧）" --out ./covers
```

### v4.0 六类内容平面设计矩阵（完整保留）

![六类内容封面实际输出](assets/showcase/v4-six-covers.jpg)

v4 的六套设计分别服务于科技、商业、教程、人文、认知与对比内容。自带四张原创无字主题图，中文标题由代码排版，文字不交给图像模型绘制。另有瑞士几何和红黑切面两套原创矢量设计。旧版24套仍可调用，作为历史预设保留。

| 风格 | 适用内容 | 具体表达 |
| --- | --- | --- |
| 科技雕塑 `sculpture` | AI前沿、生命科学 | 金属螺旋、深黑空间、黑体与宋体对照 |
| 红黑编辑 `editorial` | 商业、公司、品牌 | 红色折纸主体、编辑衬线、暗部留白 |
| 瑞士构成 `swiss` | 软件教程、工作流 | 米白纸感、结构几何、粗黑字体 |
| 东方留白 `ink` | 人文、历史、哲学 | 水墨、朱砂日轮、短中文竖排 |
| 认知印刷 `signal` | 心理、认知、选择偏差 | 眼睛版画拼贴、纸张肌理、字级对比 |
| 切面对比 `contrast` | 横评、决策、前后对比 | 红黑切面、强弱文字、路径隐喻 |

同一选题的六种版式用于选方向，不意味着六种主体都适合该内容。请根据主题选主体，使用新主题图时传 `--bg`。

![相同标题的旧版与新版实际输出](assets/showcase/before-after.jpg)

## 二、一句话快速开始

对 Agent 说：“用汇芯封面工坊给这条 WorkBuddy 软件教程做封面，标题用『WorkBuddy工作流重构』，保留原文，检查横屏裁切。”

```bash
cd huixin-video-cover
# 已有成功环境优先复用；首次使用才安装依赖
python3 -m pip install -r requirements.txt
# 如本机没有 Chrome，首次安装 Playwright Chromium：
python3 -m playwright install chromium

python3 scripts/render_cover.py --track 软件教程 \
  --title-top WorkBuddy --title-accent 工作流重构 --out ./covers

# 六类实际内容样张
python3 scripts/render_cover_v4.py --demo --out ./examples
# 同题六种设计
python3 scripts/render_cover_v4.py --batch 6 \
  --title-top AI正在 --title-accent 改写生命 --out ./comparison
# 自定义无字主题素材
python3 scripts/render_cover_v4.py --style editorial --bg ./subject.png \
  --title-top 一人公司 --title-accent 如何破局 --out ./custom
```

`--style auto` 按关键词匹配，显式 `--track` 优先；不属于模型语义理解。`--style` 可指定任一风格。所有标题与可选副标题合计≤15字，超长报错，绝不自动截断。

历史命令保留：`python3 scripts/render_cover_v3.py --render-all-24 --out ./legacy`。同时修复了v3相对输出路径无法转为本地URL的问题。

## 三、生成与检查

![生成与检查流程](assets/showcase/pipeline-architecture.jpg)

| 阶段 | 处理 | 检查 / 产物 |
| --- | --- | --- |
| 内容与素材 | 明确标题、内容类型、主题主体 | 无头像默认；全部文案≤15字 |
| 版式 | 使用本地 Noto 字体，按实际字符宽度调字号 | 指定标题不截字、主标题不折行 |
| 裁切 | 测量每段文字在浏览器中的实际边界 | 中央 `x=135..945,y=432..1008` |
| 输出 | 一次运行导出竖图、首帧、缩略图、HTML | JPG `1080×1440`、PNG `1920×1080`、缩略图 `180×240` |
| 选图 | 生成可点击原图画廊与总览 | `index.html`、`contact-sheet.jpg`、`quality-report.json` |

HTML 旁的 `.assets/` 是字体依赖，交付时一起复制。渲染不请求远程字体。新首帧直接截取同一页面的真实中心区域，使用相同缩放比例，避免横屏中间只放一张窄竖卡。

## 四、这次具体改了什么

| 旧版问题 | v4处理 |
| --- | --- |
| 一张模板换色或装饰 | 六种内容设计：字体、字级、阅读方向与材质分别处理 |
| “3D”名称但默认只有曲线 | 生命科学样张使用原创金属螺旋主题图；其他科技话题可换主体 |
| 小字和标签过多 | 默认只保留两段主标题，去掉无关页码、假行情与默认效率数字 |
| 安全区只靠约定 | 实测文字边界，越界即停止 |
| 字体随操作系统变化 | 分发 Noto Sans SC / Serif SC 与 OFL许可 |
| 只看大图 | 同步生成手机缩略图；实际打开检查 |

**裁切的关键计算**：1080×1440竖图按16:9居中裁切，保留的是 `1080×607.5`，即 `y=416.25..1023.75`。810×1080的外层安全框不能代替这个计算。v4文字还留有额外内边距。

设计来源与取舍：[设计研究记录](references/design-research-v4.md)。参考了 [Fantastic Posters](https://github.com/robonuggets/fantastic-posters) 的多风格样例、[Typographic Poster Generator](https://github.com/endritngjelina/Typographic-Poster-Generator) 的字体实验及 [IBM Plex](https://github.com/IBM/plex) 的字级体系。只研究原则，未复制这些项目的代码或图片。

## 五、目录与诚实边界

```text
huixin-video-cover/
├── SKILL.md / README.md / CHANGELOG.md / LICENSE / NOTICE
├── requirements.txt
├── scripts/
│   ├── render_cover.py          # 新默认入口
│   ├── render_cover_v4.py       # 六类设计、裁切报告与画廊
│   ├── render_cover_v3.py       # 历史24套预设
│   └── test_cover_v4.py         # 匹配、保护规则与实际渲染验证
├── assets/
│   ├── art/                    # 四张原创无字概念图
│   ├── fonts/                  # 两款Noto字体与OFL许可
│   └── showcase/               # 真实出图与前后对比
├── references/design-research-v4.md
└── skills/huixin-video-cover/   # 自包含安装包，含脚本与素材
```

- 主题插画是AI生成的概念视觉，几何设计是原创矢量；不伪装成实拍、真实软件UI或实际数据图表。
- 不自称“95分”、不承诺爆款或点击率；裁切通过不等于审美通过，最终看实际成图。
- 自带底图可复用，但相同素材不是无限多原创主题。题材不匹配时需要新的图片；`--bg` 接本地文件，本脚本不自动调用付费图像API。
- 默认无人像。新v4不自动加人像；本人教程若需要透明去背人物，应额外做避脸专用构图。
- 仅在本机macOS与现有Chrome环境完成实测；其他系统需装好依赖后自行验收。
- 新增代码为MIT，Noto字体按OFL分发，见 [NOTICE](NOTICE)。

验证：`python3 scripts/test_cover_v4.py`。检查包括关键词匹配、显式内容类型优先、文案超长/空标题阻断、实际竖排与长英文渲染、图片尺寸和本地可移植HTML。

---

## 关于作者与汇芯开源生态矩阵

**袁六伟 · 台州汇芯创始人**｜得到 / 华为分享老师 · 多家企业 AI 落地顾问 · 一人 AI 公司实战派  
累计带出实战学员 **7000+**，服务企业商单客户 **100+**（覆盖近 **20** 个行业）。关注微信公众号 / 视频号：**袁六伟**。

| 开源仓库 | 核心定位 | 协议 |
| :--- | :--- | :---: |
| [`sixwei2025/huixin-video-cover`](https://github.com/sixwei2025/huixin-video-cover) | **汇芯视频封面工坊 v4.0（本仓库）**：六类内容设计、主题视觉与双画幅封面 | MIT |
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
