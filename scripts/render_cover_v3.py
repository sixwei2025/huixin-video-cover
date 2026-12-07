#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v3.0 (huixin-video-cover)
==========================================
24 套强可视化短视频封面矩阵渲染引擎（4 大视觉军团 × 6 套 = 24 套）
融合 Twitter/X 高赞封面系统、国际期刊/纪录片美学与 GitHub 代码渲染范式。

核心能力：
  1. 双画幅同步直出：每套风格同时生成 3:4 竖版独立封面 (1080×1440) + 16:9 第 0.01s 首帧 (1920×1080，中央 810×1080 安全区 + 左右和谐虚化延展，零死黑边)。
  2. 彻底告别裸大字报：支持传入 --bg <AI大图/实拍图/截图> 自动叠加电影级暗角压暗与风格化框架；即使不传 --bg，全部 24 套也内置高精程序化可视化底图引擎。
  3. 居中安全区铁律：所有封面文案水平+垂直居中排布，同时兼容抖音/视频号 3:4 卡片与 B 站 16:9 横屏居中裁切。
  4. 真人头像边界守门：外部故事/热点/科普默认零头像；仅本人出镜赛道显式传 --portrait 时渲染去背全彩人像。
  5. 高速批量出图：复用单浏览器实例，支持 --batch 6 / --squad A / --render-all-24 并自动拼出高清对比画廊墙。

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

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT / "references" / "presets_v3.json"
DEFAULT_PORTRAIT = ROOT / "assets" / "owner_cutout_hd.png"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Users/yuanliuwei/.cache/hypit/html-rasterizer/chrome/chrome-headless-shell/mac_arm-152.0.7928.2/chrome-headless-shell-mac-arm64/chrome-headless-shell",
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


def resolve_portrait(portrait_arg: str, allow_portrait: bool) -> str:
    """Enforce portrait boundary rule: never inject portrait unless explicitly requested AND allowed."""
    if not portrait_arg or not allow_portrait:
        return ""
    s = portrait_arg.strip()
    if s.lower() in ("none", "off", "false", "no"):
        return ""
    if s.lower() == "auto":
        return img_to_data_uri(DEFAULT_PORTRAIT) if DEFAULT_PORTRAIT.exists() else ""
    p = Path(s)
    return img_to_data_uri(p) if p.exists() else ""


def _procedural_svg_stage(style_id: str, accent: str, secondary: str, theme: str) -> str:
    """Rich procedural SVG visual backdrop for each of the 24 presets so NO cover ever looks bare."""
    if style_id == "sci-3d-molecular":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440" preserveAspectRatio="xMidYMid slice">
          <defs>
            <radialGradient id="g1" cx="72%" cy="28%" r="60%">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
              <stop offset="55%" stop-color="#4C0818" stop-opacity="0.18"/>
              <stop offset="100%" stop-color="#05060B" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="g2" cx="22%" cy="78%" r="55%">
              <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.28"/>
              <stop offset="100%" stop-color="#05060B" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="helix" x1="0" y1="1" x2="1" y2="0">
              <stop offset="0%" stop-color="#94A3B8" stop-opacity="0.8"/>
              <stop offset="55%" stop-color="{accent}" stop-opacity="0.95"/>
              <stop offset="100%" stop-color="{secondary}" stop-opacity="1"/>
            </linearGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#g1)"/>
          <rect width="1080" height="1440" fill="url(#g2)"/>
          <!-- Intertwined glowing DNA double helix ribbons -->
          <path d="M 80 1380 C 260 1120, 140 940, 420 740 C 700 540, 620 340, 960 60" fill="none" stroke="url(#helix)" stroke-width="18" stroke-linecap="round" opacity="0.58"/>
          <path d="M 190 1420 C 370 1140, 290 980, 560 760 C 830 540, 740 310, 1040 120" fill="none" stroke="#E2E8F0" stroke-width="10" stroke-linecap="round" opacity="0.34"/>
          <g stroke="rgba(255,255,255,0.22)" stroke-width="4">
            <line x1="165" y1="1260" x2="265" y2="1285"/><line x1="255" y1="1120" x2="355" y2="1150"/>
            <line x1="330" y1="960" x2="435" y2="995"/><line x1="650" y1="490" x2="755" y2="520"/>
            <line x1="765" y1="330" x2="875" y2="365"/><line x1="885" y1="190" x2="985" y2="225"/>
          </g>
          <circle cx="885" cy="190" r="95" fill="none" stroke="{secondary}" stroke-width="2" stroke-dasharray="8 10" opacity="0.45"/>
          <circle cx="220" cy="1190" r="130" fill="none" stroke="#93C5FD" stroke-width="1.5" stroke-dasharray="6 8" opacity="0.35"/>
        </svg>"""

    if style_id == "data-shatter-axis":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="beam" x1="0" y1="1" x2="0" y2="0">
              <stop offset="0%" stop-color="#C8102E" stop-opacity="0.3"/>
              <stop offset="50%" stop-color="{accent}" stop-opacity="1"/>
              <stop offset="100%" stop-color="{secondary}" stop-opacity="1"/>
            </linearGradient>
            <linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.42"/>
              <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <line x1="100" y1="1120" x2="980" y2="1120" stroke="rgba(255,255,255,0.28)" stroke-width="3"/>
          <line x1="100" y1="200" x2="100" y2="1120" stroke="rgba(255,255,255,0.22)" stroke-width="3"/>
          <path d="M 730 1120 L 730 1102 C 780 1096, 820 920, 860 90 L 980 90 L 980 1120 Z" fill="url(#area)"/>
          <path d="M 100 1118 C 340 1116, 540 1112, 730 1102" fill="none" stroke="#CBD5E1" stroke-width="5"/>
          <path d="M 730 1102 C 785 1094, 822 900, 860 70" fill="none" stroke="url(#beam)" stroke-width="11" stroke-linecap="round"/>
          <circle cx="860" cy="115" r="34" fill="{accent}" opacity="0.32"/>
          <circle cx="860" cy="115" r="12" fill="#FFFFFF"/>
        </svg>"""

    if style_id == "bloomberg-terminal":
        bars = "".join(
            f'<rect x="{95 + i*48}" y="{980 - int((math.sin(i*0.65)+1.3)*140) - i*18}" width="22" height="{int(70 + (i%4)*38)}" rx="3" fill="{accent if i>12 else "#38BDF8"}" opacity="{0.22 + (i/25)*0.45:.2f}"/>'
            for i in range(19)
        )
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <radialGradient id="bgb" cx="65%" cy="30%" r="70%">
              <stop offset="0%" stop-color="#1E3A8A" stop-opacity="0.55"/>
              <stop offset="100%" stop-color="#050B18" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#bgb)"/>
          {bars}
          <path d="M 80 1140 L 240 1060 L 380 1095 L 540 940 L 700 970 L 860 740 L 1010 420" fill="none" stroke="{accent}" stroke-width="6" opacity="0.82"/>
          <circle cx="1010" cy="420" r="16" fill="{accent}"/>
        </svg>"""

    if style_id == "blueprint-3d-xray":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <pattern id="cad" width="48" height="48" patternUnits="userSpaceOnUse">
              <path d="M 48 0 L 0 0 0 48" fill="none" stroke="rgba(56,189,248,0.16)" stroke-width="1"/>
            </pattern>
          </defs>
          <rect width="1080" height="1440" fill="url(#cad)"/>
          <g fill="none" stroke="{accent}" opacity="0.36">
            <circle cx="540" cy="720" r="390" stroke-width="2" stroke-dasharray="12 10"/>
            <circle cx="540" cy="720" r="280" stroke-width="1.5"/>
            <polygon points="540,210 920,430 920,1010 540,1230 160,1010 160,430" stroke-width="2"/>
            <line x1="160" y1="430" x2="920" y2="1010" stroke-width="1" stroke-dasharray="6 8"/>
            <line x1="920" y1="430" x2="160" y2="1010" stroke-width="1" stroke-dasharray="6 8"/>
          </g>
          <rect x="76" y="76" width="928" height="1288" fill="none" stroke="rgba(56,189,248,0.45)" stroke-width="2"/>
        </svg>"""

    if style_id == "bento-ui-matrix":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="b1" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.28"/>
              <stop offset="100%" stop-color="#0F172A" stop-opacity="0.1"/>
            </linearGradient>
          </defs>
          <rect x="72" y="100" width="440" height="280" rx="28" fill="rgba(255,255,255,0.04)" stroke="rgba(255,255,255,0.14)" stroke-width="2"/>
          <rect x="540" y="100" width="468" height="280" rx="28" fill="url(#b1)" stroke="rgba(255,42,75,0.45)" stroke-width="2"/>
          <rect x="72" y="1060" width="580" height="270" rx="28" fill="rgba(56,189,248,0.06)" stroke="rgba(56,189,248,0.28)" stroke-width="2"/>
          <rect x="680" y="1060" width="328" height="270" rx="28" fill="rgba(255,255,255,0.04)" stroke="rgba(255,255,255,0.14)" stroke-width="2"/>
          <path d="M 110 1240 L 210 1200 L 310 1215 L 430 1135 L 590 1100" fill="none" stroke="{secondary}" stroke-width="5" opacity="0.7"/>
          <circle cx="844" cy="1195" r="72" fill="none" stroke="{accent}" stroke-width="10" stroke-dasharray="310 150" opacity="0.7"/>
        </svg>"""

    if style_id == "cyber-hardware-spotlight":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="cone" x1="0.5" y1="0" x2="0.5" y2="1">
              <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.28"/>
              <stop offset="45%" stop-color="{accent}" stop-opacity="0.16"/>
              <stop offset="100%" stop-color="#05060A" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <polygon points="360,0 720,0 1020,1220 60,1220" fill="url(#cone)"/>
          <ellipse cx="540" cy="1180" rx="420" ry="56" fill="{accent}" opacity="0.22"/>
          <rect x="330" y="960" width="420" height="200" rx="24" fill="rgba(20,24,36,0.9)" stroke="rgba(255,255,255,0.28)" stroke-width="2"/>
          <rect x="366" y="996" width="348" height="128" rx="14" fill="rgba(255,59,92,0.14)" stroke="{accent}" stroke-width="1.5"/>
        </svg>"""

    if style_id == "johnny-harris-intel":
        contours = "".join(
            f'<ellipse cx="540" cy="720" rx="{190+i*95}" ry="{130+i*70}" transform="rotate({-18+i*5} 540 720)" fill="none" stroke="rgba(250,204,21,{0.16 - i*0.02:.2f})" stroke-width="1.8"/>'
            for i in range(6)
        )
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          {contours}
          <path d="M 140 1160 L 340 940 L 660 880 L 890 310" fill="none" stroke="{accent}" stroke-width="5" stroke-dasharray="14 10"/>
          <circle cx="140" cy="1160" r="14" fill="{accent}"/>
          <circle cx="340" cy="940" r="11" fill="{secondary}"/>
          <circle cx="890" cy="310" r="20" fill="none" stroke="{accent}" stroke-width="4"/>
          <circle cx="890" cy="310" r="8" fill="#FFFFFF"/>
          <path d="M 850 310 L 930 310 M 890 270 L 890 350" stroke="{accent}" stroke-width="2.5"/>
        </svg>"""

    if style_id == "desk-evidence-flatlay":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <rect x="64" y="96" width="540" height="680" rx="12" transform="rotate(-6 334 436)" fill="#29211B" stroke="rgba(217,119,6,0.35)" stroke-width="2"/>
          <rect x="490" y="640" width="520" height="640" rx="12" transform="rotate(5 750 960)" fill="#231D18" stroke="rgba(255,255,255,0.14)" stroke-width="2"/>
          <circle cx="835" cy="240" r="76" fill="{accent}" opacity="0.86"/>
          <circle cx="835" cy="240" r="60" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="3" stroke-dasharray="8 6"/>
          <line x1="120" y1="1240" x2="960" y2="1240" stroke="rgba(217,119,6,0.45)" stroke-width="2"/>
        </svg>"""

    if style_id == "vintage-newspaper-cut":
        cols = "".join(
            f'<line x1="{96 + c*310}" y1="160" x2="{96 + c*310}" y2="1320" stroke="rgba(28,25,23,0.12)" stroke-width="2"/>'
            for c in range(4)
        )
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          {cols}
          <rect x="76" y="100" width="928" height="12" fill="#1C1917"/>
          <rect x="76" y="122" width="928" height="3" fill="#1C1917"/>
          <rect x="76" y="1310" width="928" height="6" fill="#1C1917"/>
          <ellipse cx="540" cy="720" rx="445" ry="260" fill="none" stroke="{accent}" stroke-width="9" stroke-dasharray="1600 40" transform="rotate(-3 540 720)" opacity="0.82"/>
        </svg>"""

    if style_id == "film-35mm-noir":
        holes_l = "".join(f'<rect x="26" y="{42 + i*86}" width="34" height="50" rx="6" fill="rgba(255,255,255,0.16)"/>' for i in range(16))
        holes_r = "".join(f'<rect x="1020" y="{42 + i*86}" width="34" height="50" rx="6" fill="rgba(255,255,255,0.16)"/>' for i in range(16))
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <radialGradient id="noir" cx="76%" cy="24%" r="65%">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.46"/>
              <stop offset="100%" stop-color="#08080A" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#noir)"/>
          {holes_l}{holes_r}
          <rect x="82" y="64" width="916" height="1312" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
        </svg>"""

    if style_id == "economist-metaphor":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <rect x="0" y="0" width="1080" height="44" fill="{accent}"/>
          <rect x="84" y="100" width="220" height="90" fill="{accent}"/>
          <polygon points="540,180 940,1180 140,1180" fill="none" stroke="rgba(17,24,39,0.12)" stroke-width="5"/>
          <polygon points="540,260 760,720 320,720" fill="{accent}" opacity="0.12"/>
          <rect x="84" y="1280" width="912" height="6" fill="#111827"/>
        </svg>"""

    if style_id == "biography-archive-split":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <line x1="120" y1="180" x2="120" y2="1260" stroke="{secondary}" stroke-width="3" opacity="0.55"/>
          <circle cx="120" cy="300" r="10" fill="{secondary}"/>
          <circle cx="120" cy="720" r="14" fill="{accent}"/>
          <circle cx="120" cy="1140" r="10" fill="{secondary}"/>
          <rect x="170" y="120" width="830" height="1200" fill="none" stroke="rgba(212,175,55,0.25)" stroke-width="2"/>
        </svg>"""

    if style_id == "studio-3d-diorama":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="iso1" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
              <stop offset="100%" stop-color="#1E1B4B" stop-opacity="0.2"/>
            </linearGradient>
          </defs>
          <polygon points="540,160 950,390 540,620 130,390" fill="url(#iso1)" stroke="rgba(255,255,255,0.18)" stroke-width="2"/>
          <polygon points="130,390 540,620 540,1260 130,1030" fill="rgba(56,189,248,0.08)" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
          <polygon points="950,390 540,620 540,1260 950,1030" fill="rgba(255,77,106,0.1)" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
        </svg>"""

    if style_id == "layered-papercraft":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <filter id="ps"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-opacity="0.24"/></filter>
          </defs>
          <path d="M 0 0 L 1080 0 L 1080 340 Q 720 420, 420 290 Q 180 190, 0 310 Z" fill="#1E3A5F" filter="url(#ps)"/>
          <path d="M 0 0 L 1080 0 L 1080 210 Q 680 300, 320 180 Q 120 120, 0 220 Z" fill="{accent}" filter="url(#ps)"/>
          <path d="M 0 1440 L 1080 1440 L 1080 1060 Q 760 980, 460 1120 Q 200 1220, 0 1090 Z" fill="#1E3A5F" filter="url(#ps)"/>
          <path d="M 0 1440 L 1080 1440 L 1080 1210 Q 720 1130, 380 1260 Q 160 1330, 0 1220 Z" fill="{accent}" filter="url(#ps)"/>
        </svg>"""

    if style_id == "risograph-print":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
              <circle cx="4" cy="4" r="2.2" fill="{secondary}" opacity="0.16"/>
            </pattern>
          </defs>
          <rect width="1080" height="1440" fill="url(#dots)"/>
          <circle cx="240" cy="270" r="210" fill="{accent}" opacity="0.22"/>
          <circle cx="265" cy="285" r="210" fill="{secondary}" opacity="0.16"/>
          <circle cx="840" cy="1160" r="250" fill="{secondary}" opacity="0.2"/>
          <circle cx="815" cy="1140" r="250" fill="{accent}" opacity="0.22"/>
        </svg>"""

    if style_id == "woodcut-philosophy":
        rays = "".join(
            f'<line x1="540" y1="720" x2="{540 + int(900*math.cos(a))}" y2="{720 + int(900*math.sin(a))}" stroke="rgba(255,255,255,0.12)" stroke-width="2.5"/>'
            for a in [i * math.pi / 24 for i in range(48)]
        )
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          {rays}
          <circle cx="540" cy="270" r="110" fill="{accent}"/>
          <circle cx="540" cy="720" r="460" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="4" stroke-dasharray="18 12"/>
        </svg>"""

    if style_id == "watercolor-brush-art":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <radialGradient id="wc1" cx="78%" cy="22%" r="48%">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.26"/>
              <stop offset="100%" stop-color="#FAF6EE" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="wc2" cx="22%" cy="80%" r="52%">
              <stop offset="0%" stop-color="#334155" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#FAF6EE" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#wc1)"/>
          <rect width="1080" height="1440" fill="url(#wc2)"/>
          <path d="M 90 1160 Q 480 1080, 990 1200" fill="none" stroke="{accent}" stroke-width="26" stroke-linecap="round" opacity="0.22"/>
        </svg>"""

    if style_id == "classical-statue-pop":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="popg" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#312E81" stop-opacity="0.8"/>
              <stop offset="60%" stop-color="#1E1B4B" stop-opacity="0.9"/>
              <stop offset="100%" stop-color="#7F1D1D" stop-opacity="0.85"/>
            </linearGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#popg)"/>
          <circle cx="540" cy="720" r="390" fill="none" stroke="{secondary}" stroke-width="8" opacity="0.45"/>
          <rect x="110" y="640" width="860" height="160" fill="{accent}" opacity="0.22" transform="rotate(-6 540 720)"/>
        </svg>"""

    if style_id == "ui-spotlight-macro":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <g transform="rotate(-5 540 720)">
            <rect x="60" y="130" width="960" height="1160" rx="26" fill="#0F172A" stroke="rgba(255,255,255,0.16)" stroke-width="3"/>
            <circle cx="115" cy="182" r="10" fill="#EF4444"/><circle cx="150" cy="182" r="10" fill="#F59E0B"/><circle cx="185" cy="182" r="10" fill="#22C55E"/>
            <rect x="105" y="240" width="870" height="160" rx="14" fill="rgba(255,255,255,0.05)"/>
            <rect x="105" y="435" width="415" height="310" rx="14" fill="rgba(230,25,56,0.12)" stroke="{accent}" stroke-width="4"/>
            <rect x="550" y="435" width="425" height="310" rx="14" fill="rgba(255,255,255,0.04)"/>
            <rect x="105" y="780" width="870" height="440" rx="14" fill="rgba(255,255,255,0.03)"/>
          </g>
        </svg>"""

    if style_id == "before-after-clash":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <polygon points="0,0 590,0 470,1440 0,1440" fill="#181C24"/>
          <polygon points="590,0 1080,0 1080,1440 470,1440" fill="#2A0812"/>
          <line x1="590" y1="0" x2="470" y2="1440" stroke="{accent}" stroke-width="10"/>
          <line x1="590" y1="0" x2="470" y2="1440" stroke="#FFFFFF" stroke-width="3" opacity="0.8"/>
        </svg>"""

    if style_id == "editorial-magazine-ip":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <radialGradient id="mag" cx="50%" cy="42%" r="62%">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.46"/>
              <stop offset="100%" stop-color="#0A0A0D" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#mag)"/>
          <rect x="54" y="54" width="972" height="1332" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
          <text x="540" y="210" text-anchor="middle" fill="rgba(255,255,255,0.12)" font-size="140" font-weight="900" letter-spacing="18">SPECIAL</text>
        </svg>"""

    if style_id == "still-life-warm":
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          <defs>
            <linearGradient id="sl" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#F7F1E5"/>
              <stop offset="100%" stop-color="#E7D8C3"/>
            </linearGradient>
          </defs>
          <rect width="1080" height="1440" fill="url(#sl)"/>
          <polygon points="0,0 440,0 180,1440 0,1440" fill="rgba(120,53,15,0.06)"/>
          <circle cx="880" cy="240" r="190" fill="rgba(255,255,255,0.45)"/>
          <rect x="76" y="76" width="928" height="1288" rx="28" fill="none" stroke="rgba(120,53,15,0.18)" stroke-width="2.5"/>
        </svg>"""

    if style_id == "blackout-book-page":
        lines = "".join(
            f'<rect x="92" y="{115 + i*66}" width="{760 if i%3 else 620}" height="24" rx="4" fill="rgba(255,255,255,0.08)"/>'
            for i in range(19)
        )
        return f"""
        <svg class="stage-svg" viewBox="0 0 1080 1440">
          {lines}
          <rect x="110" y="555" width="860" height="128" rx="10" fill="{secondary}" opacity="0.28"/>
          <rect x="140" y="720" width="800" height="128" rx="10" fill="{accent}" opacity="0.18"/>
        </svg>"""

    # Default #24: swiss-typographic-poster
    return f"""
    <svg class="stage-svg" viewBox="0 0 1080 1440">
      <polygon points="0,1040 1080,460 1080,620 0,1200" fill="{accent}" opacity="0.22"/>
      <line x1="90" y1="0" x2="90" y2="1440" stroke="rgba(255,255,255,0.1)" stroke-width="2"/>
      <line x1="990" y1="0" x2="990" y2="1440" stroke="rgba(255,255,255,0.1)" stroke-width="2"/>
      <rect x="90" y="96" width="160" height="14" fill="{accent}"/>
    </svg>"""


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
    theme = preset["theme"]
    accent = preset["accent"]
    secondary = preset["secondary"]
    is_dark = theme == "dark"

    bg_color = "#06070B" if is_dark else ("#F5EFE4" if sid in ("vintage-newspaper-cut", "watercolor-brush-art", "still-life-warm") else "#F8F7F4")
    fg_main = "#FFFFFF" if is_dark else "#111827"
    fg_sub = "#F1F5F9" if is_dark else "#334155"
    pill_bg = "rgba(10,12,18,0.72)" if is_dark else "rgba(255,255,255,0.88)"
    sub_bg = "rgba(8,10,16,0.76)" if is_dark else "rgba(255,255,255,0.9)"
    shadow_main = (
        "0 4px 20px rgba(0,0,0,0.96), 0 14px 48px rgba(0,0,0,0.92)"
        if is_dark
        else "0 4px 18px rgba(255,255,255,0.75)"
    )

    # Smart typography sizing based on character length (guarantees zero overflow & crisp mobile readability)
    len1 = len(title_top)
    len2 = len(title_accent)
    size1 = 136 if len1 <= 5 else (112 if len1 <= 7 else (92 if len1 <= 9 else 78))
    size2 = 148 if len2 <= 5 else (122 if len2 <= 7 else (98 if len2 <= 9 else 82))

    # Background layer: external AI / real visual image OR rich procedural SVG stage
    if bg_uri:
        scrim = (
            "radial-gradient(ellipse 72% 48% at 50% 50%, rgba(5,6,11,0.80) 0%, rgba(5,6,11,0.44) 58%, rgba(5,6,11,0.20) 100%)"
            if is_dark
            else "radial-gradient(ellipse 74% 48% at 50% 50%, rgba(250,247,240,0.84) 0%, rgba(250,247,240,0.48) 60%, rgba(250,247,240,0.18) 100%)"
        )
        bg_layer = f"""
        <img class="bg-photo" src="{bg_uri}" />
        <div class="bg-scrim" style="background:{scrim};"></div>
        """
    else:
        bg_layer = _procedural_svg_stage(sid, accent, secondary, theme)

    portrait_layer = (
        f'<img class="portrait-cutout" src="{portrait_uri}" />'
        if portrait_uri and preset.get("allow_portrait")
        else ""
    )

    grid_stroke = "rgba(255,255,255,0.055)" if is_dark else "rgba(17,24,39,0.06)"
    is_red_edges = sid == "layered-papercraft"
    bracket_l = "rgba(255,255,255,0.52)" if (is_dark or is_red_edges) else "rgba(17,24,39,0.32)"
    meta_c = "rgba(255,255,255,0.88)" if is_red_edges else ("rgba(226,232,240,0.68)" if is_dark else "rgba(51,65,85,0.75)")
    bottom_right_c = "#FDE68A" if is_red_edges else accent
    bottom_border = "rgba(255,255,255,0.3)" if (is_dark or is_red_edges) else "rgba(17,24,39,0.2)"
    style_tag_top = "146px" if sid == "vintage-newspaper-cut" else ("208px" if sid == "economist-metaphor" else ("126px" if sid == "swiss-typographic-poster" else "104px"))

    # Optional Before/After badges on clash style
    clash_extra = ""
    if sid == "before-after-clash":
        clash_extra = f"""
        <div class="clash-badges">
          <span class="cb-l">{esc(left_label or "传统耗时")}</span>
          <span class="cb-r">{esc(right_label or "AI 破局")}</span>
        </div>"""

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1440px; overflow: hidden;
    background: {bg_color};
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative; width: 1080px; height: 1440px; overflow: hidden;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
  }}
  .bg-photo {{
    position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
    filter: {"brightness(0.74) contrast(1.12)" if is_dark else "brightness(0.96) saturate(0.88)"};
  }}
  .bg-scrim {{ position: absolute; inset: 0; z-index: 1; }}
  .stage-svg {{ position: absolute; inset: 0; width: 1080px; height: 1440px; z-index: 1; }}
  .micro-grid {{ position: absolute; inset: 0; width: 1080px; height: 1440px; z-index: 2; pointer-events: none; }}
  .portrait-cutout {{
    position: absolute; bottom: 0; right: 20px; height: 760px; width: auto; object-fit: contain;
    z-index: 3; opacity: 0.92;
    -webkit-mask-image: linear-gradient(to top, transparent 0%, black 14%, black 100%);
    mask-image: linear-gradient(to top, transparent 0%, black 14%, black 100%);
  }}
  .frame-hud {{
    position: absolute; inset: 0; z-index: 4; pointer-events: none;
  }}
  .center-stack {{
    position: relative; z-index: 5;
    width: 960px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center;
    padding: 0 20px;
  }}
  .kicker-pill {{
    display: inline-flex; align-items: center; gap: 12px;
    padding: 10px 28px; border-radius: 999px;
    background: {pill_bg};
    border: 2px solid {accent};
    color: {fg_main if is_dark else accent};
    font-size: 30px; font-weight: 800; letter-spacing: 3px;
    margin-bottom: 26px;
    box-shadow: 0 10px 30px rgba(0,0,0,{"0.5" if is_dark else "0.1"});
    white-space: nowrap;
  }}
  .dot {{
    width: 12px; height: 12px; border-radius: 50%;
    background: {accent};
    box-shadow: 0 0 14px {accent};
  }}
  .t-top {{
    font-size: {size1}px; font-weight: 900; line-height: 1.08;
    color: {fg_main}; letter-spacing: 2px;
    text-shadow: {shadow_main};
    white-space: nowrap;
  }}
  .t-accent {{
    font-size: {size2}px; font-weight: 900; line-height: 1.06;
    margin-top: 8px;
    color: {accent}; letter-spacing: 2px;
    text-shadow: {"0 0 42px " + accent + "99, 0 10px 34px rgba(0,0,0,0.95)" if is_dark else "0 4px 18px rgba(200,16,46,0.18)"};
    white-space: nowrap;
  }}
  .divider {{
    width: 480px; height: 4px; margin: 28px 0 24px;
    background: linear-gradient(90deg, transparent 0%, {accent} 22%, {secondary} 50%, {accent} 78%, transparent 100%);
  }}
  .sub-strip {{
    padding: 12px 32px; border-radius: 14px;
    background: {sub_bg};
    border: 1.5px solid {"rgba(255,255,255,0.22)" if is_dark else "rgba(17,24,39,0.18)"};
    color: {fg_sub};
    font-size: 40px; font-weight: 800; letter-spacing: 2px;
    box-shadow: 0 12px 32px rgba(0,0,0,{"0.55" if is_dark else "0.08"});
    white-space: nowrap;
  }}
  .metric-badge {{
    position: absolute; top: 96px; right: 78px; z-index: 6;
    padding: 8px 22px; border-radius: 10px;
    background: {accent}; color: #FFFFFF;
    font-size: 28px; font-weight: 900; letter-spacing: 2px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.35);
  }}
  .style-tag {{
    position: absolute; top: {style_tag_top}; left: 78px; z-index: 6;
    font-size: 23px; font-weight: 800; letter-spacing: 2px;
    color: {meta_c};
  }}
  .bottom-telemetry {{
    position: absolute; left: 78px; right: 78px; bottom: 108px; z-index: 6;
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 14px;
    border-top: 1.5px dashed {bottom_border};
    font-size: 26px; font-weight: 800;
  }}
  .clash-badges {{
    display: flex; gap: 28px; margin-bottom: 20px;
  }}
  .cb-l {{
    padding: 6px 20px; border-radius: 8px; background: rgba(148,163,184,0.22);
    color: #CBD5E1; font-size: 26px; font-weight: 800;
  }}
  .cb-r {{
    padding: 6px 20px; border-radius: 8px; background: rgba(230,25,56,0.35);
    color: #FFFFFF; font-size: 26px; font-weight: 900; border: 1px solid {accent};
  }}
</style>
</head>
<body>
  <div class="canvas">
    {bg_layer}
    <svg class="micro-grid" viewBox="0 0 1080 1440">
      <defs>
        <pattern id="mg" width="64" height="64" patternUnits="userSpaceOnUse">
          <path d="M 64 0 L 0 0 0 64" fill="none" stroke="{grid_stroke}" stroke-width="1"/>
        </pattern>
      </defs>
      <rect width="1080" height="1440" fill="url(#mg)"/>
    </svg>
    {portrait_layer}
    <svg class="frame-hud" viewBox="0 0 1080 1440">
      <path d="M 64 116 L 64 64 L 116 64" fill="none" stroke="{bracket_l}" stroke-width="3"/>
      <path d="M 1016 116 L 1016 64 L 964 64" fill="none" stroke="{accent}" stroke-width="3"/>
      <path d="M 64 1324 L 64 1376 L 116 1376" fill="none" stroke="{bracket_l}" stroke-width="3"/>
      <path d="M 1016 1324 L 1016 1376 L 964 1376" fill="none" stroke="{secondary}" stroke-width="3"/>
    </svg>

    {f'<div class="style-tag">#{preset["index"]:02d} · {esc(preset["squad"])} / {esc(preset["name"])}</div>' if show_style_tag else ''}
    {f'<div class="metric-badge">{esc(metric)}</div>' if metric else ''}

    <div class="center-stack">
      {clash_extra}
      <div class="kicker-pill"><span class="dot"></span>{esc(kicker)}</div>
      <div class="t-top">{esc(title_top)}</div>
      <div class="t-accent">{esc(title_accent)}</div>
      <div class="divider"></div>
      <div class="sub-strip">{esc(subtitle)}</div>
    </div>

    <div class="bottom-telemetry">
      <span style="color:{meta_c};">{esc(left_label)}</span>
      <span style="color:{bottom_right_c};">{esc(right_label)}</span>
    </div>
  </div>
</body>
</html>"""


def make_16x9_opening(im_3x4: Image.Image, out_path: Path) -> None:
    """Embed 3:4 cover in central 810x1080 safe zone with harmonious ambient blurred wings (zero dead black bars)."""
    bg = ImageOps.fit(im_3x4, (1920, 1080), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    bg = bg.filter(ImageFilter.GaussianBlur(radius=46))
    bg = ImageEnhance.Brightness(bg).enhance(0.68)

    center_card = im_3x4.resize((810, 1080), Image.Resampling.LANCZOS)
    x0 = (1920 - 810) // 2

    shadow = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    shadow_box = Image.new("RGBA", (842, 1080), (0, 0, 0, 130))
    shadow.paste(shadow_box, (x0 - 16, 0))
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
    W = cols * cell_w + (cols + 1) * pad
    H = rows * cell_h + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (10, 11, 16))
    for idx, (_label, img_path) in enumerate(images):
        r, c = divmod(idx, cols)
        im = Image.open(img_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(im, (pad + c * (cell_w + pad), pad + r * (cell_h + pad)))
    sheet.save(out_path, quality=92)


def render_batch(
    presets: list[dict[str, Any]],
    out_dir: Path,
    args: argparse.Namespace,
) -> list[tuple[str, Path, Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    bg_uri = img_to_data_uri(args.bg)

    # Check 15-char headline guideline (warn only, never truncate user's explicit title)
    total_chars = len((args.title_top + args.title_accent).replace(" ", ""))
    if total_chars > 15:
        print(f"⚠️ 提示：封面主标题共 {total_chars} 字（建议 ≤15 字以获得最强手机端视觉张力）", file=sys.stderr)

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
            print(f"OK [#{preset['index']:02d} {sid}] -> {jpg_3x4.name} | {png_16x9.name}")
        browser.close()

    if len(results) >= 2:
        cols = 6 if len(results) >= 12 else 3
        grid_path = out_dir / f"grid_{len(results)}.jpg"
        make_contact_sheet([(sid, jpg) for sid, jpg, _ in results], grid_path, cols=cols)
        print(f"GRID -> {grid_path}")
    return results


def main() -> None:
    reg = load_registry()
    all_presets: list[dict[str, Any]] = reg["presets"]
    by_id = {p["id"]: p for p in all_presets}

    parser = argparse.ArgumentParser(description="汇芯视频封面工坊 v3.0 · 24 套强可视化双画幅封面矩阵渲染器")
    parser.add_argument("--list", action="store_true", help="列出全部 24 套封面风格矩阵")
    parser.add_argument("--prompt", default="", help="输出指定风格 ID 的电影级 AI 无字底图 Prompt")
    parser.add_argument("--topic", default="AI breakthroughs in life sciences", help="配合 --prompt 使用的选题描述")
    parser.add_argument("--style", default="", help="指定渲染单个风格 ID（如 sci-3d-molecular）")
    parser.add_argument("--squad", choices=["A", "B", "C", "D"], default="", help="一键渲染某一视觉军团的全部 6 套风格")
    parser.add_argument("--track", default="", help="按视频赛道自动挑选最匹配的 6 套风格（如 AI热点/软件教程/心理科普/人物传记）")
    parser.add_argument("--batch", type=int, default=0, help="从 4 大军团均匀抽取 N 套风格批量渲染对比（推荐 6）")
    parser.add_argument("--render-all-24", action="store_true", help="一键渲染全部 24 套风格 + 24 宫格总览画廊墙")
    parser.add_argument("--title-top", default="AI会帮你")
    parser.add_argument("--title-accent", default="活到120岁")
    parser.add_argument("--kicker", default="1971 — 2026 生命科学核爆")
    parser.add_argument("--subtitle", default="1年干完生命科学50年1000倍")
    parser.add_argument("--metric", default="1000×")
    parser.add_argument("--left-label", default="1971–2020 · 17万蛋白")
    parser.add_argument("--right-label", default="2021–2026 · 2亿+ / 编写生命")
    parser.add_argument("--bg", default="", help="可选外部 AI 生成的无字可视化底图或真实截图路径")
    parser.add_argument("--portrait", default="", help="可选真人去背头像路径（仅本人实操/IP 允许；默认留空防张冠李戴）")
    parser.add_argument("--show-style-tag", action="store_true", help="在左上角显示风格编号与名称（制作展示画廊墙时开启，正式封面默认隐藏）")
    parser.add_argument("--out", default="./covers_v3_out", help="输出目录")
    args = parser.parse_args()

    if args.list:
        print(f"汇芯视频封面工坊 v{reg['version']} · 共 {len(all_presets)} 套强可视化封面矩阵：\n")
        for sq_code, sq_info in reg["squads"].items():
            print(f"【军团 {sq_code} · {sq_info['name']}】适用：{' / '.join(sq_info['tracks'])}")
            for p in [x for x in all_presets if x["squad"] == sq_code]:
                flag = "支持本人人像" if p["allow_portrait"] else "纯可视化无头像"
                print(f"  #{p['index']:02d}  {p['id']:<26} {p['name']:<12} ({flag}) — {p['inspiration']}")
            print()
        return

    if args.prompt:
        if args.prompt not in by_id:
            raise SystemExit(f"❌ 未知风格 ID: {args.prompt}，请运行 --list 查看全部 24 套")
        p = by_id[args.prompt]
        print(f"【#{p['index']:02d} {p['name']} ({p['id']}) · AI 无字可视化底图 Prompt】\n")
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
    elif args.track:
        matched = [p for p in all_presets if any(args.track in t or t in args.track for t in p["tracks"])]
        targets = (matched + [p for p in all_presets if p not in matched])[:6]
    elif args.batch > 0:
        # Evenly sample across squads A, B, C, D
        order = [0, 6, 12, 18, 1, 7, 13, 19, 2, 8, 14, 20, 3, 9, 15, 21, 4, 10, 16, 22, 5, 11, 17, 23]
        targets = [all_presets[i] for i in order[: min(args.batch, len(all_presets))]]
    else:
        targets = [by_id["sci-3d-molecular"]]

    render_batch(targets, Path(args.out), args)


if __name__ == "__main__":
    main()
