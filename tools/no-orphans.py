#!/usr/bin/env python3
"""Stops a single word sitting on its own on the last line of a heading or
paragraph on the service pages: the last two words are joined with a
non-breaking space (&nbsp;), so they always move down together.

Run from the project folder after editing a service page:
    python3 tools/no-orphans.py
It is safe to run again: text already joined is left alone.

Only text inside <main> is changed: headings, paragraphs, list items, table
cells, captions, quotes and text spans. Buttons and links whose letters animate, code samples,
scripts and icons are skipped. Pairs longer than MAX characters are left
alone, so narrow columns on phones don't overflow.
"""
import os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

PAGES = ['figma-to-webflow', 'figma-to-astro', 'figma-to-nextjs', 'sanity-cms',
         'white-label-partner', 'integrations', 'pricing-v2', 'accessible-web-development', 'conversion-focused-websites', 'accessible-websites', 'speed-and-seo-optimization', 'website-speed-optimization', 'seo-optimization', 'services', 'web-design', 'brand-design', 'design-systems', 'strapi-cms']
MAX = 22  # longest pair of words (in characters) that gets joined
TAGS = 'p|h[1-6]|li|td|th|dd|dt|figcaption|blockquote|span|strong|em|b|label|a'
END = r'(\s*</(?:' + TAGS + r')>|(?=<span class="u-sr">))'
# left exactly as they are: code, icons, buttons and links whose letters animate
SKIP = re.compile(r'<(script|style|svg|pre|code|textarea|button)\b.*?</\1>'
                  r'|<a\b[^>]*(?:data-roll|class="[^"]*\bbtn\b)[^>]*>.*?</a>'
                  r'|<ol class="f2w__lines">.*?</ol>', re.S)
WORD = r'(?:(?!&nbsp;)[^\s<>])+'  # a word; text already joined is never joined again
# the last text run of an element: 3 or more words, then its end
LAST = re.compile(r'>([^<>]*?\S+\s+[^<>]*?)(?P<a>[^\s<>]+)\s+(?P<b>' + WORD + ')' + END)
# a paragraph that ends with a one-word link: keep the word before it on the same line
LINK = re.compile(r'(?P<a>[^\s<>]+)\s+(?P<b><a\b[^>]*>' + WORD + '</a>)' + END)


def visible(word):
    return len(re.sub(r'<[^>]+>|&[a-z]+;|&#\d+;', lambda m: '' if m.group(0)[0] == '<' else 'x', word))


def join(m):
    a, b = m.group('a'), m.group('b')
    if visible(a) + visible(b) + 1 > MAX:
        return m.group(0)
    head = m.group(0)[:m.start('a') - m.start(0)]
    return f'{head}{a}&nbsp;{b}{m.group(m.re.groups)}'


def fix_run(text):
    return LINK.sub(join, LAST.sub(join, text))


def fix(text):
    out, last = [], 0
    for m in SKIP.finditer(text):
        # '>' stands in for the end of the skipped part, so text after a link counts
        out.append(fix_run('>' + text[last:m.start()])[1:])
        out.append(m.group(0))
        last = m.end()
    out.append(fix_run('>' + text[last:])[1:])
    return ''.join(out)


total = 0
for page in PAGES:
    path = page + '.html'
    src = open(path, encoding='utf-8').read()
    a = src.index('<main')
    b = src.index('</main>')
    new = src[:a] + fix(src[a:b]) + src[b:]
    n = new.count('&nbsp;') - src.count('&nbsp;')
    total += n
    if n:
        open(path, 'w', encoding='utf-8').write(new)
    print(f'{path}: {n} joined')
print(f'{total} in all')
