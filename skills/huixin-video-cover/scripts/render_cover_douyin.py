#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v4.1 · 抖音原生爆款渲染引擎 (render_cover_douyin.py)
====================================================================
基于抖音「AI教程 / 科技科普」高赞实拍样本提炼的 6 套零网页卡片味封面引擎：
  1. white-cartoon     · 抖音30.7万赞同款：纯白底 + 实心/描边空心双层粗字 + 稀缺小标 + 手绘小人
  2. cinema-sticker    · 抖音10万+科普同款：电影级写实/3D大片 + 亮黄4字斜贴纸 + 极简无框居中白字
  3. editorial-portrait· 实景人物摄影流：完整工作室实景摄影 + 胸前无框暖金/白居中大字（不压脸）
  4. cinema-3d         · 暗黑3D大片流：3D视觉奇观满画幅 + 居中白金巨字
  5. neon-dark         · 抖音4.3万赞同款：纯黑暗夜微光 + 荧光黄绿发光巨字 + 极简单行小标
  6. soft-gradient     · 抖音4.9万赞同款：清新天蓝紫柔渐变 + 极粗黑体与汇芯红强调 + 稀缺小标

特性：
  - 零多余边框、零圆角卡片、零PPT装饰线
  - 严格居中 16:9 安全区（兼容抖音/视频号 3:4 与 B 站 16:9 居中裁切）
  - 同步输出 1080x1440 竖版封面 + 1920x1080 真实居中裁切首帧 + 180x240 手机缩略图
  - 使用本地系统 Chrome / Chromium 无头渲染，零远程字体依赖

出品方：袁六伟 · 台州汇芯（公众号/视频号：袁六伟）｜ MIT License
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"

CHROME_CANDIDATES = [
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]

STYLES = {
    "white-cartoon": {
        "name": "白底双层字+手绘小人",
        "desc": "对标抖音30.7万赞AI教程：纯白底 + 实心/描边空心双层粗字 + 括号稀缺小标 + 底部手绘插画",
        "needs_bg": "可选（推荐纯白底60%留白手绘插画）",
    },
    "cinema-sticker": {
        "name": "电影大片+亮黄4字贴纸",
        "desc": "对标抖音10万+科技科普：电影级写实/3D概念大片 + 4字高对比亮黄斜贴纸 + 极简无框居中白字",
        "needs_bg": "推荐传入无字电影级大片",
    },
    "editorial-portrait": {
        "name": "实景人物摄影+无框大字",
        "desc": "完整工作室实景人物摄影（自然光影融合，绝不贴纸抠图）+ 胸前中下部无框暖金/纯白大字",
        "needs_bg": "需传入用户授权的实景人物摄影图",
    },
    "cinema-3d": {
        "name": "暗黑3D大片+白金巨字",
        "desc": "满画幅暗黑3D视觉奇观 + 中央柔和暗角 + 极简白/暖金超大居中字",
        "needs_bg": "推荐传入暗黑3D无字底图",
    },
    "neon-dark": {
        "name": "纯黑暗夜+荧光黄绿巨字",
        "desc": "对标抖音4.3万赞暴力黑底：深黑暗夜微光 + 荧光黄绿发光粗字 + 极简单行小标",
        "needs_bg": "无需底图（自带暗夜微光）",
    },
    "soft-gradient": {
        "name": "清新蓝紫柔渐变+粗黑红字",
        "desc": "对标抖音4.9万赞教程：天蓝雾紫柔渐变 + 极粗黑体与汇芯红强调 + 稀缺小标",
        "needs_bg": "无需底图（自带高级柔渐变）",
    },
}


def find_chrome() -> str:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).exists():
            return cand
    raise RuntimeError(
        "未找到 Chrome / Chromium，请安装 Chrome 或设置环境变量 CHROME_BIN。"
    )


def b64_img(p: Path) -> str:
    data = p.read_bytes()
    ext = p.suffix.lstrip(".").lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
    return f"data:image/{mime};base64,{base64.b64encode(data).decode('ascii')}"


def font_face_css() -> str:
    noto = FONT_DIR / "NotoSansSC-700.ttf"
    if noto.exists():
        return f"""
        @font-face {{
          font-family: 'LocalNoto';
          src: url('{noto.as_uri()}') format('truetype');
          font-weight: 100 900;
          font-style: normal;
        }}
        """
    return ""


def base_css() -> str:
    return f"""
    {font_face_css()}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px; height: 1440px; overflow: hidden;
      font-family: "Noto Sans SC", "LocalNoto", "PingFang SC", "Hiragino Sans GB", sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .canvas {{ position: relative; width: 1080px; height: 1440px; overflow: hidden; }}
    """


def auto_size(text: str, base: int, max_chars: int = 6) -> int:
    n = len(text.strip())
    if n <= max_chars:
        return base
    scale = max(0.56, max_chars / max(n, 1))
    return int(base * scale)


def build_html(
    style: str,
    title_top: str,
    title_accent: str,
    subtitle: str = "",
    sticker: str = "科学实锤",
    bg_path: Path | None = None,
) -> str:
    t1 = html.escape(title_top.strip())
    t2 = html.escape(title_accent.strip())
    sub = html.escape(subtitle.strip())
    stk = html.escape(sticker.strip())
    bg_uri = b64_img(bg_path) if (bg_path and bg_path.exists()) else ""

    if style == "white-cartoon":
        s1 = auto_size(title_top, 118, 7)
        s2 = auto_size(title_accent, 142, 7)
        illus = f'<img class="illus" src="{bg_uri}" />' if bg_uri else ""
        top_pos = "430px" if bg_uri else "50%"
        transform = "" if bg_uri else "transform: translateY(-50%);"
        sub_html = f'<div class="sub">{sub}</div>' if sub else ""
        return f"""
        <style>{base_css()}
        .canvas {{ background: #FFFFFF; }}
        .illus {{
          position: absolute; left: 50%; bottom: 0; transform: translateX(-50%);
          width: 820px; height: auto; pointer-events: none;
        }}
        .center {{
          position: absolute; left: 0; right: 0; top: {top_pos}; {transform}
          display: flex; flex-direction: column; align-items: center; text-align: center;
          padding: 0 56px;
        }}
        .solid {{
          font-size: {s1}px; font-weight: 900; color: #111111; line-height: 1.1;
          letter-spacing: 3px; white-space: nowrap;
        }}
        .outline {{
          font-size: {s2}px; font-weight: 900; color: #FFFFFF; line-height: 1.12;
          margin-top: 10px; letter-spacing: 2px; white-space: nowrap;
          -webkit-text-stroke: 9px #111111; paint-order: stroke fill;
          text-shadow: 0 8px 0 #111111;
        }}
        .sub {{
          margin-top: 26px; font-size: 40px; font-weight: 800; color: #222222;
          letter-spacing: 1px;
        }}
        </style>
        <div class="canvas">
          {illus}
          <div class="center">
            <div class="solid">{t1}</div>
            <div class="outline">{t2}</div>
            {sub_html}
          </div>
        </div>
        """

    if style == "cinema-sticker":
        s1 = auto_size(title_top, 118, 6)
        s2 = auto_size(title_accent, 122, 6)
        bg_css = (
            f"background: url('{bg_uri}') center/cover no-repeat;"
            if bg_uri
            else "background: radial-gradient(circle at 50% 62%, #1C3038 0%, #070C10 72%);"
        )
        stk_html = f'<div class="sticker">{stk}</div>' if stk else ""
        return f"""
        <style>{base_css()}
        .bg {{ position: absolute; inset: 0; {bg_css} }}
        .fade {{
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(6,12,16,0.52) 0%, rgba(6,12,16,0.34) 45%, rgba(6,12,16,0.08) 72%, rgba(6,12,16,0.28) 100%);
        }}
        .center {{
          position: absolute; left: 0; right: 0; top: 432px;
          display: flex; flex-direction: column; align-items: center; text-align: center;
          padding: 0 60px;
        }}
        .sticker {{
          display: inline-block; background: #FFE600; color: #111111;
          font-size: 44px; font-weight: 900; letter-spacing: 4px;
          padding: 10px 30px; border-radius: 12px; transform: rotate(-3deg);
          box-shadow: 0 10px 28px rgba(0,0,0,0.45); margin-bottom: 22px;
        }}
        .l1 {{
          font-size: {s1}px; font-weight: 900; color: #FFFFFF; line-height: 1.12;
          letter-spacing: 3px; white-space: nowrap;
          text-shadow: 0 10px 36px rgba(0,0,0,0.88), 0 2px 6px rgba(0,0,0,0.95);
        }}
        .l2 {{
          font-size: {s2}px; font-weight: 900; color: #FFFFFF; line-height: 1.12;
          margin-top: 6px; letter-spacing: 3px; white-space: nowrap;
          text-shadow: 0 10px 36px rgba(0,0,0,0.88), 0 2px 6px rgba(0,0,0,0.95);
        }}
        </style>
        <div class="canvas">
          <div class="bg"></div>
          <div class="fade"></div>
          <div class="center">
            {stk_html}
            <div class="l1">{t1}</div>
            <div class="l2">{t2}</div>
          </div>
        </div>
        """

    if style == "editorial-portrait":
        s1 = auto_size(title_top, 142, 8)
        s2 = auto_size(title_accent, 102, 7)
        bg_css = (
            f"background: url('{bg_uri}') center top/cover no-repeat;"
            if bg_uri
            else "background: linear-gradient(160deg, #1A1E24 0%, #0D0F14 100%);"
        )
        return f"""
        <style>{base_css()}
        .bg {{ position: absolute; inset: 0; {bg_css} }}
        .shade {{
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0) 42%, rgba(8,10,14,0.58) 64%, rgba(8,10,14,0.88) 100%);
        }}
        .center {{
          position: absolute; left: 0; right: 0; top: 685px;
          display: flex; flex-direction: column; align-items: center; text-align: center;
          padding: 0 56px;
        }}
        .t1 {{
          font-size: {s1}px; font-weight: 900; color: #FFD166; line-height: 1.05;
          letter-spacing: -1px; white-space: nowrap;
          text-shadow: 0 10px 36px rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.95);
        }}
        .t2 {{
          font-size: {s2}px; font-weight: 900; color: #FFFFFF; line-height: 1.15;
          margin-top: 12px; letter-spacing: 4px; white-space: nowrap;
          text-shadow: 0 10px 34px rgba(0,0,0,0.95);
        }}
        </style>
        <div class="canvas">
          <div class="bg"></div>
          <div class="shade"></div>
          <div class="center">
            <div class="t1">{t1}</div>
            <div class="t2">{t2}</div>
          </div>
        </div>
        """

    if style == "cinema-3d":
        s1 = auto_size(title_top, 136, 6)
        s2 = auto_size(title_accent, 152, 6)
        bg_css = (
            f"background: url('{bg_uri}') center/cover no-repeat; filter: brightness(0.72) contrast(1.12);"
            if bg_uri
            else "background: radial-gradient(circle at 50% 45%, #231218 0%, #08090D 72%);"
        )
        return f"""
        <style>{base_css()}
        .bg {{ position: absolute; inset: 0; {bg_css} }}
        .vignette {{
          position: absolute; inset: 0;
          background: radial-gradient(ellipse at 50% 50%, rgba(5,8,14,0.28) 0%, rgba(5,8,14,0.72) 100%);
        }}
        .center {{
          position: absolute; inset: 0;
          display: flex; flex-direction: column; align-items: center; justify-content: center;
          text-align: center; padding: 0 60px;
        }}
        .l1 {{
          font-size: {s1}px; font-weight: 900; color: #FFFFFF; line-height: 1.08;
          letter-spacing: 4px; white-space: nowrap;
          text-shadow: 0 12px 40px rgba(0,0,0,0.85), 0 2px 6px rgba(0,0,0,0.9);
        }}
        .l2 {{
          font-size: {s2}px; font-weight: 900; color: #FFD166; line-height: 1.08;
          margin-top: 10px; letter-spacing: 3px; white-space: nowrap;
          text-shadow: 0 0 36px rgba(255,196,61,0.45), 0 14px 44px rgba(0,0,0,0.92);
        }}
        </style>
        <div class="canvas">
          <div class="bg"></div>
          <div class="vignette"></div>
          <div class="center">
            <div class="l1">{t1}</div>
            <div class="l2">{t2}</div>
          </div>
        </div>
        """

    if style == "neon-dark":
        s1 = auto_size(title_top, 146, 8)
        s2 = auto_size(title_accent, 134, 7)
        sub_html = f'<div class="sub">{sub}</div>' if sub else ""
        return f"""
        <style>{base_css()}
        .canvas {{
          background: radial-gradient(circle at 50% 50%, #121B11 0%, #050708 60%, #020304 100%);
        }}
        .glow {{
          position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%);
          width: 860px; height: 420px; border-radius: 50%;
          background: radial-gradient(circle, rgba(217, 255, 42, 0.16) 0%, rgba(217, 255, 42, 0) 72%);
          filter: blur(30px);
        }}
        .center {{
          position: absolute; inset: 0;
          display: flex; flex-direction: column; align-items: center; justify-content: center;
          text-align: center; padding: 0 56px;
        }}
        .t1 {{
          font-size: {s1}px; font-weight: 900; color: #D9FF2A; line-height: 1.08;
          letter-spacing: 2px; white-space: nowrap;
          text-shadow: 0 0 32px rgba(217, 255, 42, 0.58), 0 0 80px rgba(170, 255, 0, 0.25);
        }}
        .t2 {{
          font-size: {s2}px; font-weight: 900; color: #FFFFFF; line-height: 1.14;
          margin-top: 18px; letter-spacing: 4px; white-space: nowrap;
          text-shadow: 0 10px 30px rgba(0,0,0,0.85);
        }}
        .sub {{
          margin-top: 34px; font-size: 38px; font-weight: 600; color: rgba(255,255,255,0.68);
          letter-spacing: 3px;
        }}
        </style>
        <div class="canvas">
          <div class="glow"></div>
          <div class="center">
            <div class="t1">{t1}</div>
            <div class="t2">{t2}</div>
            {sub_html}
          </div>
        </div>
        """

    if style == "soft-gradient":
        s1 = auto_size(title_top, 148, 8)
        s2 = auto_size(title_accent, 114, 7)
        sub_html = f'<div class="sub">{sub}</div>' if sub else ""
        return f"""
        <style>{base_css()}
        .canvas {{
          background: linear-gradient(155deg, #BBE4FF 0%, #D9EEFF 38%, #E6DCFF 72%, #D2B8FF 100%);
        }}
        .center {{
          position: absolute; inset: 0;
          display: flex; flex-direction: column; align-items: center; justify-content: center;
          text-align: center; padding: 0 56px;
        }}
        .t1 {{
          font-size: {s1}px; font-weight: 900; color: #111318; line-height: 1.06;
          letter-spacing: -1px; white-space: nowrap;
        }}
        .t2 {{
          font-size: {s2}px; font-weight: 900; color: #C8102E; line-height: 1.14;
          margin-top: 18px; letter-spacing: 2px; white-space: nowrap;
        }}
        .sub {{
          margin-top: 34px; font-size: 44px; font-weight: 800; color: #262A36;
          letter-spacing: 2px;
        }}
        </style>
        <div class="canvas">
          <div class="center">
            <div class="t1">{t1}</div>
            <div class="t2">{t2}</div>
            {sub_html}
          </div>
        </div>
        """

    raise ValueError(f"未知抖音风格：{style}，可选：{', '.join(STYLES.keys())}")


def render_one(
    chrome: str,
    style: str,
    title_top: str,
    title_accent: str,
    out_dir: Path,
    subtitle: str = "",
    sticker: str = "科学实锤",
    bg_path: Path | None = None,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"douyin_{style}"
    html_path = out_dir / f"{stem}.html"
    raw_png = out_dir / f"{stem}_raw.png"
    jpg_3x4 = out_dir / f"{stem}_3x4.jpg"
    png_16x9 = out_dir / f"{stem}_16x9.png"
    thumb_jpg = out_dir / f"{stem}_thumb.jpg"

    doc = f"<!doctype html><html><head><meta charset='utf-8'></head><body>{build_html(style, title_top, title_accent, subtitle, sticker, bg_path)}</body></html>"
    html_path.write_text(doc, encoding="utf-8")

    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1080,1440",
            f"--screenshot={raw_png}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    im = Image.open(raw_png).convert("RGB")
    im.save(jpg_3x4, quality=94)

    # 真实 16:9 居中裁切首帧（1080x608 -> 1920x1080）
    crop_box = (0, 416, 1080, 1024)
    im_16x9 = im.crop(crop_box).resize((1920, 1080), Image.LANCZOS)
    im_16x9.save(png_16x9)

    # 180x240 手机缩略图
    im.resize((180, 240), Image.LANCZOS).save(thumb_jpg, quality=88)
    raw_png.unlink(missing_ok=True)

    return {
        "style": style,
        "cover_3x4": str(jpg_3x4),
        "opening_16x9": str(png_16x9),
        "thumb": str(thumb_jpg),
        "html": str(html_path),
    }


def main():
    # 若启用 v5.0 新增的 --gflow / --mode / --seal / 院线书法风格，直接交由统一 v5.0 引擎处理
    v5_triggers = {"--gflow", "--mode", "--model", "--scene", "--seal", "--ref", "--upscale", "cinema-calligraphy", "cinema-triptych"}
    if any(arg in v5_triggers for arg in sys.argv[1:]):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_cover_v5
        forwarded = ["--batch", "douyin"] if "--batch" in sys.argv[1:] else []
        rest = [a for a in sys.argv[1:] if a != "--batch"]
        render_cover_v5.main(forwarded + rest)
        return

    parser = argparse.ArgumentParser(description="汇芯视频封面工坊 v4.1/v5.0 · 抖音原生爆款渲染引擎（传 --gflow 启用 Nano Banana 自动生图）")
    parser.add_argument("--list", action="store_true", help="列出全部 6 套抖音原生风格")
    parser.add_argument("--style", default="neon-dark", choices=list(STYLES.keys()), help="选择抖音风格")
    parser.add_argument("--batch", action="store_true", help="同题一键渲染全部 6 套抖音风格")
    parser.add_argument("--title-top", default="", help="主标题第一行")
    parser.add_argument("--title-accent", default="", help="主标题核心强调行")
    parser.add_argument("--sub", default="", help="可选括号/一行小标")
    parser.add_argument("--sticker", default="科学实锤", help="cinema-sticker 模式的 4 字亮黄贴纸")
    parser.add_argument("--bg", default="", help="可选底图/插画/实景摄影路径")
    parser.add_argument("--out", default="./douyin_covers", help="输出目录")
    args = parser.parse_args()

    if args.list:
        for sid, meta in STYLES.items():
            print(f"- {sid:18s} | {meta['name']} | {meta['desc']}")
        return

    total_title = (args.title_top + args.title_accent).replace(" ", "")
    if not total_title:
        print("错误：请提供 --title-top 和/或 --title-accent", file=sys.stderr)
        sys.exit(2)
    if len(total_title) > 15:
        print(f"错误：主标题总字数 {len(total_title)} 超过 15 字上限，请精简后再渲染（绝不自动截断）", file=sys.stderr)
        sys.exit(2)

    chrome = find_chrome()
    out_dir = Path(args.out).resolve()
    bg_path = Path(args.bg).resolve() if args.bg else None
    targets = list(STYLES.keys()) if args.batch else [args.style]

    results = []
    for st in targets:
        res = render_one(chrome, st, args.title_top, args.title_accent, out_dir, args.sub, args.sticker, bg_path)
        results.append(res)
        print(f"[OK] {st:18s} -> {res['cover_3x4']}")

    report = out_dir / "douyin-report.json"
    report.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"完成！共输出 {len(results)} 套（含 3:4 封面、16:9 首帧、180x240 缩略图），报告：{report}")


if __name__ == "__main__":
    main()
