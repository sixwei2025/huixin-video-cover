"""内容匹配、输入保护、可移植交付和实际成图检查。"""
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from render_cover_v4 import select_style, render, ROOT


class CoverTests(unittest.TestCase):
    def test_matching_and_explicit_track_priority(self):
        cases = [('AI正在改写生命','','sculpture'), ('WorkBuddy工作流重构','','swiss'),
                 ('AI工具横评','','contrast'), ('一人公司如何破局','','editorial'),
                 ('幸存者偏差','','signal'), ('慢下来才看得见','人文','ink'),
                 ('AI软件教程','人文','ink')]
        for text,track,expected in cases:
            with self.subTest(text=text,track=track):self.assertEqual(select_style(text,track),expected)

    def test_invalid_copy_fails_before_creating_output(self):
        with tempfile.TemporaryDirectory() as d:
            for top,accent,sub in [('这是一个已经超出十五字的封面标题','还在继续',''),
                                   ('','',''),('十五字的总数','需要包含','所有副标题也都要计算')]:
                output=Path(d)/'not-created'
                with self.assertRaises(ValueError):render([dict(style='swiss',top=top,accent=accent,subtitle=sub)],output)
                self.assertFalse(output.exists())

    def test_real_render_and_portable_html(self):
        with tempfile.TemporaryDirectory() as d:
            reports=render([dict(style='swiss',top='WorkBuddy',accent='工作流重构',bg=str(ROOT/'assets/art/helix.png')),
                            dict(style='ink',top='慢下来',accent='才看得见')],d)
            for r in reports:
                self.assertTrue(all(t['safe'] for t in r['copy']))
                with Image.open(Path(d)/r['vertical']) as im:self.assertEqual(im.size,(1080,1440))
                with Image.open(Path(d)/r['opening']) as im:self.assertEqual(im.size,(1920,1080))
            for f in Path(d).glob('*.html'):
                self.assertNotIn('/Users/',f.read_text())
            self.assertEqual(len(json.loads((Path(d)/'quality-report.json').read_text())['covers']),2)


if __name__ == '__main__':unittest.main()
