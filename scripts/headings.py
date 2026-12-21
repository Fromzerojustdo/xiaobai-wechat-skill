"""Style chapter labels without flattening inline Markdown."""
import re

EXTRA = re.compile(
    r'^文[/／]|^(?:前言|序|序言|引言|导语|写在前面|写在最后|尾声|结语|结尾|后记|'
    r'附录|致谢|参考资料|参考文献|关于作者|作者介绍|作者简介|关于我|结束语|'
    r'署名|落款|作者)(?:$|[\s：:丨｜|—·/／])'
)
ARABIC = re.compile(r'^([0-9]{1,2})(?=$|\s|[、．）)丨｜|—·]|[.:：](?!\d))')
NUM = r'[零〇一二三四五六七八九十百两0-9]+'
OTHER = re.compile(
    rf'^(?:第{NUM}(?:部分|[章节部篇讲回幕])|[（(]{NUM}[）)]|'
    r'[一二三四五六七八九十百]+(?:$|[\s、．.：:丨｜|—·])|[①-⑳]|'
    r'[0-9]{1,2}[-–]|[0-9]{3}(?:$|[\s、.])|0[0-9]\.[0-9])'
)


def style_chapters(soup, number_style, *, keep=False):
    headings = soup.find_all('h2', recursive=False)
    chapters = []
    for heading in headings:
        text = heading.get_text().strip()
        match = ARABIC.match(text)
        if match or (text and not EXTRA.match(text)):
            chapters.append((heading, text, match))

    # In a partial outline, only fill gaps if each supplied index agrees
    # with its position. Never silently renumber the author's labels.
    conflict = any(OTHER.match(text) or (m and int(m[1]) != i)
                   for i, (_, text, m) in enumerate(chapters, 1))
    if conflict and not keep and any(not m and not OTHER.match(t) for _, t, m in chapters):
        print('提示：原章节编号与自动编号可能冲突，保留原标记，请核对章节顺序。')

    for i, (heading, _, match) in enumerate(chapters, 1):
        if match:
            first = heading.contents[0]
            if not isinstance(first, str) or not first.startswith(match[1]):
                continue  # Preserve styled labels inside links or emphasis.
            label = match[1]
            remainder = first[len(label):]
            if remainder:
                first.replace_with(remainder)
            else:
                first.extract()
        elif keep or conflict:
            continue
        else:
            label = f'{i:02d}'
            heading.insert(0, ' ')
        span = soup.new_tag('span', style=number_style)
        span.string = label
        heading.insert(0, span)
