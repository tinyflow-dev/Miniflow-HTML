#!/usr/bin/env python3
"""Builds index-status.html: which pages search engines may index, and which
carry a noindex tag, with sitemap.xml and canonical checks for each page.

Run from the project folder after changing the site:
    python3 tools/build-index-status.py

What it reads from each page: its <title>, its robots meta tag and its
canonical link. It also reads sitemap.xml. It can't see what Google has
actually indexed: each row links to a Google search for that page, and Google
Search Console has the full answer.
"""
import glob, html, os, re
from datetime import date
from urllib.parse import quote

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

SITE = 'https://miniflow.agency'
OUT = 'index-status.html'


def esc(s):
    return html.escape(s, quote=True)


def attr(tag, name):
    m = re.search(name + r'\s*=\s*"([^"]*)"', tag, re.I)
    return html.unescape(m.group(1)) if m else None


def meta(src, pattern):
    for tag in re.findall(r'<(?:meta|link)\b[^>]*>', src, re.I):
        if re.search(pattern, tag, re.I):
            return tag
    return None


def url_of(key):
    return SITE + '/' if key == 'index' else f'{SITE}/{key}'


sitemap = open('sitemap.xml', encoding='utf-8').read()
in_sitemap = {u.strip().rstrip('/') or u for u in re.findall(r'<loc>([^<]+)</loc>', sitemap)}


def listed(url):
    return url.rstrip('/') in in_sitemap or url in in_sitemap


pages = []
files = sorted(glob.glob('*.html') + glob.glob('blog/*.html') + glob.glob('saas-page-types/*.html') + glob.glob('author/*.html'))
if OUT not in files:
    files.append(OUT)  # this page, before it exists the first time
for path in files:
    key = path[:-5]
    if path == OUT:  # this page: noindex, not in the sitemap
        src = '<title>Index status | Miniflow</title><meta name="robots" content="noindex, nofollow">'
    else:
        src = open(path, encoding='utf-8').read()
    head = src[:src.find('</head>')] if '</head>' in src else src
    # previews inside data-doc="..." are escaped, so they never match here
    t = re.search(r'<title>(.*?)</title>', head, re.S | re.I)
    title = html.unescape(t.group(1).strip()) if t else key
    title = re.sub(r'\s*\|\s*Miniflow$', '', title)
    robots_tag = meta(head, r'name\s*=\s*"robots"')
    robots = (attr(robots_tag, 'content') or '').lower() if robots_tag else ''
    canon_tag = meta(head, r'rel\s*=\s*"canonical"')
    canonical = attr(canon_tag, 'href') if canon_tag else None
    url = url_of(key)
    noindex = 'noindex' in robots or 'none' in robots.split(', ')
    sm = listed(url)

    notes = []
    if noindex and sm:
        notes.append('Listed in sitemap.xml but set to noindex. Take it out of the sitemap, or remove the noindex tag if it should be in search.')
    if not noindex and not sm:
        notes.append('Can be indexed but isn’t in sitemap.xml. Add it, so Google finds it sooner.')
    if not noindex and not canonical:
        notes.append('No canonical link.')
    if canonical and canonical.rstrip('/') != url.rstrip('/'):
        if noindex:
            pass  # noindex wins; the canonical doesn't matter for search
        else:
            notes.append(f'Canonical points to {canonical}, not to this page, so Google may show that page instead.')

    pages.append({'key': key, 'title': title, 'url': url, 'robots': robots, 'noindex': noindex,
                  'sitemap': sm, 'canonical': canonical, 'notes': notes})

# Sitemap entries with no page behind them
known = {p['url'].rstrip('/') for p in pages}
orphans = sorted(u for u in in_sitemap if u.rstrip('/') not in known)

# Indexable first, then noindex; pages that need a look go to the top of each group
pages.sort(key=lambda p: (p['noindex'], not p['notes'], p['key'] != 'index', p['key']))
n_index = sum(not p['noindex'] for p in pages)
n_no = sum(p['noindex'] for p in pages)
n_look = sum(bool(p['notes']) for p in pages) + len(orphans)


def href(key):
    return './' if key == 'index' else key


def row(p):
    path = '/' if p['key'] == 'index' else '/' + p['key']
    state = 'noindex' if p['noindex'] else 'index'
    look = ' data-look' if p['notes'] else ''
    status = ('<span class="ix-tag ix-tag--no">Noindex</span>' if p['noindex']
              else '<span class="ix-tag ix-tag--yes">Indexable</span>')
    robots = f'<code>{esc(p["robots"])}</code>' if p['robots'] else '<span class="ix-muted">No robots tag</span>'
    sm = '<span class="ix-yes">Yes</span>' if p['sitemap'] else '<span class="ix-muted">No</span>'
    canon = (f'<code>{esc(p["canonical"].replace(SITE, "") or "/")}</code>' if p['canonical']
             else '<span class="ix-muted">None</span>')
    google = 'https://www.google.com/search?q=' + quote('site:' + p['url'].replace('https://', ''))
    notes = ''.join(f'<li>{esc(n)}</li>' for n in p['notes'])
    notes = f'<ul class="ix-notes" role="list">{notes}</ul>' if notes else ''
    return f'''          <tr data-state="{state}"{look}>
            <th scope="row"><a class="ix-page" href="{href(p['key'])}">{esc(p['title'])}</a><span class="ix-path">{esc(path)}</span>{notes}</th>
            <td>{status}</td>
            <td>{robots}</td>
            <td>{sm}</td>
            <td>{canon}</td>
            <td><a class="ix-google" href="{esc(google)}" target="_blank" rel="noopener">Search Google<span class="u-sr"> for {esc(p['title'])} (opens in a new tab)</span></a></td>
          </tr>
'''


orphan_html = ''
if orphans:
    items = ''.join(f'<li><code>{esc(u)}</code></li>' for u in orphans)
    orphan_html = f'''
    <section class="ix-orphans" aria-labelledby="ix-orphans-title" data-look>
      <h2 class="ix-orphans__title" id="ix-orphans-title">In sitemap.xml, but no page found</h2>
      <p>These addresses are in the sitemap, but there's no page for them in the project. Remove them from sitemap.xml, or add the page.</p>
      <ul role="list">{items}</ul>
    </section>
'''

guide = open('style-guide.html', encoding='utf-8').read()
head = guide[:guide.index('</head>')]
head = re.sub(r'<title>.*?</title>', '<title>Index status | Miniflow</title>', head)
head = re.sub(r'(<meta name="description" content=")[^"]*', r'\1Which Miniflow pages search engines may index and which are set to noindex.', head)
if 'name="robots"' not in head:
    head = head.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="viewport"', 1)

page = head + f'''  <link rel="stylesheet" href="css/index-status.css?v=4">
  <script src="js/index-status.js?v=3" defer></script>
</head>
<!-- Made by tools/build-index-status.py. Don't edit by hand: run the script again instead. -->
<body>
  <header class="sg-header u-grid-bg">
    <div class="ix-wrap">
      <span class="badge badge--lime">SEO</span>
      <h1 class="sg-header__title u-display">Index <em>status</em></h1>
      <p class="sg-header__lead u-body-4">Which pages Google may show in search, and which are set to noindex. Open a page to check it, or search Google to see if it’s indexed yet. Google Search Console has the full picture. Titles and descriptions are on the <a href="meta-status">meta titles</a> page.</p>
    </div>
  </header>

  <main class="ix-main">
    <div class="ix-wrap">
      <ul class="ix-stats" role="list">
        <li><strong>{n_index}</strong> Indexable</li>
        <li><strong>{n_no}</strong> Noindex</li>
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
        <input type="search" id="ix-search" placeholder="Title, path or robots tag" autocomplete="off" spellcheck="false" aria-describedby="ix-search-hint">
        <span class="u-sr" id="ix-search-hint">Results update as you type. Press Escape to clear.</span>
      </div>
      </div>
      <p class="u-sr" aria-live="polite" id="ix-count"></p>
      <p class="ix-empty" id="ix-empty" hidden>No pages match your search.</p>

      <div class="ix-table" role="region" aria-labelledby="ix-caption" tabindex="0">
        <table>
          <caption id="ix-caption">Every page in the project, checked on {date.today().strftime('%-d %B %Y')}</caption>
          <thead>
            <tr>
              <th scope="col">Page</th>
              <th scope="col">Search</th>
              <th scope="col">Robots tag</th>
              <th scope="col">In sitemap</th>
              <th scope="col">Canonical</th>
              <th scope="col">Google</th>
            </tr>
          </thead>
          <tbody>
{''.join(row(p) for p in pages)}          </tbody>
        </table>
      </div>
{orphan_html}
      <p class="ix-help">To update this page after changing a page’s robots tag or the sitemap, run <code>python3 tools/build-index-status.py</code>.</p>
    </div>
  </main>
</body>
</html>
'''
open(OUT, 'w', encoding='utf-8').write(page)
print(f'{OUT}: {len(pages)} pages, {n_index} indexable, {n_no} noindex, {n_look} need a look')
