#!/usr/bin/env python3
"""Builds meta-status.html: the meta title and description of every page,
with their length and a note where one is missing, long, short or repeated.

Run from the project folder after changing the site:
    python3 tools/build-meta-status.py

Notes are given for pages search engines may index. Pages set to noindex are
listed too, without notes, since they don't show in search.
Uses the same styles and filter buttons as index-status.html.
"""
import glob, html, os, re
from collections import defaultdict
from datetime import date

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

OUT = 'meta-status.html'
# Google cuts titles at about 600px (around 60 characters) and descriptions
# at about 920px (around 155 to 160 characters)
TITLE_MIN, TITLE_MAX = 30, 60
DESC_MIN, DESC_MAX = 70, 160


def esc(s):
    return html.escape(s, quote=True)


def attr(tag, name):
    m = re.search(name + r'\s*=\s*"([^"]*)"', tag, re.I)
    return html.unescape(m.group(1)).strip() if m else None


def meta(head, pattern):
    for tag in re.findall(r'<meta\b[^>]*>', head, re.I):
        if re.search(pattern, tag, re.I):
            return attr(tag, 'content')
    return None


pages = []
files = sorted(glob.glob('*.html') + glob.glob('blog/*.html') + glob.glob('saas-page-types/*.html') + glob.glob('author/*.html'))
for path in files:
    key = path[:-5]
    if path == OUT:
        title = 'Meta titles and descriptions | Miniflow'
        desc = 'The meta title and description of every Miniflow page, with their length.'
        robots = 'noindex, nofollow'
    else:
        src = open(path, encoding='utf-8').read()
        head = src[:src.find('</head>')] if '</head>' in src else src
        t = re.search(r'<title>(.*?)</title>', head, re.S | re.I)
        title = re.sub(r'\s+', ' ', html.unescape(t.group(1))).strip() if t else None
        desc = meta(head, r'name\s*=\s*"description"')
        robots = (meta(head, r'name\s*=\s*"robots"') or '').lower()
    pages.append({'key': key, 'title': title, 'desc': desc, 'noindex': 'noindex' in robots})
if OUT not in files:  # this page, before it exists the first time
    pages.append({'key': OUT[:-5], 'title': 'Meta titles and descriptions | Miniflow',
                  'desc': 'The meta title and description of every Miniflow page, with their length.', 'noindex': True})

# Titles and descriptions used on more than one indexable page
same_title, same_desc = defaultdict(list), defaultdict(list)
for p in pages:
    if p['noindex']:
        continue
    if p['title']:
        same_title[p['title'].lower()].append(p['key'])
    if p['desc']:
        same_desc[p['desc'].lower()].append(p['key'])


def path_of(key):
    return '/' if key == 'index' else '/' + key


def others(groups, value, key):
    return ', '.join(path_of(k) for k in groups[value.lower()] if k != key)


for p in pages:
    notes = []
    if not p['noindex']:
        t, d = p['title'], p['desc']
        if not t:
            notes.append('No meta title.')
        elif len(t) > TITLE_MAX:
            notes.append(f'Title is {len(t)} characters: Google may cut it off after about {TITLE_MAX}.')
        elif len(t) < TITLE_MIN:
            notes.append(f'Title is short ({len(t)} characters). Aim for {TITLE_MIN} to {TITLE_MAX}.')
        if t and len(same_title[t.lower()]) > 1:
            notes.append('Same title as ' + others(same_title, t, p['key']) + '.')
        if not d:
            notes.append('No meta description. Google will pick text from the page instead.')
        elif len(d) > DESC_MAX:
            notes.append(f'Description is {len(d)} characters: Google may cut it off after about {DESC_MAX}.')
        elif len(d) < DESC_MIN:
            notes.append(f'Description is short ({len(d)} characters). Aim for {DESC_MIN} to {DESC_MAX}.')
        if d and len(same_desc[d.lower()]) > 1:
            notes.append('Same description as ' + others(same_desc, d, p['key']) + '.')
    p['notes'] = notes

pages.sort(key=lambda p: (p['noindex'], not p['notes'], p['key'] != 'index', p['key']))
n_index = sum(not p['noindex'] for p in pages)
n_no = sum(p['noindex'] for p in pages)
n_look = sum(bool(p['notes']) for p in pages)


def count(text, lo, hi):
    n = len(text)
    cls = 'ix-yes' if lo <= n <= hi else 'ix-warn'
    return f'<span class="mx-count {cls}">{n} characters</span>'


def row(p):
    state = 'noindex' if p['noindex'] else 'index'
    look = ' data-look' if p['notes'] else ''
    status = ('<span class="ix-tag ix-tag--no">Noindex</span>' if p['noindex']
              else '<span class="ix-tag ix-tag--yes">Indexable</span>')
    title = (f'<span class="mx-text">{esc(p["title"])}</span>{count(p["title"], TITLE_MIN, TITLE_MAX)}'
             if p['title'] else '<span class="ix-warn">Missing</span>')
    desc = (f'<span class="mx-text">{esc(p["desc"])}</span>{count(p["desc"], DESC_MIN, DESC_MAX)}'
            if p['desc'] else '<span class="ix-warn">Missing</span>')
    notes = ''.join(f'<li>{esc(n)}</li>' for n in p['notes'])
    notes = f'<ul class="ix-notes" role="list">{notes}</ul>' if notes else ''
    href = './' if p['key'] == 'index' else p['key']
    return f'''          <tr data-state="{state}"{look}>
            <th scope="row"><a class="ix-page" href="{href}">{esc(path_of(p['key']))}</a>{status}{notes}</th>
            <td>{title}</td>
            <td>{desc}</td>
          </tr>
'''


guide = open('style-guide.html', encoding='utf-8').read()
head = guide[:guide.index('</head>')]
head = re.sub(r'<title>.*?</title>', '<title>Meta titles and descriptions | Miniflow</title>', head)
head = re.sub(r'(<meta name="description" content=")[^"]*', r'\1The meta title and description of every Miniflow page, with their length.', head)
if 'name="robots"' not in head:
    head = head.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="viewport"', 1)

page = head + f'''  <link rel="stylesheet" href="css/index-status.css?v=4">
  <script src="js/index-status.js?v=3" defer></script>
</head>
<!-- Made by tools/build-meta-status.py. Don't edit by hand: run the script again instead. -->
<body>
  <header class="sg-header u-grid-bg">
    <div class="ix-wrap">
      <span class="badge badge--lime">SEO</span>
      <h1 class="sg-header__title u-display">Meta <em>titles and descriptions</em></h1>
      <p class="sg-header__lead u-body-4">The title and description each page gives search engines, with their length. Google shows about {TITLE_MAX} characters of a title and {DESC_MAX} of a description. Which pages can be indexed is on the <a href="index-status">index status</a> page.</p>
    </div>
  </header>

  <main class="ix-main">
    <div class="ix-wrap">
      <ul class="ix-stats" role="list">
        <li><strong>{len(pages)}</strong> Pages</li>
        <li><strong>{n_index}</strong> Indexable</li>
        <li><strong>{n_look}</strong> Need a look</li>
      </ul>

      <div class="ix-tools">
      <div class="ix-filter" role="group" aria-label="Show pages">
        <button type="button" data-filter="all" aria-pressed="true">All <span>{len(pages)}</span></button>
        <button type="button" data-filter="index" aria-pressed="false">Indexable <span>{n_index}</span></button>
        <button type="button" data-filter="noindex" aria-pressed="false">Noindex <span>{n_no}</span></button>
        <button type="button" data-filter="look" aria-pressed="false">Need a look <span>{n_look}</span></button>
      </div>
      <div class="ix-search" role="search">
        <label for="ix-search">Search pages</label>
        <input type="search" id="ix-search" placeholder="Title, path, meta title or description" autocomplete="off" spellcheck="false" aria-describedby="ix-search-hint">
        <span class="u-sr" id="ix-search-hint">Results update as you type. Press Escape to clear.</span>
      </div>
      </div>
      <p class="u-sr" aria-live="polite" id="ix-count"></p>
      <p class="ix-empty" id="ix-empty" hidden>No pages match your search.</p>

      <div class="ix-table" role="region" aria-labelledby="ix-caption" tabindex="0">
        <table class="mx-table">
          <caption id="ix-caption">Every page in the project, checked on {date.today().strftime('%-d %B %Y')}. Notes are for indexable pages only.</caption>
          <thead>
            <tr>
              <th scope="col">Page</th>
              <th scope="col">Meta title</th>
              <th scope="col">Meta description</th>
            </tr>
          </thead>
          <tbody>
{''.join(row(p) for p in pages)}          </tbody>
        </table>
      </div>

      <p class="ix-help">To update this page after changing a title or description, run <code>python3 tools/build-meta-status.py</code>.</p>
    </div>
  </main>
</body>
</html>
'''
open(OUT, 'w', encoding='utf-8').write(page)
print(f'{OUT}: {len(pages)} pages, {n_index} indexable, {n_look} need a look')
