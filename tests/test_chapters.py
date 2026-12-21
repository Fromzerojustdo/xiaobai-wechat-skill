import sys
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from render import render


class ChapterTest(unittest.TestCase):
    def page(self, headings, *, keep=False, title='一场雨'):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory) / 'story.md'
            out = src.parent / 'out'
            raw = '# ' + title + ''.join('\n\n## ' + h + '\n\n一段文字。' for h in headings)
            src.write_text(raw, encoding='utf-8')
            render(src, out, keep_headings=keep)
            self.assertEqual(src.read_text(encoding='utf-8'), raw)
            body = BeautifulSoup((out / 'wechat.html').read_text(encoding='utf-8'), 'html.parser')
            preview = BeautifulSoup((out / 'preview.html').read_text(encoding='utf-8'), 'html.parser')
            self.assertEqual(preview.h1.get_text(), title)
            self.assertNotIn(title, body.get_text())
            self.assertEqual(body.select('h2'), preview.select('h2'))
            return body

    def test_four_sections(self):
        page = self.page(['引言', '出发', '迷路', '等雨', '回家', '后记', '作者介绍'])
        self.assertEqual([h.get_text() for h in page.select('h2')],
                         ['引言', '01 出发', '02 迷路', '03 等雨', '04 回家', '后记', '作者介绍'])
        self.assertIn('border-bottom:3px', page.select_one('h2 span')['style'])
        self.assertIn('border-bottom:1px', page.h2['style'])

    def test_mixed_format_and_markup(self):
        page = self.page(['01 **起点**', '转弯', '03、[地图](https://example.org)', '写在最后'])
        self.assertEqual([h.get_text() for h in page.select('h2')],
                         ['01 起点', '02 转弯', '03、地图', '写在最后'])
        self.assertEqual(page.h2.strong.string, '起点')
        self.assertEqual(page.h2.find_next('a')['href'], 'https://example.org')

    def test_conflicting_numbers(self):
        for labels in [['02 先', '后'], ['一、车站', '回家'], ['第十章 到达', '返程']]:
            with self.subTest(labels=labels):
                self.assertEqual([h.text for h in self.page(labels).select('h2')], labels)

    def test_no_numbering(self):
        labels = ['没有编号', '1. 保留', '后记']
        self.assertEqual([h.text for h in self.page(labels, keep=True).select('h2')], labels)

    def test_signatures(self):
        signatures = ['署名：小雨', '作者：小雨', '文/小雨', '落款']
        page = self.page(['出发', *signatures, '回家'])
        self.assertEqual([h.text for h in page.select('h2')],
                         ['01 出发', *signatures, '02 回家'])

    def test_existing_labels(self):
        page = self.page(['01', '02｜车站', '回家'])
        self.assertEqual([h.text for h in page.select('h2')], ['01', '02｜车站', '03 回家'])
        for first in ['一', '二｜车站', '01-车站', '001 车站', '01.1 车站']:
            with self.subTest(first=first):
                labels = [first, '返程']
                self.assertEqual([h.text for h in self.page(labels).select('h2')], labels)

    def test_title_and_numeric_content(self):
        page = self.page(['7小时以后', '12:30 的车', '2026 年', '3.5 千米'],
                         title='每一次绕路都像是一次意外的旅行 & 新发现')
        self.assertEqual([h.text for h in page.select('h2')],
                         ['01 7小时以后', '02 12:30 的车', '03 2026 年', '04 3.5 千米'])
