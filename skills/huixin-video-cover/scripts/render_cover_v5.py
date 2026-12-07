#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v5.0 · Google Flow (gflow / Nano Banana) 双模式统一渲染引擎
=============================================================================
两大生图模式：
  1. hybrid (默认混合引擎)：gflow 调用 Nano Banana 2.1 / Pro 生成 3:4 定制无字底图 / 手绘插画 /
                           电影剧照 / 工作室实景摄影，再由本地 Chrome 引擎精准叠加居中中文大字
                           （零崩字 + 严守 ≤15 字 + 实测 16:9 居中安全区）。
  2. direct (原生海报直出)：由 Nano Banana Pro / 2.1 一步生成图文光影原生融合的 3:4 电影/抖音海报，
                           再统一产出 1080x1440 封面、1920x1080 居中裁切首帧、缩略图与选图画廊。

14 套全场景视觉矩阵：
  [A] 抖音原生与院线大片（8 套主力，零网页卡片味）
      - cinema-calligraphy : 院线电影书法海报（35mm 实景光影 + MaShanZheng 毛笔书法 + 朱砂红印章）
      - cinema-triptych    : 院线三联画幅海报（3 张互补电影分镜横拼 + 中央毛笔书法 + 朱砂印章）
      - cinema-sticker     : 抖音 10万+ 科技科普（电影写实/3D 大片 + 亮黄 4 字斜贴纸 + 无框白字）
      - white-cartoon      : 抖音 30.7万赞 AI 教程（纯白底实心/空心双层粗字 + 底部手绘小人）
      - cinema-3d          : 暗黑 3D 视觉奇观（满画幅大片 + 白金居中巨字）
      - editorial-portrait : 实景人物摄影流（i2i 真实工作室融图 + 胸前无框暖金/白字，仅限本人 IP）
      - neon-dark          : 抖音 4.3万赞暴力黑底（纯黑暗夜微光 + 荧光黄绿发光巨字）
      - soft-gradient      : 抖音 4.9万赞清新渐变（天蓝紫柔渐变 + 粗黑/汇芯红强调，零素材极速）
  [B] v4.0 六类内容平面设计（6 套完整保留）
      - sculpture / editorial / swiss / ink / signal / contrast

出品方：袁六伟 · 台州汇芯（公众号/视频号：袁六伟）｜ MIT License
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import os
import shutil
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps
import re
import subprocess

try:
    from playwright.sync_api import sync_playwright  # type: ignore
except ImportError:
    sync_playwright = None  # 自动降级为系统 Chrome Headless 零依赖后端

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gflow_bridge as gf  # noqa: E402
import render_cover_v4 as v4  # noqa: E402

ROOT = SCRIPT_DIR.parent
FONT_DIR = ROOT / "assets" / "fonts"

SANS = '"HuixinSans","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif'
SERIF = '"HuixinSerif","Songti SC","Noto Serif CJK SC",serif'
CALLIGRAPHY = '"HuixinCalligraphy","HuixinSerif","Kaiti SC",serif'

DOUYIN_CINEMA_STYLES: dict[str, dict[str, str]] = {
    "cinema-calligraphy": {
        "name": "院线书法海报",
        "track": "年度纪录、人文深扒、历史战争、品牌大片",
        "desc": "电影级 35mm 光影底图 + 马善政毛笔书法主标题 + 朱砂红印章 + 精致眉标",
        "gflow_hint": "强烈推荐 --gflow（自动生成 35mm 院线级光影剧照）",
    },
    "cinema-triptych": {
        "name": "院线三联画幅",
        "track": "年度复盘、宏大叙事、多维故事、商业专题",
        "desc": "3 张电影宽银幕分镜纵向三拼 + 中央毛笔书法与朱砂印章（天然居中 16:9）",
        "gflow_hint": "强烈推荐 --gflow（自动生成 3 张互补叙事分镜剧照）",
    },
    "cinema-sticker": {
        "name": "大片亮黄贴纸",
        "track": "科技科普、生命科学、热点调查、高点击泛人群",
        "desc": "对标抖音 10万+：电影写实/3D 概念大片 + 4 字高对比亮黄斜贴纸 + 无框白字",
        "gflow_hint": "推荐 --gflow（自动生成强视觉隐喻电影大片）",
    },
    "white-cartoon": {
        "name": "白底双层手绘",
        "track": "AI 教程、WorkBuddy 实操、干货合集、工具拆解",
        "desc": "对标抖音 30.7万赞：纯白底 60% 留白 + 实心/描边空心双层粗字 + 底部手绘小人",
        "gflow_hint": "推荐 --gflow（自动生成纯白底 62% 留白抖音风手绘小人）",
    },
    "cinema-3d": {
        "name": "暗黑3D白金字",
        "track": "硬核科技、AI 前沿、未来商业、视觉奇观",
        "desc": "满画幅暗黑 3D 视觉奇观 + 居中纯白/暖金超大字",
        "gflow_hint": "推荐 --gflow（自动生成暗黑 3D 雕塑/太空/未来场景）",
    },
    "editorial-portrait": {
        "name": "实景人物摄影",
        "track": "博主本人教程、个人 IP 口播、第一人称复盘（须本人授权照）",
        "desc": "完整工作室实景人物融图（零贴纸抠图感）+ 胸前中下部无框暖金/纯白大字",
        "gflow_hint": "配合 --gflow --ref <本人照片> 使用 i2i 真实光影融图",
    },
    "neon-dark": {
        "name": "暗夜荧光巨字",
        "track": "重磅干货、深夜复盘、工具清单、零素材极速出图",
        "desc": "对标抖音 4.3万赞：深黑暗夜微光 + 荧光黄绿发光巨字 + 极简小标",
        "gflow_hint": "零素材可离线直出，也可配合 --gflow 生成暗调背景",
    },
    "soft-gradient": {
        "name": "清新柔渐变",
        "track": "系列教程、效率工具、极速出图",
        "desc": "对标抖音 4.9万赞：天蓝雾紫柔渐变 + 极粗黑体与汇芯红强调",
        "gflow_hint": "零素材极速离线直出",
    },
}

DESIGN_STYLES: dict[str, dict[str, str]] = {
    sid: {
        "name": name,
        "track": track,
        "desc": f"v4.0 平面设计引擎：{track}",
        "gflow_hint": "支持 --gflow 生成对应美学风格的无字底图，亦可离线直出",
    }
    for sid, (name, track) in v4.STYLES.items()
}

ALL_STYLES: dict[str, dict[str, str]] = {**DOUYIN_CINEMA_STYLES, **DESIGN_STYLES}

BATCH_GROUPS = {
    "douyin": ["cinema-calligraphy", "cinema-sticker", "white-cartoon", "cinema-3d", "neon-dark", "soft-gradient"],
    "cinema": ["cinema-calligraphy", "cinema-triptych", "cinema-sticker", "cinema-3d"],
    "design": list(DESIGN_STYLES.keys()),
    "6": ["cinema-calligraphy", "cinema-sticker", "white-cartoon", "cinema-3d", "neon-dark", "soft-gradient"],
}


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def img_data_uri(path: Path) -> str:
    if not path.is_file():
        raise ValueError(f"素材不存在：{path}")
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ("webp" if ext == "webp" else "png")
    return f"data:image/{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def copy_fonts_to_out(out_dir: Path) -> None:
    assets_dir = out_dir / ".assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    for fn in [
        "NotoSansSC-700.ttf",
        "NotoSerifSC-Bold.otf",
        "MaShanZheng-Regular.ttf",
        "OFL-NotoSansSC.txt",
        "OFL-NotoSerifSC.txt",
        "OFL-MaShanZheng.txt",
    ]:
        src = FONT_DIR / fn
        if src.exists():
            shutil.copy2(src, assets_dir / fn)


def portable_font_css() -> str:
    rules = []
    font_map = [
        ("HuixinSans", "NotoSansSC-700.ttf", "truetype"),
        ("HuixinSerif", "NotoSerifSC-Bold.otf", "opentype"),
        ("HuixinCalligraphy", "MaShanZheng-Regular.ttf", "truetype"),
    ]
    for family, fn, fmt in font_map:
        if (FONT_DIR / fn).exists():
            rules.append(
                f"@font-face{{font-family:'{family}';src:url('.assets/{fn}') format('{fmt}');font-weight:100 900;font-style:normal;}}"
            )
    return "\n".join(rules)


def select_style(text: str, track: str = "", has_ref: bool = False) -> str:
    """按内容赛道与标题关键词智能匹配默认风格（显式 track 优先）。"""
    if has_ref and any(w in f"{track} {text}".lower() for w in ["教程", "口播", "复盘", "本人", "ip", "workbuddy"]):
        return "editorial-portrait"

    rules = [
        ("cinema-triptych", ["三联", "多维", "合集", "全景", "时代"]),
        ("cinema-calligraphy", ["年度", "纪录", "人文", "历史", "战争", "赤壁", "烟火", "中国", "哲学", "手温", "星火"]),
        ("white-cartoon", ["workbuddy", "保姆级", "教程", "学会", "实操", "工作流", "自动化", "技能"]),
        ("cinema-sticker", ["120岁", "科学", "医学", "细胞", "隧道", "真相", "深扒", "揭秘", "热点", "科普"]),
        ("contrast", ["对比", "测评", "横评", "前后", "vs", "选哪个"]),
        ("editorial", ["商业", "一人公司", "破局", "客户", "品牌", "生意", "老板"]),
        ("signal", ["心理", "认知", "偏差", "幸存者", "焦虑", "注意力"]),
        ("cinema-3d", ["ai", "模型", "未来", "芯片", "宇宙", "火箭", "生命", "科技"]),
    ]
    for source in (track.lower(), text.lower()):
        for sid, words in rules:
            if any(w in source for w in words):
                return sid
    return "cinema-calligraphy"


def validate_copy(title_top: str, title_accent: str, subtitle: str = "") -> None:
    if not title_top.strip() and not title_accent.strip():
        raise ValueError("标题不能为空，请至少提供 --title-top 或 --title-accent")
    total_chars = len("".join((title_top + title_accent + subtitle).split()))
    if total_chars > 15:
        raise ValueError(
            f"封面核心文案合计 {total_chars} 字，超过 15 字硬上限；请精简文案，系统绝不自动截字。"
        )


def auto_size(text: str, base: int, max_chars: int = 6) -> int:
    n = len(text.strip())
    if n <= max_chars:
        return base
    scale = max(0.54, max_chars / max(n, 1))
    return int(base * scale)


def build_douyin_cinema_html(
    style: str,
    title_top: str,
    title_accent: str,
    subtitle: str = "",
    sticker: str = "科学实锤",
    seal: str = "",
    bg_paths: list[Path] | None = None,
) -> str:
    t1 = esc(title_top.strip())
    t2 = esc(title_accent.strip())
    sub = esc(subtitle.strip())
    stk = esc(sticker.strip())
    seal_txt = esc(seal.strip())
    paths = [p for p in (bg_paths or []) if p and p.is_file()]
    bg_uri = img_data_uri(paths[0]) if paths else ""

    base = f"""
    {portable_font_css()}
    *{{box-sizing:border-box;margin:0;padding:0}}
    html,body{{width:1080px;height:1440px;overflow:hidden;font-family:{SANS};-webkit-font-smoothing:antialiased}}
    .canvas{{position:relative;width:1080px;height:1440px;overflow:hidden}}
    """

    if style == "cinema-calligraphy":
        bg_css = (
            f"background:url('{bg_uri}') center/cover no-repeat;"
            if bg_uri
            else "background:radial-gradient(circle at 50% 60%, #3a2312 0%, #140d0a 52%, #070709 100%);"
        )
        s_top = auto_size(title_top, 46, 10)
        s_main = auto_size(title_accent or title_top, 162, 5)
        main_text = t2 or t1
        eyebrow_html = f'<div class="eyebrow" data-copy>{t1}</div>' if (t1 and t2) else ""
        seal_html = f'<span class="seal">{seal_txt}</span>' if seal_txt else ""
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .bg{{position:absolute;inset:0;{bg_css}}}
        .shade{{
          position:absolute;inset:0;
          background:radial-gradient(ellipse 75% 36% at 50% 50%, rgba(10,8,7,0.68) 0%, rgba(10,8,7,0.34) 55%, rgba(8,8,10,0.18) 100%);
        }}
        .grain{{
          position:absolute;inset:0;pointer-events:none;opacity:.06;mix-blend-mode:screen;
          background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.72' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Cpath fill='%23999' filter='url(%23n)' d='M0 0h180v180H0z'/%3E%3C/svg%3E");
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .eyebrow{{
          font-family:{SERIF};font-size:{s_top}px;font-weight:700;color:#F5E6CC;
          letter-spacing:10px;white-space:nowrap;margin-bottom:16px;
          text-shadow:0 4px 20px rgba(0,0,0,0.9);
        }}
        .title-row{{
          display:inline-flex;align-items:center;justify-content:center;gap:16px;max-width:840px;
        }}
        .calli{{
          font-family:{CALLIGRAPHY};font-size:{s_main}px;font-weight:400;color:#FFF9EE;
          line-height:1.08;letter-spacing:6px;white-space:nowrap;
          text-shadow:0 0 38px rgba(255,198,108,0.45), 0 12px 34px rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.96);
        }}
        .seal{{
          display:inline-flex;align-items:center;justify-content:center;
          width:52px;min-height:56px;padding:6px 4px;border-radius:6px;
          background:#B81D24;color:#FFF4E6;font-family:{SERIF};font-size:22px;font-weight:700;
          line-height:1.12;writing-mode:vertical-rl;letter-spacing:2px;
          box-shadow:0 6px 20px rgba(0,0,0,0.65), inset 0 0 0 2px rgba(255,230,200,0.35);
          flex-shrink:0;
        }}
        .sub{{
          margin-top:24px;font-family:{SERIF};font-size:32px;font-weight:600;
          color:rgba(255,244,226,0.9);letter-spacing:6px;white-space:nowrap;
          text-shadow:0 4px 18px rgba(0,0,0,0.95);
        }}
        </style><body><main class="canvas">
          <div class="bg"></div><div class="shade"></div><div class="grain"></div>
          <div class="copy">
            {eyebrow_html}
            <div class="title-row"><h1 class="calli" data-copy>{main_text}</h1>{seal_html}</div>
            {sub_html}
          </div>
        </main></body></html>"""

    if style == "cinema-triptych":
        uris = [img_data_uri(p) for p in paths[:3]]
        if len(uris) == 1:
            p1, p2, p3 = uris[0], uris[0], uris[0]
            pos = ("50% 15%", "50% 50%", "50% 85%")
        elif len(uris) == 2:
            p1, p2, p3 = uris[0], uris[1], uris[0]
            pos = ("50% 25%", "50% 50%", "50% 80%")
        elif len(uris) >= 3:
            p1, p2, p3 = uris[0], uris[1], uris[2]
            pos = ("50% 50%", "50% 50%", "50% 50%")
        else:
            p1 = p2 = p3 = ""
            pos = ("50% 50%", "50% 50%", "50% 50%")

        def panel_css(u: str, position: str, fallback: str) -> str:
            return f"background:url('{u}') {position}/cover no-repeat;" if u else f"background:{fallback};"

        s_top = auto_size(title_top, 42, 10)
        s_main = auto_size(title_accent or title_top, 152, 5)
        main_text = t2 or t1
        eyebrow_html = f'<div class="eyebrow" data-copy>{t1}</div>' if (t1 and t2) else ""
        seal_html = f'<span class="seal">{seal_txt}</span>' if seal_txt else ""
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .canvas{{background:#09090B;display:flex;flex-direction:column;gap:8px}}
        .panel{{position:relative;width:100%;flex:1;overflow:hidden}}
        .p1{{{panel_css(p1, pos[0], "linear-gradient(160deg,#302218,#0f1116)")}}}
        .p2{{{panel_css(p2, pos[1], "linear-gradient(160deg,#241712,#0b0b0e)")}}}
        .p3{{{panel_css(p3, pos[2], "linear-gradient(160deg,#1a1f29,#090a0d)")}}}
        .p2::after{{
          content:"";position:absolute;inset:0;
          background:radial-gradient(ellipse 80% 72% at 50% 50%, rgba(8,7,6,0.68) 0%, rgba(8,7,6,0.38) 65%, rgba(8,7,6,0.22) 100%);
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:4;
        }}
        .eyebrow{{
          font-family:{SERIF};font-size:{s_top}px;font-weight:700;color:#F5E6CC;
          letter-spacing:10px;white-space:nowrap;margin-bottom:14px;
          text-shadow:0 4px 18px rgba(0,0,0,0.92);
        }}
        .title-row{{display:inline-flex;align-items:center;justify-content:center;gap:16px;max-width:840px}}
        .calli{{
          font-family:{CALLIGRAPHY};font-size:{s_main}px;font-weight:400;color:#FFF9EE;
          line-height:1.08;letter-spacing:6px;white-space:nowrap;
          text-shadow:0 0 34px rgba(255,196,104,0.42), 0 12px 32px rgba(0,0,0,0.94);
        }}
        .seal{{
          display:inline-flex;align-items:center;justify-content:center;
          width:48px;min-height:52px;padding:5px 4px;border-radius:6px;
          background:#B81D24;color:#FFF4E6;font-family:{SERIF};font-size:20px;font-weight:700;
          line-height:1.12;writing-mode:vertical-rl;letter-spacing:2px;
          box-shadow:0 6px 18px rgba(0,0,0,0.65), inset 0 0 0 2px rgba(255,230,200,0.35);
          flex-shrink:0;
        }}
        .sub{{
          margin-top:18px;font-family:{SERIF};font-size:30px;font-weight:600;
          color:rgba(255,244,226,0.92);letter-spacing:5px;white-space:nowrap;
          text-shadow:0 4px 16px rgba(0,0,0,0.95);
        }}
        </style><body><main class="canvas">
          <div class="panel p1"></div>
          <div class="panel p2"></div>
          <div class="panel p3"></div>
          <div class="copy">
            {eyebrow_html}
            <div class="title-row"><h1 class="calli" data-copy>{main_text}</h1>{seal_html}</div>
            {sub_html}
          </div>
        </main></body></html>"""

    if style == "white-cartoon":
        s1 = auto_size(title_top, 118, 7)
        s2 = auto_size(title_accent, 138, 7)
        illus = f'<img class="illus" src="{bg_uri}" />' if bg_uri else ""
        # 无论有无底图，文案整体收敛在 16:9 居中安全区 (y=432..1008)
        top_pos = "640px" if bg_uri else "720px"
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .canvas{{background:#FFFFFF}}
        .illus{{
          position:absolute;left:0;top:0;width:1080px;height:1440px;object-fit:cover;pointer-events:none;
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:{top_pos};transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .solid{{
          font-size:{s1}px;font-weight:900;color:#111111;line-height:1.1;
          letter-spacing:3px;white-space:nowrap;
        }}
        .outline{{
          font-size:{s2}px;font-weight:900;color:#FFFFFF;line-height:1.12;
          margin-top:10px;letter-spacing:2px;white-space:nowrap;
          -webkit-text-stroke:9px #111111;paint-order:stroke fill;
          text-shadow:0 8px 0 #111111;
        }}
        .sub{{
          margin-top:22px;font-size:38px;font-weight:800;color:#222222;
          letter-spacing:1px;white-space:nowrap;
        }}
        </style><body><main class="canvas">
          {illus}
          <div class="copy">
            <h1 class="solid" data-copy>{t1}</h1>
            <p class="outline" data-copy>{t2}</p>
            {sub_html}
          </div>
        </main></body></html>"""

    if style == "cinema-sticker":
        s1 = auto_size(title_top, 118, 6)
        s2 = auto_size(title_accent, 122, 6)
        bg_css = (
            f"background:url('{bg_uri}') center/cover no-repeat;"
            if bg_uri
            else "background:radial-gradient(circle at 50% 62%, #1C3038 0%, #070C10 72%);"
        )
        stk_html = f'<div class="sticker" data-copy>{stk}</div>' if stk else ""
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .bg{{position:absolute;inset:0;{bg_css}}}
        .fade{{
          position:absolute;inset:0;
          background:radial-gradient(ellipse 78% 40% at 50% 50%, rgba(6,12,16,0.58) 0%, rgba(6,12,16,0.28) 58%, rgba(6,12,16,0.16) 100%);
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .sticker{{
          display:inline-block;background:#FFE600;color:#111111;
          font-size:42px;font-weight:900;letter-spacing:4px;white-space:nowrap;
          padding:9px 28px;border-radius:12px;transform:rotate(-3deg);
          box-shadow:0 10px 28px rgba(0,0,0,0.48);margin-bottom:22px;
        }}
        .l1{{
          font-size:{s1}px;font-weight:900;color:#FFFFFF;line-height:1.12;
          letter-spacing:3px;white-space:nowrap;
          text-shadow:0 10px 36px rgba(0,0,0,0.9), 0 2px 6px rgba(0,0,0,0.96);
        }}
        .l2{{
          font-size:{s2}px;font-weight:900;color:#FFFFFF;line-height:1.12;
          margin-top:8px;letter-spacing:3px;white-space:nowrap;
          text-shadow:0 10px 36px rgba(0,0,0,0.9), 0 2px 6px rgba(0,0,0,0.96);
        }}
        .sub{{
          margin-top:20px;font-size:34px;font-weight:700;color:rgba(255,255,255,0.88);
          letter-spacing:2px;white-space:nowrap;text-shadow:0 4px 18px rgba(0,0,0,0.92);
        }}
        </style><body><main class="canvas">
          <div class="bg"></div><div class="fade"></div>
          <div class="copy">{stk_html}<h1 class="l1" data-copy>{t1}</h1><p class="l2" data-copy>{t2}</p>{sub_html}</div>
        </main></body></html>"""

    if style == "editorial-portrait":
        s1 = auto_size(title_top, 134, 8)
        s2 = auto_size(title_accent, 98, 7)
        bg_css = (
            f"background:url('{bg_uri}') center top/cover no-repeat;"
            if bg_uri
            else "background:linear-gradient(160deg, #1A1E24 0%, #0D0F14 100%);"
        )
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        # 避开上中区人脸，稳落在胸前且完全处于 y=432..1008 居中裁切区内
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .bg{{position:absolute;inset:0;{bg_css}}}
        .shade{{
          position:absolute;inset:0;
          background:linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0) 40%, rgba(8,10,14,0.62) 60%, rgba(8,10,14,0.86) 100%);
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:810px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .t1{{
          font-size:{s1}px;font-weight:900;color:#FFD166;line-height:1.06;
          letter-spacing:-1px;white-space:nowrap;
          text-shadow:0 10px 36px rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.96);
        }}
        .t2{{
          font-size:{s2}px;font-weight:900;color:#FFFFFF;line-height:1.15;
          margin-top:12px;letter-spacing:4px;white-space:nowrap;
          text-shadow:0 10px 34px rgba(0,0,0,0.96);
        }}
        .sub{{
          margin-top:18px;font-size:32px;font-weight:700;color:rgba(255,255,255,0.82);
          letter-spacing:3px;white-space:nowrap;text-shadow:0 4px 16px rgba(0,0,0,0.92);
        }}
        </style><body><main class="canvas">
          <div class="bg"></div><div class="shade"></div>
          <div class="copy"><h1 class="t1" data-copy>{t1}</h1><p class="t2" data-copy>{t2}</p>{sub_html}</div>
        </main></body></html>"""

    if style == "cinema-3d":
        s1 = auto_size(title_top, 132, 6)
        s2 = auto_size(title_accent, 146, 6)
        bg_css = (
            f"background:url('{bg_uri}') center/cover no-repeat;filter:brightness(0.76) contrast(1.1);"
            if bg_uri
            else "background:radial-gradient(circle at 50% 45%, #231218 0%, #08090D 72%);"
        )
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .bg{{position:absolute;inset:0;{bg_css}}}
        .vignette{{
          position:absolute;inset:0;
          background:radial-gradient(ellipse at 50% 50%, rgba(5,8,14,0.34) 0%, rgba(5,8,14,0.74) 100%);
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .l1{{
          font-size:{s1}px;font-weight:900;color:#FFFFFF;line-height:1.08;
          letter-spacing:4px;white-space:nowrap;
          text-shadow:0 12px 40px rgba(0,0,0,0.88), 0 2px 6px rgba(0,0,0,0.92);
        }}
        .l2{{
          font-size:{s2}px;font-weight:900;color:#FFD166;line-height:1.08;
          margin-top:10px;letter-spacing:3px;white-space:nowrap;
          text-shadow:0 0 36px rgba(255,196,61,0.45), 0 14px 44px rgba(0,0,0,0.92);
        }}
        .sub{{
          margin-top:22px;font-size:34px;font-weight:700;color:rgba(255,255,255,0.85);
          letter-spacing:3px;white-space:nowrap;text-shadow:0 4px 16px rgba(0,0,0,0.92);
        }}
        </style><body><main class="canvas">
          <div class="bg"></div><div class="vignette"></div>
          <div class="copy"><h1 class="l1" data-copy>{t1}</h1><p class="l2" data-copy>{t2}</p>{sub_html}</div>
        </main></body></html>"""

    if style == "neon-dark":
        s1 = auto_size(title_top, 142, 8)
        s2 = auto_size(title_accent, 130, 7)
        bg_layer = (
            f'<div class="bg" style="background:url(\'{bg_uri}\') center/cover no-repeat;opacity:0.35"></div>'
            if bg_uri
            else ""
        )
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .canvas{{background:radial-gradient(circle at 50% 50%, #121B11 0%, #050708 60%, #020304 100%)}}
        .bg{{position:absolute;inset:0}}
        .glow{{
          position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);
          width:860px;height:420px;border-radius:50%;
          background:radial-gradient(circle, rgba(217,255,42,0.18) 0%, rgba(217,255,42,0) 72%);
          filter:blur(30px);
        }}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .t1{{
          font-size:{s1}px;font-weight:900;color:#D9FF2A;line-height:1.08;
          letter-spacing:2px;white-space:nowrap;
          text-shadow:0 0 32px rgba(217,255,42,0.58), 0 0 80px rgba(170,255,0,0.25);
        }}
        .t2{{
          font-size:{s2}px;font-weight:900;color:#FFFFFF;line-height:1.14;
          margin-top:16px;letter-spacing:4px;white-space:nowrap;
          text-shadow:0 10px 30px rgba(0,0,0,0.85);
        }}
        .sub{{
          margin-top:28px;font-size:36px;font-weight:600;color:rgba(255,255,255,0.72);
          letter-spacing:3px;white-space:nowrap;
        }}
        </style><body><main class="canvas">
          {bg_layer}<div class="glow"></div>
          <div class="copy"><h1 class="t1" data-copy>{t1}</h1><p class="t2" data-copy>{t2}</p>{sub_html}</div>
        </main></body></html>"""

    if style == "soft-gradient":
        s1 = auto_size(title_top, 142, 8)
        s2 = auto_size(title_accent, 112, 7)
        bg_layer = (
            f'<div class="bg" style="background:url(\'{bg_uri}\') center/cover no-repeat;opacity:0.25"></div>'
            if bg_uri
            else ""
        )
        sub_html = f'<div class="sub" data-copy>{sub}</div>' if sub else ""
        return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{t1}{t2}</title><style>
        {base}
        .canvas{{background:linear-gradient(155deg, #BBE4FF 0%, #D9EEFF 38%, #E6DCFF 72%, #D2B8FF 100%)}}
        .bg{{position:absolute;inset:0}}
        .copy{{
          position:absolute;left:115px;width:850px;top:720px;transform:translateY(-50%);
          display:flex;flex-direction:column;align-items:center;text-align:center;z-index:3;
        }}
        .t1{{
          font-size:{s1}px;font-weight:900;color:#111318;line-height:1.06;
          letter-spacing:-1px;white-space:nowrap;
        }}
        .t2{{
          font-size:{s2}px;font-weight:900;color:#C8102E;line-height:1.14;
          margin-top:16px;letter-spacing:2px;white-space:nowrap;
        }}
        .sub{{
          margin-top:28px;font-size:40px;font-weight:800;color:#262A36;
          letter-spacing:2px;white-space:nowrap;
        }}
        </style><body><main class="canvas">
          {bg_layer}
          <div class="copy"><h1 class="t1" data-copy>{t1}</h1><p class="t2" data-copy>{t2}</p>{sub_html}</div>
        </main></body></html>"""

    raise ValueError(f"未知风格：{style}")


FIT_JS = """() => {
  for (const el of document.querySelectorAll('[data-copy]')) {
    const hasSeal = el.parentElement && el.parentElement.querySelector('.seal');
    const maxW = hasSeal ? 700 : 780;
    let size = parseFloat(getComputedStyle(el).fontSize);
    const measure = () => {
      const r = document.createRange();
      r.selectNodeContents(el);
      return r.getBoundingClientRect();
    };
    while (measure().width > maxW && size > 20) {
      size -= 2;
      el.style.fontSize = size + 'px';
    }
  }
  const copy = document.querySelector('.copy');
  let guard = 0;
  while (copy && guard < 12) {
    const cb = copy.getBoundingClientRect();
    if (cb.height <= 530 && cb.top >= 426 && cb.bottom <= 1014) break;
    for (const el of document.querySelectorAll('[data-copy]')) {
      const sz = parseFloat(getComputedStyle(el).fontSize);
      if (sz > 20) el.style.fontSize = (sz * 0.92).toFixed(1) + 'px';
    }
    guard += 1;
  }
  return [...document.querySelectorAll('[data-copy]')].map(el => {
    const r = document.createRange();
    r.selectNodeContents(el);
    const b = r.getBoundingClientRect();
    return {
      text: el.textContent,
      x: Number(b.x.toFixed(1)),
      y: Number(b.y.toFixed(1)),
      width: Number(b.width.toFixed(1)),
      height: Number(b.height.toFixed(1)),
      fontSize: Number(parseFloat(getComputedStyle(el).fontSize).toFixed(1)),
      safe: b.x >= 100 && b.right <= 980 && b.y >= 422 && b.bottom <= 1018
    };
  });
}"""


def export_direct_cover(src_image: Path, out_dir: Path, stem: str) -> tuple[Path, Path, Path]:
    """将 gflow 原生直出 3:4 海报标准化为 1080x1440 封面 + 1920x1080 居中裁切首帧 + 180x240 缩略图。"""
    vertical = out_dir / f"{stem}_3x4.jpg"
    opening = out_dir / f"{stem}_16x9.png"
    thumb = out_dir / f"{stem}_thumb.jpg"

    with Image.open(src_image) as raw:
        im = ImageOps.fit(raw.convert("RGB"), (1080, 1440), method=Image.Resampling.LANCZOS)
        im.save(vertical, quality=95)
        # 真实 16:9 居中裁切（y=416..1024 -> 1080x608 -> 等比缩放到 1920x1080）
        crop_16x9 = im.crop((0, 416, 1080, 1024)).resize((1920, 1080), Image.Resampling.LANCZOS)
        crop_16x9.save(opening)
        im.resize((180, 240), Image.Resampling.LANCZOS).save(thumb, quality=90)
    return vertical, opening, thumb


def build_gallery_and_sheet(out_dir: Path, reports: list[dict[str, Any]], title: str = "汇芯视频封面工坊 · v5.0") -> None:
    cards = []
    for i, r in enumerate(reports, 1):
        badge = f"{r.get('mode', 'hybrid').upper()} · {r.get('model') or 'LOCAL'}"
        cards.append(
            f'<article><a href="{r["vertical"]}"><img src="{r["vertical"]}" alt="{esc(r["title"])}"></a>'
            f'<div class="meta"><span class="tag">{esc(badge)}</span><h2>{i:02d} / {esc(r["name"])}</h2>'
            f'<p>{esc(r.get("track", ""))}</p><a class="open" href="{r["opening"]}">查看 16:9 横屏首帧 ↗</a></div></article>'
        )

    gallery_html = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>{esc(title)}</title><style>
    {portable_font_css()}
    *{{box-sizing:border-box}}body{{margin:0;background:#111215;color:#F3EFE8;font-family:{SANS}}}
    header,main,footer{{max-width:1440px;margin:auto;padding:48px 44px}}
    header{{border-bottom:1px solid #262930}}header small{{letter-spacing:4px;color:#E5394F;font-weight:700}}
    h1{{font-size:44px;margin:14px 0 8px}}header p{{color:#9CA3AF;margin:0}}
    main{{display:grid;grid-template-columns:repeat(3,1fr);gap:36px 26px}}
    article{{background:#181A1F;border-radius:14px;overflow:hidden;border:1px solid #252830}}
    article img{{width:100%;display:block}}
    .meta{{padding:18px 20px 22px}}
    .tag{{display:inline-block;font-size:11px;letter-spacing:1px;padding:3px 8px;border-radius:4px;background:#C8102E;color:#fff;font-weight:700}}
    h2{{font-size:17px;margin:10px 0 6px;color:#fff}}p{{font-size:13px;color:#9CA3AF;margin:0 0 12px}}
    a.open{{font-size:13px;color:#FFD166;text-decoration:none;font-weight:600}}
    footer{{border-top:1px solid #262930;font-size:12px;color:#8B92A0}}
    @media(max-width:760px){{main{{grid-template-columns:1fr 1fr;padding:20px;gap:18px}}}}
    </style><body>
    <header><small>HUIXIN VIDEO COVER · v5.0 · GOOGLE FLOW (NANO BANANA) DUAL ENGINE</small>
      <h1>{esc(title)}</h1>
      <p>3:4 竖版封面 + 16:9 居中首帧 + 180×240 缩略图 · 点击图片查看原图</p>
    </header>
    <main>{"".join(cards)}</main>
    <footer>袁六伟 · 台州汇芯（公众号/视频号：袁六伟） · 开源 MIT License</footer></body></html>"""
    (out_dir / "index.html").write_text(gallery_html, encoding="utf-8")

    if not reports:
        return
    cols = min(3, len(reports))
    w, h, gap, label_h = 420, 560, 28, 66
    rows = math.ceil(len(reports) / cols)
    sheet = Image.new("RGB", (cols * w + (cols + 1) * gap, rows * (h + label_h) + (rows + 1) * gap), "#111215")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(str(FONT_DIR / "NotoSansSC-700.ttf"), 20)
    except OSError:
        font = ImageFont.load_default()
    for i, r in enumerate(reports):
        x = gap + (i % cols) * (w + gap)
        y = gap + (i // cols) * (h + label_h + gap)
        with Image.open(out_dir / r["vertical"]) as im:
            sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        tag = f"{i+1:02d} · {r['name']} [{r.get('mode','hybrid')}]"
        draw.text((x, y + h + 18), tag, fill="#F3EFE8", font=font)
    sheet.save(out_dir / "contact-sheet.jpg", quality=94)


def run_jobs(
    jobs: list[dict[str, Any]],
    out_dir: Path,
    use_gflow: bool = False,
    mode: str = "hybrid",
    model: str = "",
    count: int = 1,
    refs: list[str] | None = None,
    character: str = "",
    project: str | None = None,
    profile: str | None = None,
    upscale: str | None = None,
    allow_fallback: bool = True,
) -> list[dict[str, Any]]:
    """执行整批封面任务（支持 hybrid / direct 双模式与本地离线渲染）。"""
    for job in jobs:
        validate_copy(job["top"], job["accent"], job.get("subtitle", ""))
        if job["style"] not in ALL_STYLES:
            raise ValueError(f"未知风格：{job['style']}，可选：{', '.join(ALL_STYLES.keys())}")
        if job["style"] == "editorial-portrait" and use_gflow and not (refs or character or job.get("bg")):
            raise ValueError(
                "editorial-portrait（实景人物摄影）必须传入本人授权参考照 `--ref <path>` 或 `--character @Name`，"
                "避免虚构他人肖像；若为外部案例/科普，请改用 cinema-calligraphy / cinema-sticker / white-cartoon。"
            )

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    copy_fonts_to_out(out_dir)

    resolved_model = model or (gf.DEFAULT_DIRECT_MODEL if mode == "direct" else gf.DEFAULT_HYBRID_MODEL)
    gflow_raw_root = out_dir / "gflow_raw"
    reports: list[dict[str, Any]] = []

    # Step 1: 如启用 gflow，先按任务生成底图或原生整图
    prepared_items: list[dict[str, Any]] = []
    for idx, job in enumerate(jobs, 1):
        style = job["style"]
        top = job["top"]
        accent = job["accent"]
        sub = job.get("subtitle", "")
        sticker = job.get("sticker", "科学实锤")
        seal = job.get("seal", "")
        scene = job.get("scene", "")
        track = job.get("track", "")
        bg_list = [Path(p).resolve() for p in job.get("bg_list", []) if p]

        if use_gflow and not bg_list:
            job_raw_dir = gflow_raw_root / f"{idx:02d}_{style}"
            if mode == "hybrid" and style == "cinema-triptych":
                # 三联画幅：生成 3 张互补 16:9 电影分镜剧照
                scenes = gf.build_triptych_scenes(f"{top} {accent}", scene, track)
                triptych_files: list[Path] = []
                triptych_ids: list[str] = []
                prompts_used: list[str] = []
                for p_idx, sc in enumerate(scenes, 1):
                    pr = gf.compile_prompt(
                        style="cinema-triptych",
                        title_top=top,
                        title_accent=accent,
                        subtitle=sub,
                        seal=seal,
                        scene=sc,
                        track=track,
                        mode="hybrid",
                        character=character,
                        has_ref=bool(refs),
                    )
                    prompts_used.append(pr)
                    res = gf.generate_image(
                        prompt=pr,
                        out_dir=job_raw_dir / f"panel_{p_idx}",
                        model=resolved_model,
                        aspect="16:9",
                        count=1,
                        refs=refs,
                        project=project,
                        profile=profile,
                        upscale=upscale,
                        mode="hybrid",
                    )
                    if res.ok and res.files:
                        triptych_files.append(Path(res.files[0]))
                        triptych_ids.extend(res.media_ids)
                    elif not allow_fallback:
                        raise RuntimeError(f"gflow 三联分镜 #{p_idx} 生成失败：{res.error_message}")
                    else:
                        print(f"[降级提示] 三联分镜 #{p_idx} 未生成（{res.error_message}），将使用其余分镜或深色底板", file=sys.stderr)
                prepared_items.append({
                    **job,
                    "bg_list": triptych_files,
                    "engine": "gflow" if triptych_files else "local-fallback",
                    "mode": "hybrid",
                    "model": resolved_model if triptych_files else "local",
                    "prompt": "\n---\n".join(prompts_used),
                    "media_ids": triptych_ids,
                })
            else:
                pr = gf.compile_prompt(
                    style=style,
                    title_top=top,
                    title_accent=accent,
                    subtitle=sub,
                    sticker=sticker,
                    seal=seal,
                    scene=scene,
                    track=track,
                    mode=mode,
                    character=character,
                    has_ref=bool(refs),
                )
                res = gf.generate_image(
                    prompt=pr,
                    out_dir=job_raw_dir,
                    model=resolved_model,
                    aspect="3:4",
                    count=count,
                    refs=refs,
                    project=project,
                    profile=profile,
                    upscale=upscale,
                    mode=mode,
                )
                if not res.ok:
                    if not allow_fallback or mode == "direct":
                        raise RuntimeError(f"gflow 生图失败：{res.error_message}")
                    print(f"[降级提示] gflow 未生效（{res.error_message}），自动回退离线排版渲染。", file=sys.stderr)
                    prepared_items.append({
                        **job,
                        "bg_list": [],
                        "engine": "local-fallback",
                        "mode": "hybrid",
                        "model": "local",
                        "prompt": pr,
                        "media_ids": [],
                    })
                else:
                    # 若 count > 1，拆成多张候选进入选图画廊
                    for c_idx, fpath in enumerate(res.files, 1):
                        prepared_items.append({
                            **job,
                            "variant": c_idx if len(res.files) > 1 else None,
                            "bg_list": [Path(fpath)],
                            "engine": "gflow",
                            "mode": mode,
                            "model": resolved_model,
                            "prompt": pr,
                            "media_ids": res.media_ids[c_idx - 1 : c_idx] if len(res.media_ids) >= c_idx else res.media_ids,
                        })
        else:
            prepared_items.append({
                **job,
                "bg_list": bg_list,
                "engine": "local",
                "mode": "hybrid",
                "model": "local",
                "prompt": "",
                "media_ids": [],
            })

    # Step 2: 分流执行：direct 模式直接做标准化裁切，hybrid 模式用 Playwright 精准叠字与测安全区
    hybrid_items = [it for it in prepared_items if it["mode"] != "direct"]
    direct_items = [it for it in prepared_items if it["mode"] == "direct"]

    for n, item in enumerate(direct_items, 1):
        style = item["style"]
        suffix = f"_v{item['variant']}" if item.get("variant") else ""
        stem = f"{n:02d}_{style}_direct{suffix}"
        src_img = item["bg_list"][0]
        vertical, opening, thumb = export_direct_cover(src_img, out_dir, stem)
        reports.append({
            "style": style,
            "name": ALL_STYLES[style]["name"],
            "track": ALL_STYLES[style]["track"],
            "title": item["top"] + item["accent"],
            "engine": item["engine"],
            "mode": "direct",
            "model": item["model"],
            "media_ids": item["media_ids"],
            "prompt": item["prompt"],
            "vertical": vertical.name,
            "opening": opening.name,
            "thumb": thumb.name,
            "needs_manual_text_review": True,
            "passed": True,
        })
        print(f"[OK][DIRECT/{item['model']}] {ALL_STYLES[style]['name']} -> {vertical.name}")

    if hybrid_items:
        offset = len(direct_items)
        if sync_playwright is not None:
            with sync_playwright() as pw:
                exe = v4.browser_executable()
                browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
                page = browser.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=16 / 9)
                page.route("http**://**", lambda route: route.abort())

                for idx, item in enumerate(hybrid_items, 1):
                    n = offset + idx
                    style = item["style"]
                    top = item["top"]
                    accent = item["accent"]
                    sub = item.get("subtitle", "")
                    sticker = item.get("sticker", "科学实锤")
                    seal = item.get("seal", "")
                    bg_list: list[Path] = item["bg_list"]
                    suffix = f"_v{item['variant']}" if item.get("variant") else ""
                    stem = f"{n:02d}_{style}{suffix}"

                    if style in DOUYIN_CINEMA_STYLES:
                        doc = build_douyin_cinema_html(style, top, accent, sub, sticker, seal, bg_list)
                    else:
                        motif = item.get("motif") or v4.infer_motif(top + accent)
                        bg_str = str(bg_list[0]) if bg_list else ""
                        doc = v4.document(style, top, accent, sub, bg_str, motif)

                    html_path = out_dir / f"{stem}.html"
                    html_path.write_text(doc, encoding="utf-8")
                    page.goto(html_path.as_uri(), wait_until="load")
                    page.evaluate("document.fonts.ready")
                    page.wait_for_function("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)")

                    checks = page.evaluate(FIT_JS)
                    if not all(c["safe"] for c in checks):
                        raise ValueError(f"风格 {style} 文字超出 16:9 真实裁切安全区：" + json.dumps(checks, ensure_ascii=False))

                    html_path.write_text(page.content(), encoding="utf-8")
                    vertical = out_dir / f"{stem}_3x4.jpg"
                    opening = out_dir / f"{stem}_16x9.png"
                    thumb = out_dir / f"{stem}_thumb.jpg"

                    page.screenshot(path=str(vertical), type="jpeg", quality=95, scale="css")
                    page.screenshot(path=str(opening), clip={"x": 0, "y": 416, "width": 1080, "height": 608}, scale="device")
                    with Image.open(opening) as frame:
                        if frame.width != 1920 or frame.height not in (1080, 1081):
                            raise ValueError(f"首帧尺寸异常：{frame.size}")
                        if frame.height == 1081:
                            frame.crop((0, 0, 1920, 1080)).save(opening)
                    with Image.open(vertical) as im:
                        im.resize((180, 240), Image.Resampling.LANCZOS).save(thumb, quality=92)

                    reports.append({
                        "style": style,
                        "name": ALL_STYLES[style]["name"],
                        "track": ALL_STYLES[style]["track"],
                        "title": top + accent,
                        "engine": item["engine"],
                        "mode": "hybrid",
                        "model": item["model"],
                        "media_ids": item["media_ids"],
                        "prompt": item["prompt"],
                        "vertical": vertical.name,
                        "opening": opening.name,
                        "thumb": thumb.name,
                        "html": html_path.name,
                        "copy": checks,
                        "passed": True,
                    })
                    print(f"[OK][HYBRID/{item['model']}] {ALL_STYLES[style]['name']} -> {vertical.name}")
                browser.close()
        else:
            chrome_bin = os.environ.get("CHROME_BIN") or v4.browser_executable()
            if not chrome_bin:
                raise RuntimeError("未找到 Chrome/Chromium 且未安装 playwright，请安装 Chrome 或执行 pip install playwright。")
            fit_inline = (
                "<script>window.addEventListener('load', async () => {"
                "if (document.fonts && document.fonts.ready) await document.fonts.ready;"
                f"const fn = {FIT_JS};"
                "const res = fn();"
                "document.body.setAttribute('data-safety-report', JSON.stringify(res));"
                "});</script></body>"
            )
            for idx, item in enumerate(hybrid_items, 1):
                n = offset + idx
                style = item["style"]
                top = item["top"]
                accent = item["accent"]
                sub = item.get("subtitle", "")
                sticker = item.get("sticker", "科学实锤")
                seal = item.get("seal", "")
                bg_list: list[Path] = item["bg_list"]
                suffix = f"_v{item['variant']}" if item.get("variant") else ""
                stem = f"{n:02d}_{style}{suffix}"

                if style in DOUYIN_CINEMA_STYLES:
                    doc = build_douyin_cinema_html(style, top, accent, sub, sticker, seal, bg_list)
                else:
                    motif = item.get("motif") or v4.infer_motif(top + accent)
                    bg_str = str(bg_list[0]) if bg_list else ""
                    doc = v4.document(style, top, accent, sub, bg_str, motif)

                doc_with_fit = doc.replace("</body>", fit_inline)
                html_path = out_dir / f"{stem}.html"
                html_path.write_text(doc_with_fit, encoding="utf-8")

                # 1) 真实浏览器 DOM 安全区实测
                dom_proc = subprocess.run(
                    [
                        chrome_bin,
                        "--headless=new",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        "--force-device-scale-factor=1",
                        "--window-size=1080,1440",
                        "--virtual-time-budget=2500",
                        "--dump-dom",
                        html_path.as_uri(),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                m_rep = re.search(r'data-safety-report="([^"]+)"', dom_proc.stdout)
                checks = json.loads(html.unescape(m_rep.group(1))) if m_rep else []
                if checks and not all(c["safe"] for c in checks):
                    raise ValueError(f"风格 {style} 文字超出 16:9 真实裁切安全区：" + json.dumps(checks, ensure_ascii=False))

                # 2) 高清 2x 截图（2160x2880 -> 精确输出 1080x1440 封面与 1920x1080 真实居中首帧）
                raw_png = out_dir / f"{stem}_raw2x.png"
                subprocess.run(
                    [
                        chrome_bin,
                        "--headless=new",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        "--force-device-scale-factor=2",
                        "--window-size=1080,1440",
                        "--virtual-time-budget=2500",
                        f"--screenshot={raw_png}",
                        html_path.as_uri(),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

                vertical = out_dir / f"{stem}_3x4.jpg"
                opening = out_dir / f"{stem}_16x9.png"
                thumb = out_dir / f"{stem}_thumb.jpg"

                with Image.open(raw_png) as raw_im:
                    rgb = raw_im.convert("RGB")
                    rgb.resize((1080, 1440), Image.Resampling.LANCZOS).save(vertical, quality=95)
                    # 在 2x 高清图（2160x2880）上真实居中裁切 16:9（y=832..2048 -> 2160x1216 -> 1920x1080）
                    rgb.crop((0, 832, 2160, 2048)).resize((1920, 1080), Image.Resampling.LANCZOS).save(opening)
                    rgb.resize((180, 240), Image.Resampling.LANCZOS).save(thumb, quality=92)
                raw_png.unlink(missing_ok=True)

                reports.append({
                    "style": style,
                    "name": ALL_STYLES[style]["name"],
                    "track": ALL_STYLES[style]["track"],
                    "title": top + accent,
                    "engine": item["engine"],
                    "mode": "hybrid",
                    "model": item["model"],
                    "media_ids": item["media_ids"],
                    "prompt": item["prompt"],
                    "vertical": vertical.name,
                    "opening": opening.name,
                    "thumb": thumb.name,
                    "html": html_path.name,
                    "copy": checks,
                    "passed": True,
                })
                print(f"[OK][HYBRID/{item['model']}] {ALL_STYLES[style]['name']} -> {vertical.name}")

    report_payload = {
        "version": "5.0.0",
        "ideal_16x9_crop": [0, 416.25, 1080, 1023.75],
        "browser_pixel_crop": [0, 416, 1080, 1024],
        "covers": reports,
    }
    (out_dir / "quality-report.json").write_text(json.dumps(report_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    build_gallery_and_sheet(out_dir, reports, title=f"汇芯视频封面工坊 v5.0 · {jobs[0]['top']}{jobs[0]['accent']}")
    return reports


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="汇芯视频封面工坊 v5.0 · Google Flow (gflow / Nano Banana) 双模式统一引擎"
    )
    parser.add_argument("--list", action="store_true", help="列出全部 14 套风格与 gflow 图像模型")
    parser.add_argument("--check-gflow", action="store_true", help="检查本机 gflow-cli 安装与登录状态")
    parser.add_argument("--print-prompt", action="store_true", help="仅打印编译后的 gflow Prompt，不执行生图")

    parser.add_argument("--style", default="auto", choices=["auto", *ALL_STYLES.keys()], help="选择风格（默认 auto 按选题匹配）")
    parser.add_argument("--track", default="", help="内容赛道（如：软件教程 / 科技科普 / 年度纪录 / 商业复盘 / 人文历史）")
    parser.add_argument("--batch", choices=list(BATCH_GROUPS.keys()), default="", help="批量同题对比渲染（douyin/cinema/design/6）")

    parser.add_argument("--title-top", default="", help="主标题第一行（或院线海报眉标）")
    parser.add_argument("--title-accent", default="", help="主标题核心强调行")
    parser.add_argument("--subtitle", "--sub", dest="subtitle", default="", help="可选一行副标题（计入 15 字上限）")
    parser.add_argument("--sticker", default="科学实锤", help="cinema-sticker 风格的 4 字亮黄贴纸")
    parser.add_argument("--seal", default="", help="cinema-calligraphy / cinema-triptych 的朱砂红印章（2~4 字）")
    parser.add_argument("--bg", default="", help="本地底图路径（cinema-triptych 可用英文逗号分隔 3 张图）")
    parser.add_argument("--motif", choices=["helix", "flow", "orbit"], default=None, help="v4 矢量主题隐喻（离线模式用）")

    # gflow 生图参数
    parser.add_argument("--gflow", action="store_true", help="启用 Google Flow (gflow-cli) 自动生图（0 Veo 积分）")
    parser.add_argument(
        "--mode",
        choices=["hybrid", "direct"],
        default="hybrid",
        help="生图模式：hybrid=gflow画无字底图+本地精准叠字（默认）；direct=Nano Banana Pro一步直出图文融合整图",
    )
    parser.add_argument(
        "--model",
        choices=list(gf.IMAGE_MODELS.keys()),
        default="",
        help="gflow 图像模型：nano2（默认）/ nano-pro / nano2-lite",
    )
    parser.add_argument("--scene", default="", help="自定义画面主体描述（中英文皆可；三联画幅可用 | 分隔三幕）")
    parser.add_argument("--ref", action="append", default=[], help="参考图路径或 Flow media UUID（可重复传参，启用 i2i 融图）")
    parser.add_argument("--character", default="", help="Google Flow 锁定角色标签（如 @YuanLiuwei）")
    parser.add_argument("--count", type=int, default=1, choices=[1, 2, 3, 4], help="单次 gflow 抽卡数量（1~4）")
    parser.add_argument("--upscale", choices=["2k", "4k"], default=None, help="可选调用 gflow image upscale 高清放大（2k 免费）")
    parser.add_argument("--project", default=None, help="指定已有 Flow project ID")
    parser.add_argument("--profile", default=None, help="指定 gflow profile 名称")
    parser.add_argument("--no-fallback", action="store_true", help="gflow 失败时直接报错退出，不降级为离线渲染")

    parser.add_argument("--out", default="./covers_v5_out", help="输出目录")
    args = parser.parse_args(argv)

    if args.list:
        print("=== A. 抖音原生 & 院线电影主力引擎（8 套） ===")
        for sid, meta in DOUYIN_CINEMA_STYLES.items():
            print(f"  {sid:20s} | {meta['name']:8s} | {meta['desc']}")
        print("\n=== B. v4.0 六类内容平面设计引擎（6 套） ===")
        for sid, meta in DESIGN_STYLES.items():
            print(f"  {sid:20s} | {meta['name']:8s} | {meta['track']}")
        print("\n=== C. Google Flow (gflow) 可用图像模型（0 Veo 积分） ===")
        for mid, desc in gf.IMAGE_MODELS.items():
            print(f"  {mid:12s} | {desc}")
        return

    if args.check_gflow:
        status = gf.check_gflow_status(profile=args.profile, verify_online=True)
        print(json.dumps(status, ensure_ascii=False, indent=2))
        sys.exit(0 if status["authenticated"] else 1)

    if not args.title_top and not args.title_accent:
        parser.error("请提供 --title-top 和/或 --title-accent（或使用 --list / --check-gflow）")

    bg_list = [p.strip() for p in args.bg.split(",") if p.strip()] if args.bg else []
    target_styles = (
        BATCH_GROUPS[args.batch]
        if args.batch
        else [select_style(args.title_top + args.title_accent, args.track, bool(args.ref)) if args.style == "auto" else args.style]
    )

    if args.print_prompt:
        for st in target_styles:
            pr = gf.compile_prompt(
                style=st,
                title_top=args.title_top,
                title_accent=args.title_accent,
                subtitle=args.subtitle,
                sticker=args.sticker,
                seal=args.seal,
                scene=args.scene,
                track=args.track,
                mode=args.mode,
                character=args.character,
                has_ref=bool(args.ref),
            )
            print(f"--- [{st} / {args.mode}] ---\n{pr}\n")
        return

    jobs = [
        {
            "style": st,
            "top": args.title_top,
            "accent": args.title_accent,
            "subtitle": args.subtitle,
            "sticker": args.sticker,
            "seal": args.seal,
            "scene": args.scene,
            "track": args.track,
            "bg_list": bg_list,
            "motif": args.motif,
        }
        for st in target_styles
    ]

    try:
        reports = run_jobs(
            jobs=jobs,
            out_dir=Path(args.out),
            use_gflow=args.gflow,
            mode=args.mode,
            model=args.model,
            count=args.count,
            refs=args.ref,
            character=args.character,
            project=args.project,
            profile=args.profile,
            upscale=args.upscale,
            allow_fallback=not args.no_fallback,
        )
        print(f"\n全部完成！共生成 {len(reports)} 套封面（含 3:4 封面 / 16:9 首帧 / 缩略图 / 选图画廊）：{Path(args.out).resolve()}")
    except (ValueError, RuntimeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
