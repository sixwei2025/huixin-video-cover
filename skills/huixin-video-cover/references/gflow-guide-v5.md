# 汇芯视频封面工坊 v5.0 · Google Flow (`gflow`) 生图模型使用指南

> 核心亮点：**Google Flow 图像生成（Nano Banana 2.1 / Pro / Lite 与 2K 放大）走每日图片配额，消耗 0 Veo 积分**，原生支持 `3:4` 竖版封面、参考图 `i2i` 实景融图与 `@Name` 锁定角色。

## 1. 可选图像模型对比

| 模型别名 | 底层模型 | 适用模式与场景 | Veo 积分消耗 |
| :--- | :--- | :--- | :---: |
| `nano2`（默认） | Nano Banana 2.1 | 日常 90% 封面首选（`hybrid` 混合引擎无字大片、手绘小人、三联分镜、实景融图） | **0 积分** |
| `nano-pro` | Nano Banana Pro | `direct` 原生海报直出模式首选（一步生成电影级图文融合海报、极致光影与书法质感） | **0 积分** |
| `nano2-lite` | Nano Banana 2 Lite | 极速轻量试稿、快速验证构图方向 | **0 积分** |

## 2. 两大生图模式怎么选

### A. 混合双引擎（`--mode hybrid`，默认推荐）
- **流程**：`gflow`（默认 `nano2`）负责画**无字 3:4 定制底图 / 62% 留白手绘小人 / 3 张三联电影分镜 / 本人工作室实景摄影** → 本地 Chrome/Playwright 引擎叠加本地 `Noto Sans / Serif / MaShanZheng` 字体并实测 16:9 居中安全区。
- **优势**：100% 零崩字、严格遵守 ≤15 字与指定标题原文、自带可编辑 HTML 与 JSON 边界报告。

### B. 原生海报直出（`--mode direct`，电影质感上限）
- **流程**：`gflow`（默认 `nano-pro`）直接一步生成**光影与文字原生融合的完整 3:4 海报** → 本地脚本标准化为 `1080×1440` 竖图 + `1920×1080` 真实居中裁切首帧 + `180×240` 缩略图 + 选图画廊。
- **注意**：中文原生直出交付前必须肉眼核验中文字形无缺笔/错字；推荐加 `--count 2` 一次抽 2 张择优。

## 3. 高频命令速查

```bash
# 0. 检查本机 gflow 安装与登录状态
python3 scripts/render_cover.py --check-gflow

# 1. 院线书法海报（默认 hybrid + nano2）
python3 scripts/render_cover.py --gflow --style cinema-calligraphy \
  --title-top 中国2026 --title-accent 手温与星火 --seal 年度 --out ./covers

# 2. 院线三联画幅（自动让 gflow 生 3 张互补分镜剧照拼三联）
python3 scripts/render_cover.py --gflow --style cinema-triptych \
  --title-top 时代影像 --title-accent 凡人微光 --seal 纪录 --out ./covers

# 3. 抖音 30.7万赞同款：纯白底双层字 + 手绘小人
python3 scripts/render_cover.py --gflow --style white-cartoon \
  --title-top 一周学会 --title-accent WorkBuddy --out ./covers

# 4. 抖音 10万+ 同款：电影写实大片 + 亮黄 4 字贴纸
python3 scripts/render_cover.py --gflow --style cinema-sticker \
  --sticker 科学实锤 --title-top AI会帮你 --title-accent 活到120岁 --out ./covers

# 5. 本人出镜实景摄影融图（i2i 彻底告别抠图贴纸感）
python3 scripts/render_cover.py --gflow --style editorial-portrait \
  --ref ./my_photo.jpg --title-top WorkBuddy --title-accent 保姆级实战 --out ./covers

# 6. Nano Banana Pro 原生海报直出（一次抽 2 张进画廊挑图）
python3 scripts/render_cover.py --gflow --mode direct --model nano-pro --count 2 \
  --style cinema-calligraphy --title-top 中国2026 --title-accent 山河灯火 --seal 影像 --out ./covers_direct

# 7. 只想看编译好的 Prompt（不生图）
python3 scripts/render_cover.py --print-prompt --style white-cartoon \
  --title-top 一周学会 --title-accent WorkBuddy
```

## 4. 未安装 `gflow-cli` 时的优雅降级

本仓库完全兼容未安装 `gflow-cli` 的开源用户：
- 不加 `--gflow` 时，直接运行本地离线渲染（支持 `neon-dark` / `soft-gradient` / `v4` 矢量与自带原创底图，或传 `--bg <本地图片>`）。
- 加了 `--gflow` 但本机未安装或未登录时，脚本会自动把本次定制编译好的英文 Prompt 保存至 `gflow_raw/.../gflow_prompt.txt` 并优雅回退离线渲染（传 `--no-fallback` 可强制报错中止）。
- 如需接入 Google Flow：安装 `gflow-cli` 后执行 `gflow auth login --browser chrome` 登录 Google 账号即可。
