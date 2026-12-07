#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v5.0 · Google Flow (gflow-cli) 生图桥接与 Prompt 编译器
========================================================================
支持 Google Flow 图像模型（0 Veo 积分，走每日免费图片配额）：
  - nano2      : Nano Banana 2.1（默认，快、质感稳、构图准）
  - nano-pro   : Nano Banana Pro（画质与图文融合天花板，推荐 direct 原生海报直出）
  - nano2-lite : Nano Banana 2 Lite（轻量极速试稿）

支持两大模式：
  - hybrid (默认): gflow 生成 3:4 定制无字底图 / 手绘小人 / 电影剧照 / 工作室实景摄影，
                   再交由本地 Chrome 引擎精准叠加居中中文大字（100% 零崩字 + 严守 16:9 安全区）。
  - direct       : 由 Nano Banana Pro / 2.1 一步原生直出图文融合的 3:4 院线/抖音海报，
                   再经本地脚本统一做 16:9 居中首帧裁切、缩略图与选图画廊打包。

特性：
  - 支持 --ref 参考图（i2i 实景人物融图 / 风格迁移）与 --character @Name 锁定角色
  - 支持 --count 1~4 批量抽卡选图与 --upscale 2k 免费高清放大
  - 无 gflow 或未登录时自动导出 Prompt 并优雅降级，绝不阻断离线开源用户

出品方：袁六伟 · 台州汇芯（公众号/视频号：袁六伟）｜ MIT License
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

IMAGE_MODELS = {
    "nano2": "Nano Banana 2.1（默认 · 快速高质 · 0 Veo积分）",
    "nano-pro": "Nano Banana Pro（顶级电影质感与图文融合 · 0 Veo积分）",
    "nano2-lite": "Nano Banana 2 Lite（轻量极速试稿 · 0 Veo积分）",
}

DEFAULT_HYBRID_MODEL = "nano2"
DEFAULT_DIRECT_MODEL = "nano-pro"


@dataclass
class GflowResult:
    ok: bool
    mode: str
    model: str
    prompt: str
    files: list[str] = field(default_factory=list)
    media_ids: list[str] = field(default_factory=list)
    project_id: str | None = None
    route: str | None = None
    upscaled_files: list[str] = field(default_factory=list)
    error_message: str = ""
    next_action: str = ""
    charged: str = "no"
    raw_response: dict[str, Any] = field(default_factory=dict)


def find_gflow() -> str | None:
    """查找本机 gflow 可执行文件。"""
    candidates = [
        os.environ.get("GFLOW_BIN", ""),
        shutil.which("gflow") or "",
        str(Path.home() / ".local/bin/gflow"),
        "/opt/homebrew/bin/gflow",
        "/usr/local/bin/gflow",
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return cand
    return None


def check_gflow_status(profile: str | None = None, verify_online: bool = False) -> dict[str, Any]:
    """检测本机 gflow 安装与登录态。verify_online=False 时秒级检查，不阻塞网络。"""
    bin_path = find_gflow()
    if not bin_path:
        return {
            "installed": False,
            "authenticated": False,
            "bin": None,
            "message": (
                "未检测到 gflow-cli。如需启用 Google Flow (Nano Banana) 免费生图，"
                "请先安装 gflow-cli 并执行 `gflow auth login --browser chrome`；"
                "未安装也可继续使用本地离线渲染或手动传入 `--bg`。"
            ),
        }

    if not verify_online:
        return {
            "installed": True,
            "authenticated": True,
            "bin": bin_path,
            "message": f"已检测到 gflow CLI：{bin_path}",
        }

    cmd = [bin_path, "auth", "status"]
    if profile:
        cmd += ["--profile", profile]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        ok = proc.returncode == 0
        m = re.search(r"verified as ([^\s.]+\@[^\s.]+(?:\.[^\s.]+)+)", out)
        email = m.group(1) if m else ""
        return {
            "installed": True,
            "authenticated": ok,
            "bin": bin_path,
            "email": email,
            "message": (
                f"gflow 已登录：{email or '会话有效'}"
                if ok
                else "gflow 已安装但未登录或会话过期，请执行：gflow auth login --browser chrome"
            ),
        }
    except Exception as exc:
        return {
            "installed": True,
            "authenticated": False,
            "bin": bin_path,
            "message": f"检测 gflow 登录态失败：{exc}",
        }


def infer_scene_from_title(title: str, style: str, track: str = "") -> str:
    """当用户未显式传入 --scene 时，按标题与风格自动推导强视觉隐喻场景（英文描述）。"""
    text = f"{title} {track}".lower()

    if style == "white-cartoon":
        if any(k in text for k in ["workbuddy", "自动化", "工作流", "agent", "效率", "摸鱼", "教程", "学会"]):
            return (
                "a relaxed smiling creator sipping warm coffee in an office chair while a cute little "
                "friendly AI robot furiously types on a laptop with energetic spark lines and floating gears"
            )
        if any(k in text for k in ["生命", "120岁", "健康", "医疗", "细胞", "长寿"]):
            return (
                "a cheerful energetic silver-haired scientist wearing stylish sunglasses holding up a glowing "
                "golden DNA test tube with tiny sparkle stars around"
            )
        if any(k in text for k in ["赚钱", "商单", "客户", "公司", "副业", "变现", "老板"]):
            return (
                "a confident smiling solo founder sitting calmly at a tidy desk while tiny cute robot assistants "
                "deliver neat glowing project folders and rising chart cards"
            )
        return (
            "a witty expressive comic character leaning forward with a lightbulb moment, pointing at a clean "
            "minimalist floating glowing core with playful dynamic motion lines"
        )

    if style == "editorial-portrait":
        return (
            "an authentic high-end editorial studio portrait of the mentor from the reference image in a dark "
            "charcoal minimalist crew-neck sweater, seated at a dark walnut studio desk with a subtle unbranded "
            "silver laptop and matte black condenser microphone softly out of focus in the foreground"
        )

    if style == "cinema-calligraphy":
        if any(k in text for k in ["山河", "灯火", "夜景", "城市", "星火", "归途", "中国"]):
            if any(k in text for k in ["手温", "面", "烟火", "厨房", "匠"]):
                return (
                    "Zhang Yimou humanistic documentary 35mm cinema still, warm weathered artisan hands kneading dough "
                    "with fine golden flour dust floating in dramatic warm amber backlight against a deep dark kitchen shadow"
                )
            return (
                "Zhang Yimou theatrical 35mm documentary still, breathtaking golden-hour night aerial view of glittering "
                "warm amber city highways, winding rivers, and thousands of glowing residential lights across misty mountain ridges"
            )
        if any(k in text for k in ["年度", "烟火", "手温", "人间", "回家", "时代"]):
            return (
                "Zhang Yimou humanistic documentary 35mm cinema still, warm weathered artisan hands kneading dough "
                "with fine golden flour dust floating in dramatic warm amber backlight against a deep dark kitchen shadow"
            )
        if any(k in text for k in ["历史", "战争", "赤壁", "三国", "英雄", "王朝", "江湖", "古"]):
            return (
                "epic Chinese historical cinema 35mm film still, blazing ancient wooden warships on a misty dark "
                "river at night, glowing crimson firelight and drifting embers illuminating swirling ink-like smoke"
            )
        if any(k in text for k in ["慢", "人生", "哲学", "孤独", "治愈", "山", "海"]):
            return (
                "poetic Chinese cinema wide still, a solitary glowing lantern on a misty dark mountain ridge overlooking "
                "a sea of clouds at blue-hour dusk, warm amber glow piercing deep indigo twilight"
            )
        return (
            "Zhang Yimou theatrical 35mm documentary still, breathtaking golden-hour night aerial view of glittering "
            "warm amber city highways and thousands of glowing residential lights winding through deep obsidian night"
        )

    if style == "cinema-triptych":
        return (
            "epic Chinese documentary 35mm cinema visual: aerospace rocket lifting off through dramatic golden-orange "
            "plumes of smoke into a deep twilight sky over the Gobi desert"
        )

    if any(k in text for k in ["生命", "120岁", "蛋白", "dna", "基因", "细胞", "医学", "科学"]):
        return (
            "a young human hand and a sleek translucent precision bionic robotic hand gently holding a luminous "
            "warm-golden glowing biological cell sphere suspended in mid-air, dark teal bokeh background"
        )
    if any(k in text for k in ["火箭", "航天", "宇宙", "星空", "物理", "地球", "深空"]):
        return (
            "a dramatic low-angle IMAX cinema shot of a towering silver orbital rocket igniting golden-amber fire "
            "plumes against a vast deep twilight sky with drifting dust and volumetric light"
        )
    if any(k in text for k in ["隧道", "火灾", "安全", "事故", "地震", "救援", "真相"]):
        return (
            "dramatic investigative documentary cinematography, moody atmospheric deep dark tunnel receding into "
            "hazy volumetric rescue light beams, high-contrast cold teal shadows and distant warm amber glow"
        )
    if any(k in text for k in ["workbuddy", "软件", "教程", "工作流", "代码", "ai", "agent", "模型", "工具"]):
        return (
            "ultra-sleek dark futuristic sculptural glass and brushed titanium modular workflow prism hovering in "
            "deep obsidian studio lighting, subtle warm crimson and golden refraction rays, minimalist macro art"
        )
    if any(k in text for k in ["商业", "一人公司", "破局", "老板", "赚钱", "品牌", "复盘", "经济"]):
        return (
            "minimalist editorial architectural still life in dramatic chiaroscuro, a sculptural crimson geometric "
            "monolith emerging from dark obsidian mist with warm rim lighting, Fortune magazine cover aesthetic"
        )
    if any(k in text for k in ["心理", "认知", "偏差", "焦虑", "人性", "思维", "大脑"]):
        return (
            "surreal editorial conceptual art photograph, a luminous crystalline prism refracting a single sharp "
            "beam of golden light across a dark textured slate space, poetic visual metaphor for perception"
        )
    if any(k in text for k in ["人文", "历史", "哲学", "庄子", "苏轼", "东方"]):
        return (
            "authentic East Asian traditional ink wash painting on warm aged xuan rice paper, misty distant mountain "
            "silhouettes in deep sumi ink with a restrained vermilion red sun seal glow, generous serene empty space"
        )
    return (
        "ultra-photorealistic 35mm cinema concept still, dramatic sculptural obsidian and brushed gold centerpiece "
        "illuminated by volumetric amber light rays against deep moody dark negative space"
    )


def build_triptych_scenes(title: str, custom_scene: str = "", track: str = "") -> list[str]:
    """为三联电影海报生成 3 张互补叙事分镜的底图 Prompt 场景（上宏大 / 中微距人文 / 下远景夜色）。"""
    if custom_scene and "|" in custom_scene:
        parts = [p.strip() for p in custom_scene.split("|") if p.strip()]
        if len(parts) >= 3:
            return parts[:3]
    base = custom_scene.strip() if custom_scene else infer_scene_from_title(title, "cinema-triptych", track)
    text = f"{title} {track}".lower()
    if any(k in text for k in ["ai", "科技", "未来", "工作流", "workbuddy", "模型"]):
        return [
            f"{base}, sweeping wide-angle cinematic horizontal composition, dramatic lighting",
            "macro close-up 85mm cinema shot of human fingers hovering over a glowing minimalist dark glass desk with warm amber light rays, deep moody shadows",
            "breathtaking night aerial cinema view of a futuristic illuminated metropolis grid glowing in warm amber and crimson against obsidian night",
        ]
    return [
        f"{base}, sweeping dramatic epic wide-angle cinema shot, golden smoke and twilight sky",
        "intimate warm 85mm macro documentary shot of weathered craftsman hands working gently with warm golden dust motes in dramatic side light, dark shadowy center",
        "sweeping night aerial 35mm cinema view of thousands of warm glowing city highway lights and residential windows across deep dark night",
    ]


def compile_prompt(
    style: str,
    title_top: str,
    title_accent: str,
    subtitle: str = "",
    sticker: str = "",
    seal: str = "",
    scene: str = "",
    track: str = "",
    mode: str = "hybrid",
    character: str = "",
    has_ref: bool = False,
) -> str:
    """
    将标题、风格与模式编译为 Google Flow (Nano Banana) 专用高成功率 Prompt。
    - hybrid 模式：强制 STRICTLY NO TEXT，精控构图与文字呼吸留白区。
    - direct 模式：让 Nano Banana Pro / 2.1 原生融字排版，强约束中央 16:9 安全区。
    """
    full_title = f"{title_top} {title_accent}".strip()
    visual_subject = scene.strip() if scene.strip() else infer_scene_from_title(full_title, style, track)
    char_prefix = f"Featuring {character.strip()}, " if character.strip() else ""
    ref_clause = (
        "Using the provided reference image, preserve the exact identity, key visual traits and texture naturally "
        "integrated into the scene (never look like a pasted cutout). "
        if has_ref
        else ""
    )

    if mode == "direct":
        # 原生海报直出模式：由 Nano Banana Pro / 2.1 一步渲染图文融合 3:4 封面
        style_art_dir = {
            "cinema-calligraphy": (
                "Theatrical Chinese prestige documentary movie poster (Zhang Yimou aesthetic). "
                "Render the main Chinese title in expressive bold white-and-warm-gold Chinese brush calligraphy "
                f"with subtle golden light spill and a small traditional vermilion red square seal stamp '{seal or '汇芯'}' beside it."
            ),
            "cinema-sticker": (
                "High-CTR Douyin viral science & documentary vertical poster. "
                f"Place a tilted bright yellow sticker badge '{sticker or '深度实测'}' just above ultra-bold clean white "
                "Chinese sans-serif typography with crisp cinematic drop shadow, zero card borders."
            ),
            "white-cartoon": (
                "Viral Chinese Douyin 300k-likes editorial cartoon cover on PURE SOLID #FFFFFF WHITE background. "
                "Upper-middle center features ultra-bold black solid Chinese sans-serif top line and thick black-outlined "
                "hollow bold bottom line; lower 35% features the charming bold-black-outline flat cartoon illustration."
            ),
            "cinema-3d": (
                "IMAX dark 3D conceptual sci-fi poster. Ultra-bold centered white first line and luminous metallic "
                "warm-gold second line integrated naturally with atmospheric rim lighting and dark vignette."
            ),
            "editorial-portrait": (
                "High-end editorial studio portrait video cover (Sony A7S III 35mm f/1.4). Person naturally positioned "
                "in upper-center, clean dark sweater area across the middle-lower chest holds ultra-bold warm gold "
                "and pure white frameless Chinese typography, NEVER covering the face."
            ),
            "cinema-triptych": (
                "Three-panel horizontal split theatrical movie poster stacked vertically (triptych) with thin dark seams. "
                "Centered across the middle panel sits bold luminous white-gold Chinese brush calligraphy title and a "
                f"small vermilion red seal '{seal or '年度'}'."
            ),
            "neon-dark": (
                "Ultra-minimalist pitch-black poster with subtle emerald-lime ambient glow behind electric neon "
                "lime-yellow (#D9FF2A) and pure white ultra-bold centered Chinese typography."
            ),
            "soft-gradient": (
                "Fresh airy sky-blue to soft lavender gradient poster with ultra-bold charcoal black first line "
                "and crimson red (#C8102E) second line centered cleanly."
            ),
            "ink": (
                "East Asian minimalist sumi ink wash poster on warm xuan rice paper with vermilion red sun accent "
                "and refined Chinese serif / brush calligraphy centered cleanly."
            ),
        }.get(
            style,
            "High-impact modern editorial vertical poster with refined Chinese typography integrated harmoniously with the artwork.",
        )

        sub_line = f' Subtitle line below in smaller clean Chinese text: "{subtitle.strip()}".' if subtitle.strip() else ""
        return (
            f"Design a stunning 3:4 vertical video cover poster (1080x1440 composition). {ref_clause}{char_prefix}"
            f"Visual scene: {visual_subject}. "
            f"Art & typography direction: {style_art_dir} "
            f'Exact Chinese text to render accurately with ZERO typos or extra garbled characters — '
            f'Line 1: "{title_top.strip()}", Line 2: "{title_accent.strip()}".{sub_line} '
            "CRITICAL SAFE-ZONE LAYOUT: Compose ONE single unified continuous full-bleed photograph (never split or duplicate "
            "the subject unless triptych style is explicitly requested). Keep ALL text strictly horizontally and vertically "
            "centered in the middle safe zone of the canvas (with generous margins on all sides) so a center 16:9 widescreen "
            "crop displays 100% of the typography cleanly without cutting off a single character. "
            "Zero UI frames, zero horizontal bars, zero watermarks, ultra-sharp print-grade poster finish."
        )

    # hybrid 模式：只画无字高审美底图，确保文字叠加区通透、不压主体、不压脸
    if style == "white-cartoon":
        return (
            f"Generate a 3:4 vertical ultra-clean flat editorial cartoon illustration on a PURE SOLID WHITE background (#FFFFFF). "
            f"{ref_clause}{char_prefix}"
            "CRITICAL COMPOSITION: The top 62% of the canvas MUST be 100% completely empty pure white space (#FFFFFF) "
            "with zero objects, zero shading, and zero gradients, reserved strictly for bold centered typography. "
            f"In the bottom 34% centered horizontally, draw a super charming, witty, expressive viral Douyin-style "
            f"bold-black-outline cartoon illustration of {visual_subject}. "
            "Thick clean hand-drawn black ink outlines, crisp flat red/yellow/sky-blue color accents, seamless pure #FFFFFF edges. "
            "STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO SPEECH BUBBLES, NO WATERMARKS."
        )

    if style == "editorial-portrait":
        return (
            f"Generate a 3:4 vertical authentic high-end editorial studio photograph (Sony A7S III, 35mm f/1.4 shallow "
            f"depth of field, warm key light with subtle cinematic rim light). {ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "CRITICAL COMPOSITION: Position the subject's head and shoulders naturally in the upper-center frame "
            "(face comfortably between 14% and 42% from top), leaving the chest and lower-middle area (48% to 74% from top) "
            "dressed in clean uncluttered dark matte charcoal fabric so centered typography sits cleanly without ever covering the face. "
            "Real physical environment lighting, zero cutout edges. "
            "STRICTLY NO TEXT, NO LOGOS, NO LETTERS, NO WATERMARKS."
        )

    if style == "cinema-calligraphy":
        return (
            f"Generate a 3:4 vertical theatrical Chinese cinema 35mm film still (Arri Alexa, anamorphic subtle grain, "
            f"Zhang Yimou warm-amber and deep-obsidian chiaroscuro lighting). {ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "CRITICAL COMPOSITION: Single continuous full-bleed photograph with smooth natural shadow falloff in the center "
            "and hero illuminated visual details balanced in the lower or surrounding frame, so luminous centered calligraphy "
            "reads cleanly with strong contrast. NO artificial horizontal bars, NO split frames, NO gray haze. "
            "STRICTLY NO TEXT, NO CALLIGRAPHY, NO SEALS, NO LETTERS, NO NUMBERS, NO WATERMARKS."
        )

    if style == "cinema-triptych":
        return (
            f"Generate a 16:9 horizontal cinematic 35mm documentary film still (Arri Alexa, dramatic natural contrast). "
            f"{ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "Rich atmospheric lighting, crisp cinema textures, balanced horizontal framing with clean moody mid-tones. "
            "STRICTLY NO TEXT, NO SUBTITLES, NO LETTERS, NO LOGOS, NO WATERMARKS."
        )

    if style in ("cinema-sticker", "cinema-3d", "sculpture"):
        return (
            f"Generate a 3:4 vertical ultra-photorealistic cinematic concept still / 3D dark studio artwork. "
            f"{ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "Dramatic deep obsidian and dark teal studio atmosphere, volumetric light rays, razor-sharp hero micro-texture, "
            "seamless continuous lighting from top to bottom with smooth natural dark negative space around the center so "
            "centered white/gold typography pops cleanly. STRICTLY NO horizontal stripes, NO dark rectangular overlays, "
            "NO TEXT, NO LETTERS, NO NUMBERS, NO UI OVERLAYS, NO WATERMARKS."
        )

    if style == "ink":
        return (
            f"Generate a 3:4 vertical authentic East Asian sumi ink wash artwork on warm aged xuan rice paper (#F2ECDF). "
            f"{ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "Generous serene empty rice paper negative space across the central middle band (35% to 68% from top) "
            "for centered typography, with expressive misty ink mountains near the bottom edge and a delicate vermilion accent above. "
            "STRICTLY NO TEXT, NO CALLIGRAPHY, NO SEALS, NO LETTERS, NO WATERMARKS."
        )

    if style in ("swiss", "signal", "soft-gradient"):
        return (
            f"Generate a 3:4 vertical minimalist high-taste modern graphic art background on warm light paper / airy pastel surface. "
            f"{ref_clause}{char_prefix}"
            f"Scene: {visual_subject}. "
            "Keep the central middle band (36% to 68% from top) ultra-clean and light for dark high-contrast typography, "
            "placing geometric or editorial visual accents cleanly along the top and bottom thirds. "
            "STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO WATERMARKS."
        )

    # editorial / contrast / neon-dark 及兜底
    return (
        f"Generate a 3:4 vertical ultra-high-contrast editorial dark photography / conceptual poster background. "
        f"{ref_clause}{char_prefix}"
        f"Scene: {visual_subject}. "
        "Deep obsidian dark background with subtle dramatic crimson or warm amber rim lighting, keeping the center "
        "typography zone (38% to 68% from top) clean, dark, and uncluttered. "
        "STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO WATERMARKS."
    )


def _extract_json_from_stdout(stdout: str) -> dict[str, Any]:
    """容错解析 gflow --json 的输出（可能前置少量提示日志）。"""
    text = (stdout or "").strip()
    if not text:
        return {}
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else {"data": data}
    except json.JSONDecodeError:
        pass
    # 从最后一个 '{' 尝试向后找合法 JSON 对象
    starts = [m.start() for m in re.finditer(r"\{", text)]
    for pos in reversed(starts):
        try:
            data = json.loads(text[pos:])
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            continue
    return {"raw_stdout": text}


def _collect_files_and_ids(payload: Any, fallback_dir: Path, before_files: set[Path]) -> tuple[list[str], list[str]]:
    """从 gflow JSON 响应递归提取生成图片路径与 media_id，并以目录增量作兜底。"""
    files: list[str] = []
    media_ids: list[str] = []

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                kl = k.lower()
                if kl in ("file", "path", "local_path", "output_file", "saved_path") and isinstance(v, str):
                    if Path(v).is_file() and v not in files:
                        files.append(v)
                elif kl in ("files", "paths", "saved_files", "output_files") and isinstance(v, list):
                    for item in v:
                        if isinstance(item, str) and Path(item).is_file() and item not in files:
                            files.append(item)
                        else:
                            walk(item)
                elif kl in ("media_id", "mediaid", "id") and isinstance(v, str):
                    if re.fullmatch(r"[0-9a-fA-F-]{32,36}", v) and v not in media_ids:
                        media_ids.append(v)
                elif kl in ("media_ids", "completed_media_ids") and isinstance(v, list):
                    for item in v:
                        if isinstance(item, str) and item not in media_ids:
                            media_ids.append(item)
                else:
                    walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(payload)

    # 兜底：检查输出目录新增的图片文件
    if not files and fallback_dir.exists():
        after = {
            p for p in fallback_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
        }
        new_files = sorted(after - before_files, key=lambda p: p.stat().st_mtime)
        files = [str(p) for p in new_files]

    return files, media_ids


def generate_image(
    prompt: str,
    out_dir: Path,
    model: str = DEFAULT_HYBRID_MODEL,
    aspect: str = "3:4",
    count: int = 1,
    refs: list[str] | None = None,
    project: str | None = None,
    profile: str | None = None,
    upscale: str | None = None,
    mode: str = "hybrid",
    timeout: int = 240,
) -> GflowResult:
    """
    调用本地 gflow CLI 生成图片（t2i 或 i2i），严格遵守不盲目重发原则。
    """
    bin_path = find_gflow()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    # 保存本次 Prompt，便于复盘或离线复现
    (out_dir / "gflow_prompt.txt").write_text(prompt, encoding="utf-8")

    if not bin_path:
        return GflowResult(
            ok=False,
            mode=mode,
            model=model,
            prompt=prompt,
            error_message=(
                "未检测到 gflow CLI。Prompt 已保存至 "
                f"{out_dir / 'gflow_prompt.txt'}；可安装 gflow-cli 后重试或使用离线渲染。"
            ),
            next_action="install_gflow",
        )

    valid_refs = [str(Path(r).resolve()) if Path(r).exists() else r for r in (refs or []) if r]
    is_i2i = len(valid_refs) > 0
    subcmd = "i2i" if is_i2i else "t2i"

    cmd = [
        bin_path,
        "image",
        subcmd,
        prompt,
        "--model",
        model,
        "--aspect",
        aspect,
        "-n",
        str(max(1, min(4, int(count)))),
        "--out",
        str(out_dir),
        "--json",
    ]
    for r in valid_refs:
        cmd += ["--ref", r]
    if project:
        cmd += ["--project", project]
    if profile:
        cmd += ["--profile", profile]

    before_files = {
        p for p in out_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    }

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return GflowResult(
            ok=False,
            mode=mode,
            model=model,
            prompt=prompt,
            error_message=f"gflow 生图超时（>{timeout}s）。请先执行 `gflow generations list images` 核对是否已生成，勿盲目重发。",
            next_action="reconcile",
            charged="maybe",
        )
    except Exception as exc:
        return GflowResult(
            ok=False,
            mode=mode,
            model=model,
            prompt=prompt,
            error_message=f"调用 gflow 失败：{exc}",
            next_action="fix_input",
        )

    payload = _extract_json_from_stdout(proc.stdout)
    files, media_ids = _collect_files_and_ids(payload, out_dir, before_files)
    project_id = payload.get("project_id") or payload.get("project")
    route = payload.get("route")

    if proc.returncode != 0 and not files:
        err = payload.get("error") if isinstance(payload.get("error"), dict) else payload
        detail = (
            err.get("detail")
            or err.get("title")
            or err.get("message")
            or (proc.stderr or proc.stdout or "").strip()[:400]
            or f"gflow 返回错误码 {proc.returncode}"
        )
        hint = err.get("remediation_hint") or ""
        next_action = str(err.get("next_action") or "")
        charged = str(err.get("charged") or "no")
        msg = f"{detail}" + (f"（建议：{hint}）" if hint else "")
        return GflowResult(
            ok=False,
            mode=mode,
            model=model,
            prompt=prompt,
            media_ids=media_ids,
            project_id=project_id,
            route=route,
            error_message=msg,
            next_action=next_action,
            charged=charged,
            raw_response=payload,
        )

    upscaled_files: list[str] = []
    if upscale in ("2k", "4k") and media_ids:
        up_dir = out_dir / f"upscale_{upscale}"
        up_dir.mkdir(parents=True, exist_ok=True)
        for mid in media_ids:
            up_before = set(up_dir.rglob("*"))
            up_cmd = [bin_path, "image", "upscale", mid, "--scale", upscale, "--out", str(up_dir), "--json"]
            if project_id:
                up_cmd += ["--project", str(project_id)]
            if profile:
                up_cmd += ["--profile", profile]
            try:
                up_proc = subprocess.run(up_cmd, capture_output=True, text=True, timeout=180)
                up_payload = _extract_json_from_stdout(up_proc.stdout)
                up_f, _ = _collect_files_and_ids(up_payload, up_dir, up_before)
                upscaled_files.extend(up_f)
            except Exception:
                # 放大失败不影响原图交付
                pass

    return GflowResult(
        ok=len(files) > 0,
        mode=mode,
        model=model,
        prompt=prompt,
        files=upscaled_files if upscaled_files else files,
        media_ids=media_ids,
        project_id=project_id,
        route=route,
        upscaled_files=upscaled_files,
        error_message="" if files else "gflow 执行完成但未发现输出图片文件",
        raw_response=payload,
    )
