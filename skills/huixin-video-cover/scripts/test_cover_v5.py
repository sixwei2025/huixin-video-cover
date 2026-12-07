#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汇芯视频封面工坊 v5.0 自动化测试（离线渲染、安全区校验、gflow 桥接与双模式管线）
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gflow_bridge as gf  # noqa: E402
import render_cover_v5 as v5  # noqa: E402


class CoverV5Tests(unittest.TestCase):
    def test_style_selection_and_track_priority(self):
        cases = [
            ("中国2026手温与星火", "", False, "cinema-calligraphy"),
            ("WorkBuddy保姆级教程", "", False, "white-cartoon"),
            ("AI会帮你活到120岁", "", False, "cinema-sticker"),
            ("AI工具横评", "", False, "contrast"),
            ("一人公司如何破局", "", False, "editorial"),
            ("WorkBuddy实操教程", "个人IP", True, "editorial-portrait"),
            ("AI前沿解读", "人文历史", False, "cinema-calligraphy"),
        ]
        for title, track, has_ref, expected in cases:
            with self.subTest(title=title, track=track, has_ref=has_ref):
                self.assertEqual(v5.select_style(title, track, has_ref), expected)

    def test_copy_limit_and_portrait_guard(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "blocked"
            with self.assertRaises(ValueError):
                v5.run_jobs([{"style": "white-cartoon", "top": "这是一段超过十五字上限的标题", "accent": "还在继续"}], out)
            self.assertFalse(out.exists())

            with self.assertRaises(ValueError):
                v5.run_jobs(
                    [{"style": "editorial-portrait", "top": "WorkBuddy", "accent": "实操教程"}],
                    out,
                    use_gflow=True,
                )
            self.assertFalse(out.exists())

    def test_prompt_compiler_hybrid_and_direct(self):
        p_hybrid = gf.compile_prompt(
            style="white-cartoon",
            title_top="逼自己一周学会",
            title_accent="WorkBuddy",
            mode="hybrid",
        )
        self.assertIn("STRICTLY NO TEXT", p_hybrid)
        self.assertIn("#FFFFFF", p_hybrid)

        p_direct = gf.compile_prompt(
            style="cinema-calligraphy",
            title_top="中国2026",
            title_accent="手温与星火",
            seal="年度",
            mode="direct",
        )
        self.assertIn("手温与星火", p_direct)
        self.assertIn("16:9", p_direct)

    def test_offline_render_all_new_styles_and_portability(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            jobs = [
                {"style": "cinema-calligraphy", "top": "中国2026", "accent": "手温与星火", "seal": "年度"},
                {"style": "cinema-triptych", "top": "中国2026", "accent": "手温与星火", "seal": "年度"},
                {"style": "cinema-sticker", "top": "AI会帮你", "accent": "活到120岁", "sticker": "科学实锤"},
                {"style": "white-cartoon", "top": "一周学会", "accent": "WorkBuddy"},
                {"style": "neon-dark", "top": "WorkBuddy", "accent": "实战教程"},
                {"style": "soft-gradient", "top": "WorkBuddy", "accent": "保姆级教程"},
            ]
            reports = v5.run_jobs(jobs, out, use_gflow=False)
            self.assertEqual(len(reports), 6)
            for r in reports:
                self.assertTrue(all(c["safe"] for c in r["copy"]), f"越界：{r}")
                with Image.open(out / r["vertical"]) as im:
                    self.assertEqual(im.size, (1080, 1440))
                with Image.open(out / r["opening"]) as im:
                    self.assertEqual(im.size, (1920, 1080))
                with Image.open(out / r["thumb"]) as im:
                    self.assertEqual(im.size, (180, 240))
            for f in out.glob("*.html"):
                self.assertNotIn("/Users/", f.read_text(encoding="utf-8"))
            self.assertTrue((out / "contact-sheet.jpg").is_file())
            self.assertTrue((out / "index.html").is_file())
            qr = json.loads((out / "quality-report.json").read_text(encoding="utf-8"))
            self.assertEqual(qr["version"], "5.0.0")
            self.assertEqual(len(qr["covers"]), 6)

    def test_mocked_gflow_direct_and_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            fake_img = td_path / "fake_nano_pro.jpg"
            Image.new("RGB", (900, 1200), (24, 18, 16)).save(fake_img)

            # Mock direct mode
            out_direct = td_path / "out_direct"
            fake_res = gf.GflowResult(
                ok=True,
                mode="direct",
                model="nano-pro",
                prompt="test prompt",
                files=[str(fake_img)],
                media_ids=["11111111-2222-3333-4444-555555555555"],
            )
            with mock.patch.object(gf, "generate_image", return_value=fake_res):
                reports = v5.run_jobs(
                    [{"style": "cinema-calligraphy", "top": "中国2026", "accent": "手温与星火"}],
                    out_direct,
                    use_gflow=True,
                    mode="direct",
                    model="nano-pro",
                )
            self.assertEqual(len(reports), 1)
            self.assertEqual(reports[0]["mode"], "direct")
            self.assertEqual(reports[0]["model"], "nano-pro")
            self.assertTrue(reports[0]["needs_manual_text_review"])
            with Image.open(out_direct / reports[0]["vertical"]) as im:
                self.assertEqual(im.size, (1080, 1440))
            with Image.open(out_direct / reports[0]["opening"]) as im:
                self.assertEqual(im.size, (1920, 1080))

            # Mock hybrid graceful fallback when gflow missing
            out_fb = td_path / "out_fb"
            fail_res = gf.GflowResult(ok=False, mode="hybrid", model="nano2", prompt="p", error_message="未安装 gflow")
            with mock.patch.object(gf, "generate_image", return_value=fail_res):
                reports_fb = v5.run_jobs(
                    [{"style": "cinema-calligraphy", "top": "中国2026", "accent": "手温与星火"}],
                    out_fb,
                    use_gflow=True,
                    mode="hybrid",
                    allow_fallback=True,
                )
            self.assertEqual(len(reports_fb), 1)
            self.assertEqual(reports_fb[0]["engine"], "local-fallback")


if __name__ == "__main__":
    unittest.main()
