"""Render Markdown to inline-styled WeChat HTML and a local preview."""
import argparse, base64, html, json, re, shutil
from pathlib import Path
from io import BytesIO
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from PIL import Image, ImageOps
if __package__:
    from .headings import style_chapters
else:
    from headings import style_chapters
ROOT = Path(__file__).resolve().parents[1]
ST = json.loads((ROOT/'templates/styles.json').read_text(encoding='utf-8'))
THEME = '日日有欢喜 · 人文手记'

def data_url(path):
    mime = 'image/png' if path.suffix.lower()=='.png' else 'image/jpeg'
    return f'data:{mime};base64,'+base64.b64encode(path.read_bytes()).decode('ascii')

def render(source, out, *, keep_headings=False):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True,exist_ok=True); assets=out/'images'; assets.mkdir(exist_ok=True)
    md=MarkdownIt('commonmark', {'html':False}).enable('table')
    raw=source.read_text(encoding='utf-8-sig')
    soup=BeautifulSoup(md.render(raw),'html.parser')
    h=soup.find('h1')
    if not h: raise ValueError('原稿必须包含一级标题 # 标题')
    title=h.get_text(); h.extract()
    if soup.find('h1'): raise ValueError('只支持一个文章一级标题')
    if '我是李小白，持续记录一个普通人' in soup.get_text() or 'THANKS FOR READING' in soup.get_text(): raise ValueError('原稿似乎已有固定页脚，请去重后重新渲染')
    for p in soup.find_all('p'):
        p['style']=ST['p']
        children=[c for c in p.contents if str(c).strip()]
        if len(children)==1 and getattr(children[0],'name',None)=='strong': p['style']=ST['quote']
    for tag in ('h2','ul','ol','li','strong','table','th','td'):
        for el in soup.find_all(tag): el['style']=ST[tag]
    style_chapters(soup, ST['number'], keep=keep_headings)
    for el in soup.find_all(['h3','h4']): el['style']=ST['h2'].replace('font-size:20px','font-size:18px')
    for el in soup.find_all('blockquote'): el['style']='margin:22px 0 26px;padding:12px 14px;border-left:3px solid #687D60;background:#EDEFE5;'
    for table in soup.find_all('table'):
        cells=table.find_all('tr')[0].find_all(['th','td']); n=len(cells)
        if n>2: print('注意：宽表需要人工手机端验收。')
        for row in table.find_all('tr'):
            for i,cell in enumerate(row.find_all(['th','td'],recursive=False)):
                cell['style']=re.sub(r'width:32%;','',ST[cell.name])+'overflow-wrap:anywhere;word-break:break-word;'+('width:32%;' if i==0 and n==2 else '')
    for i,img in enumerate(soup.find_all('img'),1):
        path=source.parent/img['src']; dest=assets/f'illustration-{i:02d}.jpg'
        if not path.is_file(): raise FileNotFoundError(f'图片不存在或不是本地文件: {path}')
        with Image.open(path) as im:
            im=ImageOps.exif_transpose(im); im.thumbnail((1400,1400)); im.convert('RGB').save(dest,quality=85,optimize=True)
        img['src']=data_url(dest); img['style']=ST['image']; img.attrs.pop('width',None); img.attrs.pop('height',None)
        if img.parent.name=='p': img.parent['style']=ST['image_p']
    shutil.copyfile(ROOT/'assets/cta-icons.png',assets/'cta-icons.png')
    footer=(ROOT/'templates/footer.html').read_text(encoding='utf-8').replace('__CTA_IMAGE__',data_url(assets/'cta-icons.png'))
    inner=str(soup)+footer
    body=f'<section id="wechat-body" style="{html.escape(ST["root"],quote=True)}">{inner}</section>'
    (out/'wechat.html').write_text(body,encoding='utf-8')
    preview=(ROOT/'templates/preview.html').read_text(encoding='utf-8').replace('__TITLE__',html.escape(title)).replace('__THEME__',THEME).replace('__BODY__',inner)
    (out/'preview.html').write_text(preview,encoding='utf-8')
    print(f'生成 {out}/preview.html、wechat.html 和 images/')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('source'); parser.add_argument('--out-dir',default='out')
    parser.add_argument('--keep-headings', action='store_true', help='保留原有章节标记，不补编号')
    args=parser.parse_args()
    render(args.source, args.out_dir, keep_headings=args.keep_headings)
