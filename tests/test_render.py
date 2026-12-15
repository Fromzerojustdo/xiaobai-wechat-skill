import sys, tempfile, unittest
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from render import render
class RenderTest(unittest.TestCase):
    def test_layout(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d); render(ROOT/'examples/demo.md',out)
            s=BeautifulSoup((out/'wechat.html').read_text(),'html.parser')
            self.assertIsNone(s.find('script')); self.assertIsNone(s.find('h1'))
            self.assertEqual(len(s.find_all('table')),1)
            self.assertIn('把时间留给真正值得的事情。',s.get_text())
            self.assertIn('AI时代如何成长·小白田野日记',s.get_text())
            self.assertNotIn('日日有欢喜',s.get_text())
            cta=s.select_one('.renwen-cta'); self.assertIsNone(cta.find('table'))
            self.assertEqual(len(cta.find_all('img')),1); self.assertIn('max-width:100%',cta.img['style']); self.assertIn('height:auto',cta.img['style'])
            self.assertIn('点赞',cta.img['alt']); self.assertIn('收藏',cta.img['alt']); self.assertTrue((out/'images/cta-icons.png').exists())
            self.assertIn('浅色预览',(out/'preview.html').read_text())
    def test_missing_image(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.md'; p.write_text('# 标题\n\n![图](absent.png)',encoding='utf8')
            with self.assertRaises(FileNotFoundError): render(p,Path(d)/'out')
if __name__=='__main__': unittest.main()
