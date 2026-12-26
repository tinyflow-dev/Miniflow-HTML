#!/usr/bin/env python3
"""Builds internal.html: every page of the site that the public sitemap page
leaves out (drafts, old versions, check pages, the design system), so they can
be opened without typing the address.

Run from the project folder:  python3 tools/build-internal.py
Pages are found by themselves: every .html file in the project folder and in
blog/ that isn't listed in tools/build-sitemap.py. Put a new one in a category
in GROUPS below; until then it shows under "Other". Each card's text is read
from that page's meta description. Pages that aren't on the live branch yet
are tagged "Not live yet". The page is set to noindex and is not in sitemap.xml.
Uses the same frame and styles as sitemap.html.
"""
import ast, glob, html, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = 'https://miniflow.agency'
OUT = 'internal'

# (category, intro, [(file without .html, label)]). Labels left out use the page title.
GROUPS = [
    ('Site checks', 'Search engine checks for every page: indexing, titles and descriptions.', [
        ('index-status', 'Index status'),
        ('meta-status', 'Meta status'),
    ]),
    ('Design system', 'The styles and components the site is built from.', [
        ('style-guide', 'Style guide'),
        ('components', 'Components'),
    ]),
    ('Draft pages', 'Pages being written or designed. They are set to noindex.', [
        ('about', 'About'),
        ('pricing', 'Pricing'),
        ('webflow-pricing', 'Webflow pricing'),
        ('figma-to-webflow-v2', 'Figma to Webflow, version 2'),
    ]),
    ('Draft blog posts', 'Articles not yet listed on the blog.', [
        ('blog/how-to-brief-a-webflow-agency', 'How to brief a Webflow agency'),
        ('blog/webflow-seo-settings-before-launch', 'Webflow SEO settings before launch'),
    ]),
    ('Old versions', 'Earlier versions of pages and sections, kept for reference.', [
        ('home-new', 'Homepage draft'),
        ('oldhome', 'Old homepage'),
        ('integrations-options', 'Integrations section options'),
    ]),
    ('System pages', 'Pages visitors only see in special cases.', [
        ('404', 'Page not found (404)'),
    ]),
]
FALLBACK = {'integrations-options': 'Archived design options for the integrations section.'}

TITLE = 'Internal pages | Miniflow'
DESC = 'Every Miniflow page that is not in the public sitemap: drafts, old versions, site checks and the design system.'
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def head(page):
    s = read(page + '.html')
    return s[:s.find('</head>')]


def describe(page):
    m = re.search(r'<meta name="description" content="([^"]*)"', head(page))
    return m.group(1) if m else html.escape(FALLBACK.get(page, ''))


def title(page):
    m = re.search(r'<title>([^<]*)</title>', head(page))
    t = html.unescape(m.group(1)) if m else page
    return re.sub(r'\s*\|\s*Miniflow$', '', t)


def live(page):
    return subprocess.run(['git', 'cat-file', '-e', f'main:{page}.html'],
                          capture_output=True).returncode == 0


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


# Pages the public sitemap already lists, read from its builder
src = read('tools/build-sitemap.py')
public = {p for _, _, pages in ast.literal_eval(re.search(r'^PAGES = (\[.*?^\])', src, re.S | re.M).group(1)) for p, _ in pages}
public |= {'sitemap', OUT}

found = sorted(f[:-5] for f in glob.glob('*.html') + glob.glob('blog/*.html'))
found = [p for p in found if p not in public]
placed = {p for _, _, pages in GROUPS for p, _ in pages}
groups = [(c, i, [(p, l) for p, l in pages if p in found]) for c, i, pages in GROUPS]
other = [(p, title(p)) for p in found if p not in placed]
if other:
    groups.append(('Other', 'Pages not given a category yet.', other))
groups = [g for g in groups if g[2]]

total = sum(len(p) for _, _, p in groups)
jump = '\n'.join(
    f'          <li><a href="#{slug(c)}" data-roll>{html.escape(c)} <span>{len(p)}</span></a></li>' for c, _, p in groups)

sections = []
for cat, intro, pages in groups:
    cards = []
    for page, label in pages:
        label = label or title(page)
        pid = 'int-' + page.replace('/', '-')
        tag = '' if live(page) else '<span class="smap-card__tag">Not live yet</span>'
        cards.append(f'''          <li>
            <a class="smap-card" href="{page}" aria-label="{html.escape(label)} page" aria-describedby="{pid}">
              <span class="smap-card__top"><span class="smap-card__title">{html.escape(label)}</span><span class="smap-card__arrow">{ARROW}</span></span>
              <span class="smap-card__text" id="{pid}">{describe(page)}</span>
              <span class="smap-card__path"><span aria-hidden="true">/{page}</span>{tag}</span>
            </a>
          </li>''')
    s = slug(cat)
    sections.append(f'''      <section class="smap-group" id="{s}" aria-labelledby="{s}-title">
        <div class="smap-group__head">
          <h2 class="smap-group__title u-h3" id="{s}-title">{html.escape(cat)} <span class="smap-group__count">({len(pages)})</span></h2>
          <p class="smap-group__intro">{html.escape(intro)}</p>
        </div>
        <ul class="smap-grid" role="list">
{chr(10).join(cards)}
        </ul>
      </section>''')

main = f'''  <main id="main" tabindex="-1">
    <!-- Made by tools/build-internal.py. Don't edit by hand: run the script again instead. -->

    <!-- Page header ====================================================== -->
    <header class="req-hero">
      <div class="container">
        <span class="badge badge--tint">Internal</span>
        <h1 class="req-hero__title u-h2" data-reveal>Pages not in the sitemap</h1>
        <p class="req-hero__lead u-body-4">All <strong class="smap-total">{total}</strong> pages the <a href="sitemap">public sitemap</a> leaves out: drafts, old versions, site checks and the design system. This page is hidden from search engines.</p>
      </div>
    </header>

    <!-- Pages ============================================================ -->
    <div class="smap">
      <div class="smap__inner container">
      <nav class="smap-jump" aria-label="Categories">
        <ul role="list">
{jump}
        </ul>
      </nav>
{chr(10).join(sections)}
      </div>
    </div>
  </main>'''

s = read('accessibility-statement.html')
old_title = re.search(r'<title>([^<]*)</title>', s).group(1)
old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
s = s.replace(old_title, TITLE).replace(old_desc, DESC)
s = s.replace(BASE + '/accessibility-statement', BASE + '/' + OUT)
s = s.replace('<link rel="stylesheet" href="css/legal.css">', '<link rel="stylesheet" href="css/sitemap.css?v=11">')
s = s.replace('  <script src="js/toc.js" defer></script>\n', '')
s = re.sub(r'  <main id="main" tabindex="-1">.*?</main>', lambda _: main, s, count=1, flags=re.S)
# keep it out of search
s = re.sub(r'(<meta name="robots" content=")[^"]*(")', r'\1noindex, nofollow\2', s)
if 'name="robots"' not in s:
    s = s.replace('<meta name="description"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="description"', 1)
assert 'legal-section' not in s and 'css/sitemap.css' in s and 'noindex, nofollow' in s

with open(os.path.join(ROOT, OUT + '.html'), 'w', encoding='utf-8') as f:
    f.write(s)
print(f'{OUT}.html: {total} pages in {len(groups)} categories')
