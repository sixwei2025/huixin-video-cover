#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v3.1 (huixin-video-cover)
==========================================
24 套「千面千骨」平面设计短视频封面矩阵渲染引擎（4 大视觉军团 × 6 套 = 24 套）

核心突破（v3.1 彻底根治封面同质化）：
  - 废除统一居中模板！24 套风格分别拥有【完全独立的平面构图骨相、字体性格、色彩家族与实体载体】：
    IBM 1969 瑞士非对称栅格 / 包豪斯红黄蓝几何切分 / 国际橙粗野主义表格大字报 / 酸涩荧光绿 Y2K /
    满屏克莱因蓝动态叠字 / 日系竖排宋体杂志 / 经济学人红顶刊 / 3:4 博物馆上下双联画 / 复古旧报红圈号外 /
    新中式宣纸毛笔书法 / 涂黑书页荧光高光 / Blue Note 黑胶封套 / 实体锯齿门票撕口 / 牛皮纸绝密档案夹 /
    35mm 电影宽银幕黑边 / Risograph 红蓝错位套印 / 立体多层剪纸影箱 / 捅穿天花板坐标 / 极客终端 CLI /
    彭博深蓝金财经大屏 / Apple Bento 5 格魔方 / 左右斜切闪电对决 / iOS 备忘录荧光笔划重点。
  - 同时严格守住跨平台安全区铁律：所有主标题全部落在中央黄金垂直带（兼容抖音/视频号 3:4 与 B 站 16:9 居中裁切），
    每次渲染同步产出 1080×1440 竖版封面 + 1920×1080 第 0.01s 和谐虚化首帧（零死黑边）。

出品方：袁六伟 · 台州汇芯（公众号/视频号：袁六伟）｜ MIT License
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT / "references" / "presets_v3.json"
DEFAULT_PORTRAIT = ROOT / "assets" / "owner_cutout_hd.png"
BRUSH_FONT = ROOT / "assets" / "fonts" / "MaShanZheng-Regular.ttf"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]


def load_registry() -> dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def esc(text: str) -> str:
    return html.escape(text or "", quote=True)


def img_to_data_uri(path: str | Path | None) -> str:
    if not path:
        return ""
    p = Path(path)
    if not p.exists():
        return ""
    ext = p.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else ("image/webp" if ext == "webp" else "image/jpeg")
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def font_face_css() -> str:
    if BRUSH_FONT.exists():
        b64 = base64.b64encode(BRUSH_FONT.read_bytes()).decode("ascii")
        return f"""@font-face {{ font-family: "HuixinBrush"; src: url("data:font/ttf;base64,{b64}") format("truetype"); font-weight: normal; font-style: normal; }}"""
    return ""


def resolve_portrait(portrait_arg: str, allow_portrait: bool) -> str:
    if not portrait_arg or not allow_portrait:
        return ""
    s = portrait_arg.strip()
    if s.lower() in ("none", "off", "false", "no"):
        return ""
    if s.lower() == "auto":
        return img_to_data_uri(DEFAULT_PORTRAIT) if DEFAULT_PORTRAIT.exists() else ""
    p = Path(s)
    return img_to_data_uri(p) if p.exists() else ""


def auto_size(text: str, base_short: int, base_mid: int, base_long: int) -> int:
    n = len(text)
    if n <= 4:
        return base_short
    if n <= 6:
        return base_mid
    if n <= 9:
        return base_long
    return max(56, int(base_long * 0.82))


def build_cover_html(
    preset: dict[str, Any],
    title_top: str,
    title_accent: str,
    kicker: str,
    subtitle: str,
    metric: str,
    left_label: str,
    right_label: str,
    bg_uri: str,
    portrait_uri: str,
    show_style_tag: bool = False,
) -> str:
    sid = preset["id"]
    idx = preset["index"]
    t1 = esc(title_top)
    t2 = esc(title_accent)
    full_t = esc(title_top + title_accent)
    kick = esc(kicker)
    sub = esc(subtitle)
    met = esc(metric or "1000×")
    l_lbl = esc(left_label)
    r_lbl = esc(right_label)
    badge_html = (
        f'<div class="demo-badge">#{idx:02d} {esc(preset["name"])}</div>'
        if show_style_tag
        else ""
    )

    s1 = auto_size(title_top, 140, 114, 92)
    s2 = auto_size(title_accent, 152, 124, 98)

    base = f"""
    {font_face_css()}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px; height: 1440px; overflow: hidden;
      font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .c {{ position: relative; width: 1080px; height: 1440px; overflow: hidden; }}
    .demo-badge {{
      position: absolute; top: 14px; left: 50%; transform: translateX(-50%); z-index: 99;
      background: rgba(10,10,14,0.84); color: #fff; padding: 6px 18px; border-radius: 999px;
      font-size: 20px; font-weight: 800; letter-spacing: 1px; border: 1px solid rgba(255,255,255,0.28);
      white-space: nowrap;
    }}
    """

    # =========================================================================
    # SQUAD A: INTERNATIONAL MODERNISM & AVANT-GARDE GRAPHIC DESIGN (#01 - #06)
    # =========================================================================
    if sid == "sci-3d-molecular":
        bg_img = (
            f'<img src="{bg_uri}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(0.76) contrast(1.12);"/>'
            f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse 72% 48% at 50% 50%,rgba(5,6,11,.82) 0%,rgba(5,6,11,.42) 58%,rgba(5,6,11,.15) 100%);"></div>'
            if bg_uri
            else """<svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
              <defs>
                <radialGradient id="s1g" cx="76%" cy="24%" r="60%"><stop offset="0%" stop-color="#E61938" stop-opacity="0.52"/><stop offset="100%" stop-color="#05060B" stop-opacity="0"/></radialGradient>
                <radialGradient id="s1b" cx="20%" cy="80%" r="55%"><stop offset="0%" stop-color="#38BDF8" stop-opacity="0.34"/><stop offset="100%" stop-color="#05060B" stop-opacity="0"/></radialGradient>
                <linearGradient id="s1h" x1="0" y1="1" x2="1" y2="0"><stop offset="0%" stop-color="#94A3B8"/><stop offset="52%" stop-color="#FF2A4B"/><stop offset="100%" stop-color="#F3C669"/></linearGradient>
              </defs>
              <rect width="1080" height="1440" fill="#05060B"/><rect width="1080" height="1440" fill="url(#s1g)"/><rect width="1080" height="1440" fill="url(#s1b)"/>
              <path d="M 60 1390 C 260 1120, 120 920, 440 720 C 760 520, 620 290, 980 50" fill="none" stroke="url(#s1h)" stroke-width="22" stroke-linecap="round" opacity="0.72"/>
              <path d="M 180 1430 C 370 1150, 270 970, 570 760 C 870 550, 740 310, 1060 120" fill="none" stroke="#E2E8F0" stroke-width="11" opacity="0.38"/>
              <circle cx="890" cy="195" r="115" fill="none" stroke="#F3C669" stroke-width="2" stroke-dasharray="10 10" opacity="0.5"/>
            </svg>"""
        )
        css = f"""
        .c {{ background:#05060B; display:flex; align-items:center; justify-content:center; }}
        .st {{ position:relative; z-index:4; text-align:center; padding:0 48px; }}
        .k {{ display:inline-block; padding:10px 26px; border-radius:999px; background:rgba(8,10,16,.7); border:1.5px solid #FF3B5C; color:#FFD0D9; font-size:28px; font-weight:800; letter-spacing:3px; margin-bottom:26px; }}
        .h1 {{ font-size:{s1}px; font-weight:900; color:#fff; line-height:1.06; text-shadow:0 8px 34px rgba(0,0,0,.96); white-space:nowrap; }}
        .h2 {{ font-size:{s2}px; font-weight:900; color:#FF2A4B; line-height:1.04; margin-top:6px; text-shadow:0 0 44px rgba(255,42,75,.85),0 10px 36px rgba(0,0,0,.98); white-space:nowrap; }}
        .ln {{ width:460px; height:4px; margin:28px auto 22px; background:linear-gradient(90deg,transparent,#E61938,#F3C669,#E61938,transparent); }}
        .sb {{ display:inline-block; padding:12px 30px; border-radius:12px; background:rgba(6,8,14,.74); border:1px solid rgba(243,198,105,.45); color:#F8FAFC; font-size:38px; font-weight:800; white-space:nowrap; }}
        .ft {{ position:absolute; left:72px; right:72px; bottom:96px; z-index:4; display:flex; justify-content:space-between; font-size:24px; font-weight:800; color:rgba(226,232,240,.75); border-top:1px dashed rgba(255,255,255,.22); padding-top:14px; }}
        """
        body = f"""<div class="c">{bg_img}<div class="st"><div class="k">● {kick}</div><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="ln"></div><div class="sb">{sub}</div></div><div class="ft"><span>{l_lbl}</span><span style="color:#FF4D6A">{r_lbl}</span></div>{badge_html}</div>"""

    elif sid == "ibm-swiss-grid":
        # IBM 1969-1987 Paul Rand International Typographic Style: Asymmetric left-aligned pure Swiss grid + giant red block + micro metadata table!
        css = f"""
        .c {{ background:#F7F6F2; color:#0F172A; padding:72px; display:flex; flex-direction:column; justify-content:space-between; }}
        .top {{ display:grid; grid-template-columns: 1.2fr 1fr; gap:24px; border-bottom:5px solid #0F172A; padding-bottom:28px; }}
        .red-blk {{ background:#D91E2A; color:#fff; padding:26px 28px; display:flex; flex-direction:column; justify-content:space-between; min-height:220px; }}
        .red-blk .num {{ font-size:96px; font-weight:900; line-height:0.95; font-family:"Helvetica Neue","SF Pro Display",sans-serif; letter-spacing:-3px; }}
        .red-blk .cap {{ font-size:22px; font-weight:800; letter-spacing:2px; opacity:0.92; }}
        .meta-col {{ display:flex; flex-direction:column; justify-content:space-between; font-family:"SF Mono","Menlo",monospace; font-size:20px; font-weight:700; color:#334155; }}
        .meta-row {{ border-top:2px solid #0F172A; padding-top:10px; }}
        .mid {{ padding:36px 0; }}
        .k {{ font-size:26px; font-weight:900; color:#D91E2A; letter-spacing:4px; margin-bottom:18px; text-transform:uppercase; }}
        .h1 {{ font-size:{int(s1*1.04)}px; font-weight:900; color:#0A0A0A; line-height:1.03; letter-spacing:-2px; }}
        .h2 {{ font-size:{int(s2*1.06)}px; font-weight:900; color:#D91E2A; line-height:1.02; letter-spacing:-2px; margin-top:4px; }}
        .sb {{ margin-top:26px; font-size:38px; font-weight:800; color:#1E293B; border-left:10px solid #0F172A; padding-left:22px; }}
        .bot {{ border-top:5px solid #0F172A; padding-top:24px; display:grid; grid-template-columns: repeat(3,1fr); gap:18px; }}
        .cell b {{ display:block; font-size:18px; color:#D91E2A; letter-spacing:2px; margin-bottom:6px; }}
        .cell span {{ font-size:22px; font-weight:800; color:#0F172A; }}
        .stripes {{ position:absolute; right:72px; top:72px; width:44px; height:220px; background:repeating-linear-gradient(180deg,#0F172A 0 10px,transparent 10px 20px); opacity:0.15; }}
        """
        body = f"""<div class="c">
          <div class="stripes"></div>
          <div class="top">
            <div class="red-blk"><div class="cap">SWISS INDEX · 02</div><div class="num">{met}</div></div>
            <div class="meta-col">
              <div class="meta-row">GRID SYSTEM / 1969-2026</div>
              <div class="meta-row">{l_lbl}</div>
              <div class="meta-row" style="color:#D91E2A">{r_lbl}</div>
            </div>
          </div>
          <div class="mid">
            <div class="k">■ {kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="bot">
            <div class="cell"><b>AXIS X</b><span>TIMELINE</span></div>
            <div class="cell"><b>AXIS Y</b><span>BREAKTHROUGH</span></div>
            <div class="cell"><b>STATUS</b><span>VERIFIED</span></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "bauhaus-geometry":
        # Bauhaus 1923 Primary Color Giant Geometric Shapes Cutting Across Canvas
        css = f"""
        .c {{ background:#F4EFE3; color:#111; }}
        .content {{ position:relative; z-index:4; width:100%; height:100%; padding:84px 76px; display:flex; flex-direction:column; justify-content:center; }}
        .tag {{ display:inline-block; width:fit-content; background:#111; color:#F7C948; padding:10px 24px; font-size:26px; font-weight:900; letter-spacing:3px; margin-bottom:24px; }}
        .h1 {{ font-size:{int(s1*1.04)}px; font-weight:900; color:#111111; line-height:1.05; }}
        .h2 {{ font-size:{int(s2*1.08)}px; font-weight:900; color:#FFFFFF; background:#D62828; display:inline-block; width:fit-content; padding:8px 28px 14px; margin-top:14px; line-height:1.06; box-shadow:14px 14px 0 #111111; }}
        .sb {{ margin-top:34px; font-size:38px; font-weight:900; color:#003049; background:rgba(244,239,227,0.92); padding:10px 18px; width:fit-content; border:4px solid #111; }}
        .ft {{ position:absolute; left:76px; right:76px; bottom:84px; z-index:4; display:flex; justify-content:space-between; font-size:24px; font-weight:900; color:#111; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <circle cx="880" cy="240" r="340" fill="#0047AB"/>
            <polygon points="0,980 560,1440 0,1440" fill="#F7C948"/>
            <circle cx="890" cy="1190" r="190" fill="#D62828"/>
            <rect x="64" y="80" width="24" height="1280" fill="#111111"/>
            <line x1="0" y1="360" x2="1080" y2="360" stroke="#111" stroke-width="5"/>
            <line x1="0" y1="1110" x2="1080" y2="1110" stroke="#111" stroke-width="5"/>
          </svg>
          <div class="content">
            <div class="tag">BAUHAUS · {kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="ft"><span style="padding-left:30px">{l_lbl}</span><span style="background:#111;color:#fff;padding:6px 16px">{met}</span></div>
          {badge_html}
        </div>"""

    elif sid == "brutalist-bleed":
        # Neo-Brutalism: Full Safety International Orange + Heavy 6px Black Table Borders + Hazard Tape!
        css = f"""
        .c {{ background:#FF4D00; color:#0A0A0A; padding:44px; display:flex; flex-direction:column; }}
        .frame {{ flex:1; border:7px solid #0A0A0A; display:flex; flex-direction:column; justify-content:space-between; background:#FF4D00; }}
        .hazard {{ height:56px; border-bottom:7px solid #0A0A0A; background:repeating-linear-gradient(-45deg,#0A0A0A 0 22px,#FDE047 22px 44px); }}
        .row-top {{ display:flex; border-bottom:7px solid #0A0A0A; }}
        .rt-l {{ flex:1; padding:22px 28px; font-size:28px; font-weight:900; letter-spacing:2px; border-right:7px solid #0A0A0A; }}
        .rt-r {{ padding:22px 32px; background:#0A0A0A; color:#FDE047; font-size:44px; font-weight:900; font-family:"Helvetica Neue",sans-serif; }}
        .mid {{ flex:1; padding:34px 32px; display:flex; flex-direction:column; justify-content:center; }}
        .h1 {{ font-size:{int(s1*1.12)}px; font-weight:900; color:#0A0A0A; line-height:0.98; letter-spacing:-3px; }}
        .h2 {{ font-size:{int(s2*1.12)}px; font-weight:900; color:#FFFFFF; -webkit-text-stroke:4px #0A0A0A; text-shadow:10px 10px 0 #0A0A0A; line-height:1.02; margin-top:10px; }}
        .sb-bar {{ border-top:7px solid #0A0A0A; background:#FFFFFF; padding:26px 32px; font-size:40px; font-weight:900; color:#0A0A0A; text-align:center; }}
        .bot {{ border-top:7px solid #0A0A0A; background:#0A0A0A; color:#FFFFFF; padding:22px 32px; display:flex; justify-content:space-between; font-size:24px; font-weight:800; }}
        """
        body = f"""<div class="c"><div class="frame">
          <div class="hazard"></div>
          <div class="row-top"><div class="rt-l">⚠ {kick}</div><div class="rt-r">{met}</div></div>
          <div class="mid"><div class="h1">{t1}</div><div class="h2">{t2}</div></div>
          <div class="sb-bar">{sub}</div>
          <div class="bot"><span>{l_lbl}</span><span style="color:#FF4D00">{r_lbl}</span></div>
        </div>{badge_html}</div>"""

    elif sid == "acid-chrome-y2k":
        # Acid Graphics: Jet Black + Acid Lime #CCFF00 + Electric Violet + Perspective Warp Grid + Tilted Y2K Sticker
        css = f"""
        .c {{ background:#06040A; color:#CCFF00; display:flex; align-items:center; justify-content:center; }}
        .core {{ position:relative; z-index:4; width:940px; text-align:center; }}
        .sticker {{ display:inline-block; background:#CCFF00; color:#06040A; padding:10px 28px; font-size:28px; font-weight:900; border-radius:999px; transform:rotate(-3deg); box-shadow:0 0 36px rgba(204,255,0,.55); margin-bottom:28px; }}
        .h1 {{ font-size:{int(s1*1.06)}px; font-weight:900; color:#FFFFFF; line-height:1.05; letter-spacing:2px; text-shadow:6px 0 0 #A855F7, -4px 0 0 #CCFF00; }}
        .h2 {{ font-size:{int(s2*1.1)}px; font-weight:900; color:#CCFF00; line-height:1.04; margin-top:8px; text-shadow:0 0 42px rgba(204,255,0,.72); }}
        .oval {{ display:inline-block; margin-top:34px; padding:16px 40px; border:3px solid #CCFF00; border-radius:999px; background:rgba(168,85,247,0.22); color:#FFFFFF; font-size:36px; font-weight:800; }}
        .meta {{ position:absolute; left:60px; right:60px; bottom:74px; z-index:4; display:flex; justify-content:space-between; font-family:"SF Mono","Menlo",monospace; font-size:22px; color:#CCFF00; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <defs>
              <radialGradient id="ac1" cx="25%" cy="22%" r="55%"><stop offset="0%" stop-color="#A855F7" stop-opacity="0.58"/><stop offset="100%" stop-color="#06040A" stop-opacity="0"/></radialGradient>
              <radialGradient id="ac2" cx="80%" cy="78%" r="50%"><stop offset="0%" stop-color="#CCFF00" stop-opacity="0.32"/><stop offset="100%" stop-color="#06040A" stop-opacity="0"/></radialGradient>
            </defs>
            <rect width="1080" height="1440" fill="url(#ac1)"/><rect width="1080" height="1440" fill="url(#ac2)"/>
            <ellipse cx="540" cy="720" rx="490" ry="220" transform="rotate(-22 540 720)" fill="none" stroke="#CCFF00" stroke-width="2.5" opacity="0.55"/>
            <ellipse cx="540" cy="720" rx="490" ry="220" transform="rotate(22 540 720)" fill="none" stroke="#A855F7" stroke-width="2.5" opacity="0.65"/>
            <path d="M 150 240 L 175 180 L 200 240 L 260 265 L 200 290 L 175 350 L 150 290 L 90 265 Z" fill="#CCFF00"/>
            <path d="M 880 1100 L 900 1055 L 920 1100 L 965 1120 L 920 1140 L 900 1185 L 880 1140 L 835 1120 Z" fill="#A855F7"/>
          </svg>
          <div class="core">
            <div class="sticker">✦ {kick} · {met}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="oval">{sub}</div>
          </div>
          <div class="meta"><span>// {l_lbl}</span><span>{r_lbl} //</span></div>
          {badge_html}
        </div>"""

    elif sid == "klein-blue-kinetic":
        # Full-bleed International Klein Blue #002FA7 + 3-layer Kinetic Ghost Type Echoes + Bright Yellow Accent
        css = f"""
        .c {{ background:#002FA7; color:#FFFFFF; display:flex; align-items:center; justify-content:center; }}
        .ghost {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; pointer-events:none; }}
        .g-row {{ font-size:172px; font-weight:900; line-height:0.94; color:transparent; -webkit-text-stroke:2px rgba(255,255,255,0.22); white-space:nowrap; }}
        .main {{ position:relative; z-index:4; text-align:center; width:960px; }}
        .k {{ display:inline-block; border:2px solid #FFE600; color:#FFE600; padding:8px 26px; font-size:26px; font-weight:900; letter-spacing:4px; margin-bottom:26px; }}
        .h1 {{ font-size:{int(s1*1.08)}px; font-weight:900; color:#FFFFFF; line-height:1.04; }}
        .h2 {{ font-size:{int(s2*1.12)}px; font-weight:900; color:#FFE600; line-height:1.04; margin-top:8px; }}
        .sb {{ margin-top:34px; font-size:38px; font-weight:800; color:#FFFFFF; background:rgba(0,22,86,0.72); display:inline-block; padding:12px 32px; border-left:8px solid #FFE600; }}
        .ft {{ position:absolute; left:68px; right:68px; bottom:72px; z-index:4; display:flex; justify-content:space-between; font-size:24px; font-weight:800; color:rgba(255,255,255,0.8); }}
        """
        body = f"""<div class="c">
          <div class="ghost">
            <div class="g-row">{t1}{t2}</div>
            <div class="g-row" style="transform:translateX(-60px)">{t2}{t1}</div>
            <div class="g-row" style="transform:translateX(50px)">{t1}{t2}</div>
            <div class="g-row">{t2}{t1}</div>
            <div class="g-row" style="transform:translateX(-40px)">{t1}{t2}</div>
          </div>
          <div class="main">
            <div class="k">{kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="ft"><span>{l_lbl}</span><span style="color:#FFE600">{met} · {r_lbl}</span></div>
          {badge_html}
        </div>"""

    # =========================================================================
    # SQUAD B: EDITORIAL MAGAZINE & JAPANESE / LITERARY TYPOGRAPHY (#07 - #12)
    # =========================================================================
    elif sid == "neo-tokyo-vertical":
        # Neo-Tokyo Editorial: Vertical Japanese/Chinese Serif Title (writing-mode: vertical-rl) + Barcode & Issue Index!
        v_size = 112 if len(title_top + title_accent) <= 9 else 94
        css = f"""
        .c {{ background:#F6F3EC; color:#111827; padding:72px 76px; display:flex; justify-content:space-between; align-items:stretch; }}
        .left {{ width:390px; display:flex; flex-direction:column; justify-content:space-between; border-right:3px solid #111827; padding-right:42px; }}
        .vol {{ font-family:"Helvetica Neue",sans-serif; font-size:84px; font-weight:900; color:#C8102E; line-height:0.9; }}
        .vol-sub {{ font-size:22px; font-weight:800; color:#1E3A8A; letter-spacing:3px; margin-top:12px; }}
        .mid-box {{ border-top:3px solid #111827; border-bottom:3px solid #111827; padding:28px 0; }}
        .mid-box .k {{ font-size:22px; font-weight:900; color:#C8102E; letter-spacing:2px; margin-bottom:14px; }}
        .mid-box .sb {{ font-size:34px; font-weight:900; line-height:1.4; color:#111827; }}
        .barcode {{ height:88px; background:repeating-linear-gradient(90deg,#111 0 5px,transparent 5px 9px,#111 9px 11px,transparent 11px 17px,#111 17px 25px,transparent 25px 29px); margin-bottom:14px; }}
        .right {{ flex:1; display:flex; align-items:center; justify-content:center; padding-left:44px; position:relative; }}
        .vert-wrap {{ display:flex; flex-direction:row-reverse; gap:26px; align-items:center; }}
        .v-col {{ writing-mode:vertical-rl; text-orientation:upright; font-family:"Songti SC","STSong","Noto Serif SC",serif; font-weight:900; line-height:1.05; letter-spacing:10px; }}
        .v1 {{ font-size:{v_size}px; color:#111827; }}
        .v2 {{ font-size:{v_size}px; color:#C8102E; }}
        .stamp {{ position:absolute; bottom:24px; right:10px; width:86px; height:86px; border:4px solid #C8102E; border-radius:10px; color:#C8102E; display:flex; align-items:center; justify-content:center; font-size:28px; font-weight:900; transform:rotate(-8deg); }}
        """
        body = f"""<div class="c">
          <div class="left">
            <div><div class="vol">NO.07</div><div class="vol-sub">TOKYO EDITORIAL</div></div>
            <div class="mid-box"><div class="k">{kick}</div><div class="sb">{sub}</div></div>
            <div><div class="barcode"></div><div style="font-size:20px;font-weight:800;color:#475569">{l_lbl}</div><div style="font-size:22px;font-weight:900;color:#C8102E;margin-top:6px">{r_lbl}</div></div>
          </div>
          <div class="right">
            <div class="vert-wrap"><div class="v-col v1">{t1}</div><div class="v-col v2">{t2}</div></div>
            <div class="stamp">特刊</div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "economist-masthead":
        # The Economist Iconic Full-Width Red Masthead + Classic Serif Headline + Bold Red Block Metaphor
        css = f"""
        .c {{ background:#FFFFFF; color:#111827; display:flex; flex-direction:column; justify-content:space-between; }}
        .mast {{ background:#E3120B; color:#fff; padding:42px 72px 34px; display:flex; justify-content:space-between; align-items:flex-end; }}
        .mast-logo {{ font-family:"Georgia","Songti SC",serif; font-size:56px; font-weight:900; letter-spacing:2px; line-height:1; }}
        .mast-date {{ font-size:22px; font-weight:700; opacity:0.92; letter-spacing:2px; }}
        .body-wrap {{ flex:1; padding:54px 72px; display:flex; flex-direction:column; justify-content:center; }}
        .k {{ font-size:26px; font-weight:900; color:#E3120B; letter-spacing:2px; border-top:4px solid #111827; border-bottom:1.5px solid #CBD5E1; padding:12px 0; margin-bottom:28px; display:flex; justify-content:space-between; }}
        .h1 {{ font-family:"Songti SC","STSong","Noto Serif SC",serif; font-size:{int(s1*1.04)}px; font-weight:900; color:#111827; line-height:1.12; }}
        .h2 {{ font-family:"Songti SC","STSong","Noto Serif SC",serif; font-size:{int(s2*1.06)}px; font-weight:900; color:#E3120B; line-height:1.1; margin-top:4px; }}
        .sb {{ margin-top:26px; font-size:36px; font-weight:700; color:#374151; line-height:1.4; }}
        .art {{ height:310px; margin:0 72px 62px; background:#F3F4F6; border-top:6px solid #111827; position:relative; overflow:hidden; display:flex; align-items:flex-end; padding:28px 34px; justify-content:space-between; }}
        """
        body = f"""<div class="c">
          <div class="mast"><div class="mast-logo">THE BRIEFING</div><div class="mast-date">SPECIAL REPORT · {met}</div></div>
          <div class="body-wrap">
            <div class="k"><span>{kick}</span><span>COVER STORY</span></div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="art">
            <svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 936 310">
              <rect x="60" y="210" width="110" height="100" fill="#CBD5E1"/>
              <rect x="210" y="185" width="110" height="125" fill="#94A3B8"/>
              <rect x="360" y="150" width="110" height="160" fill="#64748B"/>
              <rect x="540" y="22" width="320" height="288" fill="#E3120B"/>
              <text x="700" y="195" text-anchor="middle" fill="#FFFFFF" font-size="92" font-weight="900">{met}</text>
            </svg>
            <span style="position:relative;z-index:2;font-size:22px;font-weight:800;color:#111;background:rgba(255,255,255,.88);padding:6px 14px">{l_lbl}</span>
            <span style="position:relative;z-index:2;font-size:22px;font-weight:800;color:#fff">{r_lbl}</span>
          </div>
          {badge_html}
        </div>"""

    elif sid == "vertical-diptych":
        # Twitter @Just_sharon7 3:4 Vertical 50/50 Diptych Collectible Poster
        upper_bg = (
            f'<img src="{bg_uri}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;"/>'
            if bg_uri
            else """<svg style="position:absolute;inset:0;width:1080px;height:660px;" viewBox="0 0 1080 660">
              <defs><radialGradient id="dp" cx="68%" cy="40%" r="65%"><stop offset="0%" stop-color="#E61938" stop-opacity="0.72"/><stop offset="100%" stop-color="#0B0F1A" stop-opacity="1"/></radialGradient></defs>
              <rect width="1080" height="660" fill="url(#dp)"/>
              <circle cx="540" cy="330" r="210" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
              <circle cx="540" cy="330" r="130" fill="none" stroke="#F3C669" stroke-width="3" stroke-dasharray="10 10"/>
              <path d="M 100 560 Q 480 510, 960 90" fill="none" stroke="#FF2A4B" stroke-width="10"/>
              <circle cx="960" cy="90" r="18" fill="#FFFFFF"/>
            </svg>"""
        )
        css = f"""
        .c {{ background:#FAF8F4; display:flex; flex-direction:column; }}
        .top-half {{ position:relative; height:640px; width:100%; overflow:hidden; background:#0B0F1A; }}
        .top-cap {{ position:absolute; left:60px; bottom:32px; z-index:3; background:rgba(10,12,18,.78); color:#fff; padding:10px 22px; font-size:24px; font-weight:800; letter-spacing:2px; border-left:6px solid #E61938; }}
        .bot-half {{ flex:1; padding:54px 72px 62px; display:flex; flex-direction:column; justify-content:space-between; border-top:8px solid #111827; }}
        .h1 {{ font-size:{int(s1*1.04)}px; font-weight:900; color:#111827; line-height:1.05; }}
        .h2 {{ font-size:{int(s2*1.06)}px; font-weight:900; color:#C8102E; line-height:1.05; margin-top:6px; }}
        .sb {{ font-size:36px; font-weight:800; color:#334155; margin-top:20px; }}
        .ft {{ display:flex; justify-content:space-between; padding-top:22px; border-top:2px solid #CBD5E1; font-size:24px; font-weight:800; color:#475569; }}
        """
        body = f"""<div class="c">
          <div class="top-half">{upper_bg}<div class="top-cap">DIPTYCH ARCHIVE · {kick}</div></div>
          <div class="bot-half">
            <div><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sb">{sub}</div></div>
            <div class="ft"><span>{l_lbl}</span><span style="color:#C8102E">{r_lbl}</span></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "vintage-news-extra":
        # Aged Vintage Newspaper Front Page Extra + Multi-column + Hand-drawn Red Marker Circle
        css = f"""
        .c {{ background:#EFE6D2; color:#1C1917; padding:56px 64px; display:flex; flex-direction:column; justify-content:space-between; }}
        .paper-top {{ text-align:center; border-top:8px solid #1C1917; border-bottom:4px double #1C1917; padding:18px 0; }}
        .paper-name {{ font-family:"Songti SC","STSong",serif; font-size:66px; font-weight:900; letter-spacing:14px; }}
        .paper-sub {{ display:flex; justify-content:space-between; margin-top:10px; font-size:20px; font-weight:800; color:#57534E; border-top:2px solid #1C1917; padding-top:8px; }}
        .mid {{ position:relative; text-align:center; padding:52px 16px; }}
        .h1 {{ font-family:"Songti SC","STSong",serif; font-size:{int(s1*1.04)}px; font-weight:900; color:#1C1917; line-height:1.08; }}
        .h2 {{ font-family:"Songti SC","STSong",serif; font-size:{int(s2*1.06)}px; font-weight:900; color:#C8102E; line-height:1.08; margin-top:6px; }}
        .sb {{ margin-top:24px; display:inline-block; background:#1C1917; color:#EFE6D2; padding:10px 28px; font-size:34px; font-weight:800; }}
        .cols {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:24px; border-top:4px solid #1C1917; padding-top:24px; }}
        .col {{ border-right:1.5px solid rgba(28,25,23,.25); padding-right:18px; }}
        .col:last-child {{ border-right:none; }}
        .col b {{ display:block; font-size:24px; font-weight:900; margin-bottom:8px; color:#C8102E; }}
        .col p {{ font-size:20px; line-height:1.55; color:#44403C; font-weight:600; }}
        """
        body = f"""<div class="c">
          <div class="paper-top">
            <div class="paper-name">时代观察号外</div>
            <div class="paper-sub"><span>NO. 2026-12</span><span>{kick}</span><span>特大快讯 · {met}</span></div>
          </div>
          <div class="mid">
            <svg style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none" viewBox="0 0 952 460">
              <ellipse cx="476" cy="220" rx="442" ry="188" fill="none" stroke="#C8102E" stroke-width="10" stroke-dasharray="1800 35" transform="rotate(-2 476 220)" opacity="0.82"/>
            </svg>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="cols">
            <div class="col"><b>历史基线</b><p>{l_lbl}，传统研究耗尽数十年积累才艰难爬坡。</p></div>
            <div class="col"><b>临界拐点</b><p>{r_lbl}，算力与算法直接改写历史坐标斜率。</p></div>
            <div class="col"><b>核心结论</b><p>旧周期在退潮，率先拥抱新工具的人正在换道超车。</p></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "calligraphy-scroll":
        # Neo-Chinese Xuan Paper + Real Brush Calligraphy Font (MaShanZheng) + Vermilion Seal + Ink Wash
        css = f"""
        .c {{ background:#F4EFE2; color:#1C1917; display:flex; align-items:center; justify-content:center; }}
        .wrap {{ position:relative; z-index:4; text-align:center; width:920px; }}
        .k {{ font-family:"Songti SC",serif; font-size:28px; font-weight:800; color:#78716C; letter-spacing:8px; margin-bottom:28px; }}
        .h1 {{ font-family:"HuixinBrush","Songti SC",serif; font-size:{int(s1*1.28)}px; font-weight:400; color:#1C1917; line-height:1.08; }}
        .h2 {{ font-family:"HuixinBrush","Songti SC",serif; font-size:{int(s2*1.32)}px; font-weight:400; color:#B91C1C; line-height:1.06; margin-top:6px; }}
        .seal {{ display:inline-flex; align-items:center; justify-content:center; width:74px; height:74px; border:4px solid #B91C1C; color:#B91C1C; font-family:"Songti SC",serif; font-size:26px; font-weight:900; margin:28px auto 22px; background:rgba(185,28,28,0.06); }}
        .sb {{ font-family:"Songti SC",serif; font-size:38px; font-weight:900; color:#292524; letter-spacing:3px; }}
        .ft {{ position:absolute; left:84px; right:84px; bottom:90px; z-index:4; display:flex; justify-content:space-between; font-family:"Songti SC",serif; font-size:24px; font-weight:800; color:#57534E; border-top:2px solid rgba(28,25,23,0.2); padding-top:16px; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <defs>
              <radialGradient id="ink1" cx="18%" cy="18%" r="48%"><stop offset="0%" stop-color="#1C1917" stop-opacity="0.16"/><stop offset="100%" stop-color="#F4EFE2" stop-opacity="0"/></radialGradient>
              <radialGradient id="ink2" cx="84%" cy="82%" r="46%"><stop offset="0%" stop-color="#B91C1C" stop-opacity="0.18"/><stop offset="100%" stop-color="#F4EFE2" stop-opacity="0"/></radialGradient>
            </defs>
            <rect width="1080" height="1440" fill="url(#ink1)"/><rect width="1080" height="1440" fill="url(#ink2)"/>
            <rect x="52" y="52" width="976" height="1336" fill="none" stroke="rgba(28,25,23,0.26)" stroke-width="3"/>
            <rect x="64" y="64" width="952" height="1312" fill="none" stroke="rgba(28,25,23,0.14)" stroke-width="1.5"/>
          </svg>
          <div class="wrap">
            <div class="k">〔 {kick} 〕</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="seal">破局</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="ft"><span>{l_lbl}</span><span style="color:#B91C1C">{r_lbl}</span></div>
          {badge_html}
        </div>"""

    elif sid == "blackout-poetry":
        # Twitter @ai_goge #5 Blackout Book Page: Dense paper background heavily redacted in matte black ink, glowing highlighter cutouts!
        redacted = "".join(
            f'<div style="height:34px;margin-bottom:26px;background:#09090B;width:{88 if i%3 else 74}%;border-radius:3px;transform:rotate({-0.6 if i%2 else 0.5}deg)"></div>'
            for i in range(22)
        )
        css = f"""
        .c {{ background:#E8E0CE; color:#09090B; padding:68px; position:relative; display:flex; align-items:center; justify-content:center; }}
        .ink-bg {{ position:absolute; inset:56px; z-index:1; overflow:hidden; opacity:0.93; }}
        .cutout {{ position:relative; z-index:4; width:920px; text-align:left; }}
        .hl-k {{ display:inline-block; background:#FF2A4B; color:#FFFFFF; padding:8px 22px; font-size:28px; font-weight:900; letter-spacing:2px; margin-bottom:24px; }}
        .hl-1 {{ display:inline-block; background:#FAF7F0; color:#09090B; padding:10px 28px; font-size:{int(s1*1.02)}px; font-weight:900; line-height:1.08; box-shadow:0 12px 30px rgba(0,0,0,0.45); }}
        .hl-2 {{ display:inline-block; background:#FDE047; color:#09090B; padding:10px 28px; font-size:{int(s2*1.04)}px; font-weight:900; line-height:1.08; margin-top:16px; box-shadow:0 12px 30px rgba(0,0,0,0.45); }}
        .hl-sub {{ display:inline-block; background:#FAF7F0; color:#1C1917; padding:12px 26px; font-size:34px; font-weight:900; margin-top:28px; border-left:10px solid #FF2A4B; }}
        """
        body = f"""<div class="c">
          <div class="ink-bg">{redacted}</div>
          <div class="cutout">
            <div><span class="hl-k">{kick}</span></div>
            <div><span class="hl-1">{t1}</span></div>
            <div><span class="hl-2">{t2}</span></div>
            <div><span class="hl-sub">{sub}</span></div>
          </div>
          {badge_html}
        </div>"""

    # =========================================================================
    # SQUAD C: PHYSICAL ARTIFACTS & TACTILE PRINT ART (#13 - #18)
    # =========================================================================
    elif sid == "vinyl-bluenote-sleeve":
        # Blue Note Classic Jazz Record Sleeve: Deep Emerald Green + Warm Gold + Exposed Vinyl Disc Grooves
        css = f"""
        .c {{ background:#0B3B2E; color:#FEF3C7; padding:74px; display:flex; flex-direction:column; justify-content:space-between; }}
        .disc-zone {{ position:relative; height:430px; display:flex; align-items:center; justify-content:center; }}
        .mid {{ position:relative; z-index:4; border-top:4px solid #F59E0B; padding-top:34px; }}
        .k {{ font-size:26px; font-weight:800; color:#F59E0B; letter-spacing:4px; margin-bottom:14px; }}
        .h1 {{ font-size:{int(s1*1.02)}px; font-weight:900; color:#FFFFFF; line-height:1.06; }}
        .h2 {{ font-size:{int(s2*1.06)}px; font-weight:900; color:#F59E0B; line-height:1.04; margin-top:6px; }}
        .sb {{ margin-top:26px; font-size:36px; font-weight:700; color:#D1FAE5; }}
        .ft {{ display:flex; justify-content:space-between; align-items:center; font-family:"SF Mono",monospace; font-size:22px; color:#A7F3D0; border-top:2px solid rgba(245,158,11,.45); padding-top:18px; }}
        """
        body = f"""<div class="c">
          <div class="disc-zone">
            <svg width="460" height="460" viewBox="0 0 460 460">
              <circle cx="230" cy="230" r="218" fill="#090A0D" stroke="#F59E0B" stroke-width="4"/>
              <circle cx="230" cy="230" r="185" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
              <circle cx="230" cy="230" r="150" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
              <circle cx="230" cy="230" r="118" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
              <circle cx="230" cy="230" r="82" fill="#F59E0B"/>
              <text x="230" y="216" text-anchor="middle" fill="#0B3B2E" font-size="24" font-weight="900">{met}</text>
              <circle cx="230" cy="242" r="10" fill="#0B3B2E"/>
            </svg>
          </div>
          <div class="mid">
            <div class="k">STEREO EDITION · {kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="ft"><span>SIDE A // {l_lbl}</span><span style="color:#F59E0B">{r_lbl}</span></div>
          {badge_html}
        </div>"""

    elif sid == "museum-ticket-stub":
        # Tactile Exhibition Ticket / Boarding Pass Stub with Side Notches + Perforation + Barcode
        css = f"""
        .c {{ background:#141519; padding:74px 66px; display:flex; align-items:center; justify-content:center; }}
        .ticket {{ position:relative; width:100%; height:100%; background:#FAF7F0; border-radius:30px; color:#111827; display:flex; flex-direction:column; justify-content:space-between; overflow:hidden; box-shadow:0 30px 90px rgba(0,0,0,0.65); }}
        .notch-l, .notch-r {{ position:absolute; top:970px; width:64px; height:64px; border-radius:50%; background:#141519; z-index:5; }}
        .notch-l {{ left:-32px; }} .notch-r {{ right:-32px; }}
        .t-head {{ background:#111827; color:#FAF7F0; padding:34px 48px; display:flex; justify-content:space-between; align-items:center; }}
        .t-head b {{ font-size:28px; letter-spacing:4px; color:#FF4D6A; }}
        .t-head span {{ font-family:"SF Mono",monospace; font-size:24px; }}
        .t-body {{ flex:1; padding:48px 56px; display:flex; flex-direction:column; justify-content:center; }}
        .k {{ font-size:26px; font-weight:900; color:#C8102E; letter-spacing:3px; margin-bottom:20px; }}
        .h1 {{ font-size:{int(s1*1.02)}px; font-weight:900; color:#111827; line-height:1.06; }}
        .h2 {{ font-size:{int(s2*1.06)}px; font-weight:900; color:#C8102E; line-height:1.06; margin-top:6px; }}
        .sb {{ margin-top:26px; font-size:36px; font-weight:800; color:#334155; }}
        .stub {{ height:290px; border-top:4px dashed #94A3B8; padding:36px 56px; display:flex; justify-content:space-between; align-items:center; background:#F1ECE1; }}
        .bc {{ width:320px; height:120px; background:repeating-linear-gradient(90deg,#111 0 6px,transparent 6px 11px,#111 11px 14px,transparent 14px 20px,#111 20px 28px,transparent 28px 34px); }}
        """
        body = f"""<div class="c">
          <div class="ticket">
            <div class="notch-l"></div><div class="notch-r"></div>
            <div class="t-head"><b>ADMIT ONE · FUTURE PASS</b><span>NO. 2026-001</span></div>
            <div class="t-body">
              <div class="k">● {kick}</div>
              <div class="h1">{t1}</div>
              <div class="h2">{t2}</div>
              <div class="sb">{sub}</div>
            </div>
            <div class="stub">
              <div><div style="font-size:22px;font-weight:800;color:#64748B">{l_lbl}</div><div style="font-size:30px;font-weight:900;color:#C8102E;margin-top:8px">{r_lbl}</div><div style="font-size:48px;font-weight:900;margin-top:10px">{met}</div></div>
              <div class="bc"></div>
            </div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "classified-dossier":
        # Kraft Manila Folder Tab + Bold Red TOP SECRET Stamp + Typewriter Labels
        css = f"""
        .c {{ background:#1F1D1B; padding:68px 52px 52px; display:flex; flex-direction:column; }}
        .tab {{ width:390px; height:68px; background:#D9C39E; border-radius:20px 20px 0 0; padding:18px 30px; font-family:"SF Mono",monospace; font-size:24px; font-weight:900; color:#292524; }}
        .folder {{ flex:1; background:#D9C39E; border-radius:0 24px 24px 24px; padding:56px 58px; color:#1C1917; position:relative; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 24px 60px rgba(0,0,0,0.6); }}
        .stamp {{ position:absolute; top:48px; right:48px; border:7px solid #B91C1C; color:#B91C1C; padding:10px 24px; font-size:34px; font-weight:900; letter-spacing:4px; transform:rotate(10deg); opacity:0.88; }}
        .meta {{ font-family:"SF Mono",monospace; font-size:22px; font-weight:800; color:#57534E; border-bottom:3px solid #292524; padding-bottom:18px; width:56%; }}
        .mid {{ padding:30px 0; }}
        .h1 {{ font-size:{int(s1*1.02)}px; font-weight:900; color:#1C1917; line-height:1.06; }}
        .h2 {{ font-size:{int(s2*1.06)}px; font-weight:900; color:#B91C1C; line-height:1.06; margin-top:8px; }}
        .sb {{ margin-top:26px; font-size:36px; font-weight:800; background:rgba(28,25,23,0.08); padding:14px 22px; border-left:8px solid #B91C1C; }}
        .ft {{ border-top:3px solid #292524; padding-top:20px; display:flex; justify-content:space-between; font-family:"SF Mono",monospace; font-size:22px; font-weight:800; }}
        """
        body = f"""<div class="c">
          <div class="tab">FILE #2026-BIO</div>
          <div class="folder">
            <div class="stamp">绝密档案</div>
            <div class="meta">CASE: {kick}<br/>SCALE: {met}</div>
            <div class="mid"><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sb">{sub}</div></div>
            <div class="ft"><span>{l_lbl}</span><span style="color:#B91C1C">{r_lbl}</span></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "film-35mm-letterbox":
        # Cinema 2.39:1 Letterbox Bars + 35mm Sprocket Holes + Warm Golden Subtitle Cinema Framing
        holes = "".join(f'<rect x="{28 + i*66}" y="38" width="38" height="28" rx="5" fill="rgba(255,255,255,0.22)"/>' for i in range(16))
        holes_b = "".join(f'<rect x="{28 + i*66}" y="1374" width="38" height="28" rx="5" fill="rgba(255,255,255,0.22)"/>' for i in range(16))
        still_bg = (
            f'<img src="{bg_uri}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(0.55) contrast(1.2) saturate(0.85);"/>'
            if bg_uri
            else """<div style="position:absolute;inset:0;background:radial-gradient(circle at 65% 38%, rgba(217,119,6,0.45) 0%, rgba(15,23,42,0.92) 55%, #07080C 100%);"></div>"""
        )
        css = f"""
        .c {{ background:#000000; display:flex; flex-direction:column; justify-content:center; }}
        .frame {{ position:relative; width:1080px; height:960px; overflow:hidden; display:flex; flex-direction:column; align-items:center; justify-content:center; border-top:2px solid rgba(255,255,255,0.22); border-bottom:2px solid rgba(255,255,255,0.22); }}
        .st {{ position:relative; z-index:4; text-align:center; padding:0 54px; }}
        .k {{ font-size:26px; font-weight:700; color:#F59E0B; letter-spacing:8px; margin-bottom:24px; }}
        .h1 {{ font-family:"Songti SC","STSong",serif; font-size:{int(s1*1.04)}px; font-weight:900; color:#FFFFFF; line-height:1.08; text-shadow:0 8px 34px rgba(0,0,0,0.95); }}
        .h2 {{ font-family:"Songti SC","STSong",serif; font-size:{int(s2*1.08)}px; font-weight:900; color:#F59E0B; line-height:1.08; margin-top:6px; text-shadow:0 8px 34px rgba(0,0,0,0.95); }}
        .sub {{ margin-top:34px; font-size:34px; font-weight:700; color:#FDE68A; letter-spacing:3px; text-shadow:0 4px 16px #000; }}
        .top-txt {{ position:absolute; top:112px; left:64px; right:64px; display:flex; justify-content:space-between; font-family:"SF Mono",monospace; font-size:22px; color:#9CA3AF; }}
        .bot-txt {{ position:absolute; bottom:112px; left:64px; right:64px; display:flex; justify-content:space-between; font-family:"SF Mono",monospace; font-size:22px; color:#9CA3AF; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;pointer-events:none" viewBox="0 0 1080 1440">{holes}{holes_b}</svg>
          <div class="top-txt"><span>KODAK 5219 · 35MM</span><span>REC ● 00:18:50</span></div>
          <div class="frame">{still_bg}<div class="st"><div class="k">{kick}</div><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sub">「 {sub} 」</div></div></div>
          <div class="bot-txt"><span>{l_lbl}</span><span style="color:#F59E0B">{r_lbl}</span></div>
          {badge_html}
        </div>"""

    elif sid == "risograph-overprint":
        # Risograph Fluorescent Pink-Red × Cobalt Blue Multiply Misregistration Overprint!
        css = f"""
        .c {{ background:#FAF6EE; color:#1D4ED8; display:flex; align-items:center; justify-content:center; }}
        .st {{ position:relative; z-index:4; width:920px; text-align:center; }}
        .k {{ display:inline-block; background:#1D4ED8; color:#FAF6EE; padding:10px 26px; font-size:26px; font-weight:900; letter-spacing:3px; margin-bottom:26px; transform:rotate(-1.5deg); }}
        .h1 {{ font-size:{int(s1*1.08)}px; font-weight:900; color:#1D4ED8; line-height:1.04; text-shadow:8px 8px 0 rgba(255,46,99,0.55); }}
        .h2 {{ font-size:{int(s2*1.12)}px; font-weight:900; color:#FF2E63; line-height:1.04; margin-top:8px; text-shadow:-7px 7px 0 rgba(29,78,216,0.45); }}
        .sb {{ margin-top:34px; display:inline-block; padding:12px 30px; border:4px solid #1D4ED8; background:#FAF6EE; color:#1D4ED8; font-size:36px; font-weight:900; box-shadow:10px 10px 0 #FF2E63; }}
        .ft {{ position:absolute; left:72px; right:72px; bottom:84px; z-index:4; display:flex; justify-content:space-between; font-size:24px; font-weight:900; color:#1D4ED8; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <defs><pattern id="rso" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="2.2" fill="#1D4ED8" opacity="0.16"/></pattern></defs>
            <rect width="1080" height="1440" fill="url(#rso)"/>
            <circle cx="240" cy="280" r="230" fill="#FF2E63" opacity="0.32"/>
            <circle cx="290" cy="310" r="230" fill="#1D4ED8" opacity="0.24"/>
            <rect x="650" y="960" width="360" height="360" rx="20" fill="#1D4ED8" opacity="0.26" transform="rotate(14 830 1140)"/>
            <rect x="610" y="930" width="360" height="360" rx="20" fill="#FF2E63" opacity="0.28" transform="rotate(6 790 1110)"/>
            <rect x="44" y="44" width="992" height="1352" fill="none" stroke="#1D4ED8" stroke-width="5"/>
          </svg>
          <div class="st"><div class="k">RISO PRINT · {kick}</div><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sb">{sub}</div></div>
          <div class="ft"><span>{l_lbl}</span><span style="color:#FF2E63">{r_lbl}</span></div>
          {badge_html}
        </div>"""

    elif sid == "layered-papercraft":
        # Multi-layered Hand-Cut Cardstock Shadowbox (Crimson + Navy + Cream)
        css = f"""
        .c {{ background:#FBF9F5; display:flex; align-items:center; justify-content:center; }}
        .st {{ position:relative; z-index:4; text-align:center; width:920px; }}
        .k {{ display:inline-block; padding:8px 26px; border-radius:999px; border:2.5px solid #C8102E; color:#C8102E; font-size:26px; font-weight:900; letter-spacing:2px; margin-bottom:22px; background:#fff; }}
        .h1 {{ font-size:{int(s1*1.04)}px; font-weight:900; color:#1E3A5F; line-height:1.06; }}
        .h2 {{ font-size:{int(s2*1.08)}px; font-weight:900; color:#C8102E; line-height:1.06; margin-top:6px; }}
        .sb {{ margin-top:26px; display:inline-block; padding:14px 32px; border-radius:16px; background:#1E3A5F; color:#FFFFFF; font-size:36px; font-weight:800; box-shadow:0 12px 28px rgba(30,58,95,0.28); }}
        .ft {{ position:absolute; left:72px; right:72px; bottom:74px; z-index:5; display:flex; justify-content:space-between; font-size:24px; font-weight:800; color:#FFFFFF; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <defs><filter id="pcsh"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-opacity="0.28"/></filter></defs>
            <path d="M0 0 H1080 V360 Q720 440 420 310 Q180 210 0 330 Z" fill="#1E3A5F" filter="url(#pcsh)"/>
            <path d="M0 0 H1080 V220 Q680 310 320 190 Q120 130 0 230 Z" fill="#C8102E" filter="url(#pcsh)"/>
            <path d="M0 1440 H1080 V1060 Q760 980 460 1120 Q200 1220 0 1090 Z" fill="#1E3A5F" filter="url(#pcsh)"/>
            <path d="M0 1440 H1080 V1210 Q720 1130 380 1260 Q160 1330 0 1220 Z" fill="#C8102E" filter="url(#pcsh)"/>
          </svg>
          <div class="st"><div class="k">{kick}</div><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sb">{sub}</div></div>
          <div class="ft"><span>{l_lbl}</span><span style="color:#FDE68A">{r_lbl}</span></div>
          {badge_html}
        </div>"""

    # =========================================================================
    # SQUAD D: TUTORIAL INTERACTION, DATA TERMINALS & HIGH-CTR CARRIERS (#19 - #24)
    # =========================================================================
    elif sid == "gbro-giant-desk":
        # Absorbs gbro-cover-design: Giant creator / miniature 6-monitor workstation + Top-half bold white/yellow headline + Depth overlap!
        p_img = (
            f'<img src="{portrait_uri}" style="position:absolute;left:50%;transform:translateX(-50%);top:390px;height:620px;object-fit:contain;z-index:3;filter:drop-shadow(0 18px 40px rgba(0,0,0,0.8));"/>'
            if portrait_uri
            else ""
        )
        css = f"""
        .c {{ background:#0B0E14; color:#FFFFFF; display:flex; flex-direction:column; justify-content:space-between; }}
        .top-txt {{ position:relative; z-index:2; padding:68px 46px 0; text-align:center; }}
        .h1 {{ font-size:{int(s1*1.12)}px; font-weight:900; color:#FFFFFF; line-height:1.02; text-shadow:0 10px 30px rgba(0,0,0,0.95); letter-spacing:1px; }}
        .h2 {{ display:inline-block; margin-top:12px; background:#FACC15; color:#09090B; padding:6px 30px 12px; border-radius:14px; font-size:{int(s2*1.06)}px; font-weight:900; line-height:1.04; box-shadow:0 12px 32px rgba(250,204,21,0.35); transform:rotate(-1.2deg); }}
        .desk-stage {{ position:relative; z-index:4; height:510px; margin:0 40px 36px; display:flex; flex-direction:column; justify-content:flex-end; }}
        .desk-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; background:rgba(241,245,249,0.96); padding:22px; border-radius:24px; border:4px solid #334155; box-shadow:0 24px 60px rgba(0,0,0,0.85); }}
        .mon {{ background:#0F172A; border-radius:12px; padding:14px; border:2px solid #38BDF8; color:#E2E8F0; }}
        .mon b {{ display:block; font-size:20px; color:#FACC15; margin-bottom:6px; }}
        .mon span {{ font-size:16px; color:#94A3B8; }}
        .ft-bar {{ display:flex; justify-content:space-between; margin-top:16px; padding:0 12px; font-size:22px; font-weight:800; color:#CBD5E1; }}
        """
        body = f"""<div class="c">
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,rgba(56,189,248,0.18),transparent 65%);"></div>
          <div class="top-txt"><div class="h1">{t1}</div><div class="h2">{t2}</div></div>
          {p_img}
          <div class="desk-stage">
            <div class="desk-grid">
              <div class="mon"><b>01 · 搜资料</b><span>自动全网核查</span></div>
              <div class="mon"><b>02 · 写代码</b><span>一键跑通工程</span></div>
              <div class="mon"><b>03 · 剪视频</b><span>成片自动出库</span></div>
              <div class="mon"><b>04 · 做排版</b><span>零乱码进草稿</span></div>
              <div class="mon"><b>05 · 管运营</b><span>定时自动巡检</span></div>
              <div class="mon" style="border-color:#E61938"><b>06 · {met}</b><span>{sub[:10]}</span></div>
            </div>
            <div class="ft-bar"><span>{l_lbl}</span><span style="color:#FACC15">{r_lbl}</span></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "gbro-dual-cards":
        # Absorbs gbro-cover-design: Left dark crumpled pain card vs Right bright large gain card pushed forward + Bold Yellow Banner!
        p_img = (
            f'<img src="{portrait_uri}" style="position:absolute;left:50%;transform:translateX(-50%);bottom:120px;height:680px;object-fit:contain;z-index:2;opacity:0.94;"/>'
            if portrait_uri
            else ""
        )
        css = f"""
        .c {{ background:#11131A; color:#FFFFFF; display:flex; flex-direction:column; justify-content:space-between; padding:54px 48px; }}
        .top {{ position:relative; z-index:4; text-align:center; }}
        .h1 {{ font-size:{int(s1*1.08)}px; font-weight:900; color:#FFFFFF; line-height:1.04; text-shadow:0 8px 28px #000; }}
        .h2 {{ display:inline-block; margin-top:10px; background:#E61938; color:#FFFFFF; padding:6px 28px 10px; border-radius:12px; font-size:{int(s2*1.04)}px; font-weight:900; box-shadow:0 12px 34px rgba(230,25,56,0.55); }}
        .cards {{ position:relative; z-index:5; display:flex; align-items:flex-end; justify-content:space-between; gap:24px; margin-top:auto; }}
        .c-pain {{ width:410px; background:#27272A; border:3px dashed #71717A; border-radius:20px; padding:28px; transform:rotate(-6deg) scale(0.92); color:#A1A1AA; box-shadow:0 18px 40px rgba(0,0,0,0.7); }}
        .c-pain b {{ display:inline-block; background:#3F3F46; color:#E4E4E7; padding:5px 14px; border-radius:6px; font-size:22px; margin-bottom:14px; }}
        .c-gain {{ width:510px; background:#FFFFFF; border:5px solid #FACC15; border-radius:24px; padding:34px; transform:rotate(3deg); color:#0F172A; box-shadow:0 28px 70px rgba(230,25,56,0.45); }}
        .c-gain b {{ display:inline-block; background:#FACC15; color:#09090B; padding:6px 16px; border-radius:8px; font-size:24px; font-weight:900; margin-bottom:14px; }}
        """
        body = f"""<div class="c">
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 72% 72%,rgba(230,25,56,0.32),transparent 58%);"></div>
          <div class="top"><div class="h1">{t1}</div><div class="h2">{t2}</div></div>
          {p_img}
          <div class="cards">
            <div class="c-pain"><b>❌ 传统做法</b><div style="font-size:32px;font-weight:900;color:#E4E4E7;line-height:1.3">{l_lbl}</div><div style="font-size:22px;margin-top:12px">费时费力 · 反复返工</div></div>
            <div class="c-gain"><b>✅ {met} 破局</b><div style="font-size:38px;font-weight:900;color:#C8102E;line-height:1.25">{r_lbl}</div><div style="font-size:24px;font-weight:800;color:#334155;margin-top:12px">{sub}</div></div>
          </div>
          {badge_html}
        </div>"""

    elif sid == "gbro-collage-yellow":
        # Absorbs gbro + vane: Red/Blue Ripped-Paper Collage + Yellow Warning Strip + Lightning Stickers!
        p_img = (
            f'<img src="{portrait_uri}" style="position:absolute;right:20px;bottom:0;height:660px;object-fit:contain;z-index:3;"/>'
            if portrait_uri
            else ""
        )
        css = f"""
        .c {{ background:#0B1E59; color:#FFFFFF; display:flex; flex-direction:column; justify-content:center; padding:64px; }}
        .st {{ position:relative; z-index:4; width:950px; }}
        .rip1 {{ display:inline-block; background:#FFFFFF; color:#0B1E59; padding:8px 26px; font-size:28px; font-weight:900; transform:rotate(-2deg); box-shadow:8px 8px 0 #C8102E; margin-bottom:22px; }}
        .h1 {{ font-size:{int(s1*1.08)}px; font-weight:900; color:#FFFFFF; line-height:1.05; text-shadow:6px 6px 0 #09090B; }}
        .h2 {{ display:inline-block; margin-top:12px; background:#FDE047; color:#09090B; padding:8px 30px 14px; font-size:{int(s2*1.12)}px; font-weight:900; line-height:1.04; transform:rotate(1.4deg); box-shadow:10px 10px 0 #C8102E; }}
        .sb {{ margin-top:34px; display:inline-block; background:#09090B; color:#FDE047; padding:12px 28px; font-size:34px; font-weight:900; border:3px solid #FFFFFF; }}
        .ft {{ position:absolute; left:64px; right:64px; bottom:74px; z-index:4; display:flex; justify-content:space-between; font-size:24px; font-weight:900; color:#FFFFFF; }}
        """
        body = f"""<div class="c">
          <svg style="position:absolute;inset:0;width:1080px;height:1440px;" viewBox="0 0 1080 1440">
            <polygon points="0,0 1080,0 1080,460 0,680" fill="#0F2D7A"/>
            <polygon points="0,980 1080,760 1080,1440 0,1440" fill="#B91C1C"/>
            <polygon points="910,120 960,120 935,210 985,210 900,340 925,240 875,240" fill="#FDE047"/>
          </svg>
          {p_img}
          <div class="st">
            <div class="rip1">⚡ {kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="ft"><span>{l_lbl}</span><span style="background:#FDE047;color:#09090B;padding:4px 14px">{met} · {r_lbl}</span></div>
          {badge_html}
        </div>"""

    elif sid == "terminal-hacker-cli":
        # Authentic macOS Dark Hacker Terminal Window + Matrix Green Monospace CLI Output!
        css = f"""
        .c {{ background:#030712; padding:54px; display:flex; align-items:center; justify-content:center; }}
        .win {{ width:100%; height:100%; background:#0B1120; border:3px solid #22C55E; border-radius:24px; display:flex; flex-direction:column; overflow:hidden; box-shadow:0 0 60px rgba(34,197,94,0.22); }}
        .bar {{ height:70px; background:#111827; border-bottom:2px solid rgba(34,197,94,0.35); padding:0 28px; display:flex; align-items:center; justify-content:space-between; }}
        .dots {{ display:flex; gap:14px; }}
        .d {{ width:18px; height:18px; border-radius:50%; }}
        .term {{ flex:1; padding:48px 46px; display:flex; flex-direction:column; justify-content:space-between; font-family:"SF Mono","Menlo",monospace; }}
        .cmd {{ font-size:24px; color:#22C55E; line-height:1.7; }}
        .mid {{ padding:28px 0; }}
        .h1 {{ font-family:"PingFang SC",sans-serif; font-size:{int(s1*1.04)}px; font-weight:900; color:#FFFFFF; line-height:1.08; }}
        .h2 {{ font-family:"PingFang SC",sans-serif; font-size:{int(s2*1.08)}px; font-weight:900; color:#22C55E; line-height:1.06; margin-top:6px; text-shadow:0 0 34px rgba(34,197,94,0.55); }}
        .sb {{ margin-top:26px; font-family:"PingFang SC",sans-serif; font-size:34px; font-weight:800; color:#38BDF8; background:rgba(56,189,248,0.12); padding:14px 22px; border-radius:10px; border-left:6px solid #38BDF8; }}
        .ft {{ border-top:2px dashed rgba(34,197,94,0.35); padding-top:20px; display:flex; justify-content:space-between; font-size:22px; color:#86EFAC; }}
        """
        body = f"""<div class="c"><div class="win">
          <div class="bar"><div class="dots"><span class="d" style="background:#EF4444"></span><span class="d" style="background:#F59E0B"></span><span class="d" style="background:#22C55E"></span></div><span style="color:#86EFAC;font-family:'SF Mono',monospace;font-size:20px">bash — ai-breakthrough.sh</span></div>
          <div class="term">
            <div class="cmd">$ run --topic "{kick}"<br/>&gt; status: <span style="color:#FDE047">BREAKTHROUGH DETECTED ({met})</span></div>
            <div class="mid"><div class="h1">{t1}</div><div class="h2">{t2}</div><div class="sb">&gt; {sub}</div></div>
            <div class="ft"><span>[{l_lbl}]</span><span>[{r_lbl}] █</span></div>
          </div>
        </div>{badge_html}</div>"""

    elif sid == "bento-apple-grid":
        # Authentic Apple Keynote 5-Tile Irregular Bento Grid Filling the Entire 3:4 Canvas!
        css = f"""
        .c {{ background:#050608; padding:44px; display:grid; grid-template-columns:1fr 1fr; grid-template-rows:260px 1fr 270px; gap:22px; }}
        .tile {{ background:#11131A; border:2px solid rgba(255,255,255,0.12); border-radius:30px; padding:30px 34px; display:flex; flex-direction:column; justify-content:space-between; overflow:hidden; }}
        .t-hero {{ grid-column:1 / 3; background:linear-gradient(145deg,#2B0812 0%,#10121A 65%); border:2.5px solid rgba(255,42,75,0.75); justify-content:center; align-items:center; text-align:center; }}
        .t-red {{ background:linear-gradient(135deg,#C8102E,#7F1D1D); border-color:#FF4D6A; }}
        .h1 {{ font-size:{int(s1*0.98)}px; font-weight:900; color:#FFFFFF; line-height:1.06; }}
        .h2 {{ font-size:{int(s2*1.02)}px; font-weight:900; color:#FF3B5C; line-height:1.05; margin-top:6px; }}
        .sb {{ margin-top:22px; font-size:34px; font-weight:800; color:#E2E8F0; }}
        .lbl {{ font-size:20px; font-weight:800; color:#94A3B8; letter-spacing:2px; }}
        .val {{ font-size:66px; font-weight:900; color:#FFFFFF; line-height:1; }}
        """
        body = f"""<div class="c">
          <div class="tile"><div class="lbl">HISTORICAL BASE</div><div class="val" style="color:#94A3B8;font-size:44px">{l_lbl}</div></div>
          <div class="tile t-red"><div class="lbl" style="color:#FFD0D9">ACCELERATION</div><div class="val">{met}</div></div>
          <div class="tile t-hero">
            <div style="font-size:24px;font-weight:800;color:#FF8DA1;letter-spacing:3px;margin-bottom:16px">{kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
          </div>
          <div class="tile"><div class="lbl">NEXT FRONTIER</div><div class="val" style="font-size:34px;color:#60A5FA;line-height:1.3">{r_lbl}</div></div>
          <div class="tile" style="background:#161922"><div class="lbl">TRAJECTORY</div><svg width="100%" height="130" viewBox="0 0 360 130"><path d="M10 115 L120 110 L210 95 L290 45 L345 10" fill="none" stroke="#FF2A4B" stroke-width="8" stroke-linecap="round"/><circle cx="345" cy="10" r="10" fill="#fff"/></svg></div>
          {badge_html}
        </div>"""

    else:
        # #24 apple-notes-highlighter: Viral XHS / WeChat Channels iOS Notes App + Yellow Marker Highlight + Red Pen Underline!
        p_img = (
            f'<img src="{portrait_uri}" style="position:absolute;right:24px;bottom:0;height:460px;object-fit:contain;z-index:3;"/>'
            if portrait_uri
            else ""
        )
        css = f"""
        .c {{ background:#FCFBF7; color:#1C1917; display:flex; flex-direction:column; }}
        .nav {{ height:120px; padding:0 54px; display:flex; justify-content:space-between; align-items:center; color:#D97706; font-size:32px; font-weight:700; border-bottom:2px solid #F0EAE0; }}
        .paper {{ flex:1; padding:64px 74px; background-image:linear-gradient(transparent 70px,#EFE8DC 70px,#EFE8DC 72px); background-size:100% 72px; display:flex; flex-direction:column; justify-content:center; position:relative; }}
        .date {{ font-size:26px; font-weight:700; color:#A8A29E; margin-bottom:28px; }}
        .h1 {{ font-size:{int(s1*1.02)}px; font-weight:900; color:#1C1917; line-height:1.15; }}
        .h2 {{ font-size:{int(s2*1.04)}px; font-weight:900; color:#1C1917; line-height:1.15; margin-top:10px; display:inline-block; width:fit-content; background:linear-gradient(180deg,transparent 38%,#FDE047 38%,#FDE047 92%,transparent 92%); padding:0 14px; }}
        .sb {{ margin-top:34px; font-size:38px; font-weight:800; color:#C8102E; border-bottom:5px solid #C8102E; width:fit-content; padding-bottom:6px; }}
        .bullets {{ margin-top:44px; font-size:30px; font-weight:700; color:#44403C; line-height:1.85; }}
        """
        body = f"""<div class="c">
          <div class="nav"><span>‹ 备忘录</span><span>完成</span></div>
          <div class="paper">
            <div class="date">2026年12月7日 · {kick}</div>
            <div class="h1">{t1}</div>
            <div class="h2">{t2}</div>
            <div class="sb">{sub}</div>
            <div class="bullets">☑ {l_lbl}<br/>☑ {r_lbl}</div>
            {p_img}
          </div>
          {badge_html}
        </div>"""

    return f"<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'/><style>{base}{css}</style></head><body>{body}</body></html>"


def make_16x9_opening(im_3x4: Image.Image, out_path: Path) -> None:
    bg = ImageOps.fit(im_3x4, (1920, 1080), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    bg = bg.filter(ImageFilter.GaussianBlur(radius=46))
    bg = ImageEnhance.Brightness(bg).enhance(0.68)
    center_card = im_3x4.resize((810, 1080), Image.Resampling.LANCZOS)
    x0 = (1920 - 810) // 2
    shadow = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", (842, 1080), (0, 0, 0, 130)), (x0 - 16, 0))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=22))
    canvas = Image.alpha_composite(bg.convert("RGBA"), shadow).convert("RGB")
    canvas.paste(center_card, (x0, 0))
    canvas.save(out_path)


def make_contact_sheet(images: list[tuple[str, Path]], out_path: Path, cols: int = 3) -> None:
    if not images:
        return
    cell_w, cell_h = 540, 720
    pad = 24
    rows = math.ceil(len(images) / cols)
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), (12, 13, 18))
    for idx, (_label, img_path) in enumerate(images):
        r, c = divmod(idx, cols)
        im = Image.open(img_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(im, (pad + c * (cell_w + pad), pad + r * (cell_h + pad)))
    sheet.save(out_path, quality=92)


def render_batch(presets: list[dict[str, Any]], out_dir: Path, args: argparse.Namespace) -> list[tuple[str, Path, Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    bg_uri = img_to_data_uri(args.bg)
    total_chars = len((args.title_top + args.title_accent).replace(" ", ""))
    if total_chars > 15:
        print(f"⚠️ 提示：封面主标题共 {total_chars} 字（建议 ≤15 字）", file=sys.stderr)

    exe = next((c for c in CHROME_CANDIDATES if Path(c).exists()), None)
    results: list[tuple[str, Path, Path]] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
        for preset in presets:
            sid = preset["id"]
            portrait_uri = resolve_portrait(args.portrait, preset.get("allow_portrait", False))
            doc = build_cover_html(
                preset=preset,
                title_top=args.title_top,
                title_accent=args.title_accent,
                kicker=args.kicker,
                subtitle=args.subtitle,
                metric=args.metric,
                left_label=args.left_label,
                right_label=args.right_label,
                bg_uri=bg_uri,
                portrait_uri=portrait_uri,
                show_style_tag=getattr(args, "show_style_tag", False),
            )
            tmp_html = out_dir / f"._{sid}.html"
            png_3x4 = out_dir / f"{preset['index']:02d}_{sid}_3x4.png"
            jpg_3x4 = out_dir / f"{preset['index']:02d}_{sid}_3x4.jpg"
            png_16x9 = out_dir / f"{preset['index']:02d}_{sid}_16x9_opening.png"
            tmp_html.write_text(doc, encoding="utf-8")
            try:
                page.goto(tmp_html.as_uri(), wait_until="load")
                page.evaluate("() => document.fonts.ready")
                page.screenshot(path=str(png_3x4))
            finally:
                if tmp_html.exists():
                    tmp_html.unlink()

            im = Image.open(png_3x4).convert("RGB")
            im.save(jpg_3x4, quality=94)
            make_16x9_opening(im, png_16x9)
            png_3x4.unlink(missing_ok=True)
            results.append((sid, jpg_3x4, png_16x9))
            print(f"OK [#{preset['index']:02d} {sid}] -> {jpg_3x4.name}")
        browser.close()

    if len(results) >= 2:
        cols = 6 if len(results) >= 12 else 3
        grid_path = out_dir / f"grid_{len(results)}.jpg"
        make_contact_sheet([(sid, jpg) for sid, jpg, _ in results], grid_path, cols=cols)
        print(f"GRID -> {grid_path}")
    return results


def match_by_content(content: str, all_presets: list[dict[str, Any]], allow_portrait: bool) -> list[dict[str, Any]]:
    """Smart content router: scores 24 styles against video content keywords & portrait boundary."""
    text = (content or "").lower()
    keyword_rules = [
        (["教程", "workbuddy", "实操", "操作", "电脑", "skill", "插件", "工具", "部署", "cli", "代码", "自动化", "工作台", "对比"],
         ["gbro-giant-desk", "gbro-dual-cards", "gbro-collage-yellow", "terminal-hacker-cli", "bento-apple-grid", "apple-notes-highlighter"]),
        (["生命", "蛋白", "医学", "科学", "ai", "算力", "大模型", "芯片", "量子", "120岁", "突破"],
         ["sci-3d-molecular", "ibm-swiss-grid", "acid-chrome-y2k", "bento-apple-grid", "klein-blue-kinetic", "economist-masthead"]),
        (["经济", "商战", "金融", "营收", "赚钱", "变现", "财报", "公司", "裁员", "下行", "市场"],
         ["economist-masthead", "ibm-swiss-grid", "brutalist-bleed", "classified-dossier", "vintage-news-extra", "vertical-diptych"]),
        (["人物", "传记", "故事", "历史", "深扒", "揭秘", "真相", "内幕", "档案"],
         ["film-35mm-letterbox", "classified-dossier", "vintage-news-extra", "vinyl-bluenote-sleeve", "vertical-diptych", "neo-tokyo-vertical"]),
        (["心理", "哲学", "认知", "思维", "读书", "文学", "成长", "焦虑", "灵魂", "人文"],
         ["neo-tokyo-vertical", "calligraphy-scroll", "blackout-poetry", "layered-papercraft", "risograph-overprint", "bauhaus-geometry"]),
    ]
    by_id = {p["id"]: p for p in all_presets}
    chosen: list[dict[str, Any]] = []
    for kws, ids in keyword_rules:
        if any(k in text for k in kws):
            for sid in ids:
                if sid in by_id and by_id[sid] not in chosen:
                    chosen.append(by_id[sid])
    if not allow_portrait:
        chosen = [p for p in chosen if not p.get("allow_portrait")] + [p for p in chosen if p.get("allow_portrait")]
    for p in all_presets:
        if len(chosen) >= 6:
            break
        if p not in chosen:
            chosen.append(p)
    return chosen[:6]


def main() -> None:
    reg = load_registry()
    all_presets: list[dict[str, Any]] = reg["presets"]
    by_id = {p["id"]: p for p in all_presets}

    parser = argparse.ArgumentParser(description="汇芯视频封面工坊 v3.2 · 24 套千面千骨平面设计封面引擎")
    parser.add_argument("--list", action="store_true", help="列出全部 24 套独立平面设计风格")
    parser.add_argument("--prompt", default="", help="输出指定风格 ID 的电影级 AI 无字底图 Prompt")
    parser.add_argument("--topic", default="AI breakthroughs in life sciences", help="配合 --prompt 使用的选题")
    parser.add_argument("--style", default="", help="渲染单套风格 ID")
    parser.add_argument("--squad", choices=["A", "B", "C", "D"], default="", help="一键渲染某军团 6 套风格")
    parser.add_argument("--track", default="", help="按赛道匹配 6 套风格")
    parser.add_argument("--content", default="", help="传入视频标题或内容摘要，自动智能调配最匹配的 6 套风格")
    parser.add_argument("--batch", type=int, default=0, help="跨军团均匀抽取 N 套对比")
    parser.add_argument("--render-all-24", action="store_true", help="一键渲染全部 24 套 + 24 宫格对比墙")
    parser.add_argument("--title-top", default="AI会帮你")
    parser.add_argument("--title-accent", default="活到120岁")
    parser.add_argument("--kicker", default="1971—2026 生命科学核爆")
    parser.add_argument("--subtitle", default="1年干完生命科学50年1000倍")
    parser.add_argument("--metric", default="1000×")
    parser.add_argument("--left-label", default="1971–2020 · 17万蛋白")
    parser.add_argument("--right-label", default="2021–2026 · 2亿+ 编写生命")
    parser.add_argument("--bg", default="", help="可选外部 AI 视觉大片底图路径")
    parser.add_argument("--portrait", default="", help="可选本人去背头像路径（默认留空防张冠李戴）")
    parser.add_argument("--show-style-tag", action="store_true", help="在右上角显示风格编号与名称（用于对比画廊墙）")
    parser.add_argument("--out", default="./covers_v3_out")
    args = parser.parse_args()

    if args.list:
        print(f"汇芯视频封面工坊 v{reg['version']} · 24 套千面千骨平面设计矩阵：\n")
        for sq_code, sq_info in reg["squads"].items():
            print(f"【军团 {sq_code} · {sq_info['name']}】适用：{' / '.join(sq_info['tracks'])}")
            for p in [x for x in all_presets if x["squad"] == sq_code]:
                print(f"  #{p['index']:02d}  {p['id']:<25} {p['name']:<12} — {p['inspiration']}")
            print()
        return

    if args.prompt:
        if args.prompt not in by_id:
            raise SystemExit(f"❌ 未知风格 ID: {args.prompt}")
        p = by_id[args.prompt]
        print(f"【#{p['index']:02d} {p['name']} ({p['id']}) · AI 无字底图 Prompt】\n")
        print(p["bg_prompt_template"].format(topic=args.topic))
        return

    targets: list[dict[str, Any]] = []
    if args.render_all_24:
        targets = all_presets
    elif args.style:
        if args.style not in by_id:
            raise SystemExit(f"❌ 未知风格 ID: {args.style}")
        targets = [by_id[args.style]]
    elif args.squad:
        targets = [p for p in all_presets if p["squad"] == args.squad]
    elif args.content:
        targets = match_by_content(args.content, all_presets, allow_portrait=bool(args.portrait and args.portrait.lower() not in ("none", "off", "false", "no")))
    elif args.track:
        matched = [p for p in all_presets if any(args.track in t or t in args.track for t in p["tracks"])]
        targets = (matched + [p for p in all_presets if p not in matched])[:6]
    elif args.batch > 0:
        order = [0, 6, 12, 18, 1, 7, 13, 19, 2, 8, 14, 20, 3, 9, 15, 21, 4, 10, 16, 22, 5, 11, 17, 23]
        targets = [all_presets[i] for i in order[: min(args.batch, len(all_presets))]]
    else:
        targets = [by_id["sci-3d-molecular"]]

    render_batch(targets, Path(args.out).resolve(), args)


if __name__ == "__main__":
    main()
