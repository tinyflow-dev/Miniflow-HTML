#!/usr/bin/env python3
"""Build saas-page-types.html from tools/saas_page_types_data.py.

    python3 tools/build-saas-page-types.py

The head, navbar and footer are copied from resources.html, so rebuild after
changing those. Company icons live in assets/saas-icons/<company-slug>.png;
a company without an icon file gets a letter tile instead.
"""
import html
import os
import re
import sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from saas_page_types_data import GROUPS, NOEX  # noqa: E402

OUT = os.path.join(ROOT, 'saas-page-types.html')
ICONS = 'assets/saas-icons'
e = html.escape

TITLE = 'SaaS page types: examples for every marketing page | Miniflow'
DESC = ('Every page a SaaS marketing website can have, from homepage and pricing '
        'to changelog and trust centre, with two real examples for each.')


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower().replace('’', '')).strip('-')


def label(url):
    """Short address to show under the company name."""
    p = urlparse(url)
    host = re.sub(r'^www\.', '', p.hostname)
    path = p.path.rstrip('/')
    return host + path + (('?' + p.query) if p.query else '')


ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9" fill="none" '
         'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
SEARCH = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" '
          'stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" fill="none" stroke="currentColor" '
          'stroke-width="2" stroke-linecap="round"/></svg>')


def icon(company):
    f = f'{ICONS}/{slug(company)}.png'
    if os.path.exists(os.path.join(ROOT, f)):
        return f'<img class="spt-link__icon" src="{f}" alt="" width="20" height="20" loading="lazy" decoding="async">'
    return f'<span class="spt-link__icon spt-link__icon--letter" aria-hidden="true">{e(company[:1])}</span>'


KEEP = {'API', 'SDK', 'ROI', 'GDPR', 'SOC', 'HIPAA', 'FAQ', 'FAQs', 'RSS', 'SEO', 'X', 'Y', 'AI', '404', '500'}


def sentence(name):
    """'Product Changelog Archive' -> 'Product changelog archive', keeping acronyms."""
    words = name.split(' ')
    return ' '.join(w if w in KEEP else (w[:1] + w[1:].lower() if i == 0 else w.lower()) for i, w in enumerate(words))


def same(a, b):
    n = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('centre', 'center')).rstrip('s')
    return n(a) == n(b)


def card(t):
    also = [sentence(a) for a in t['also'] if not same(a, t['name'])]
    out = [f'          <li class="spt-card">',
           f'            <h3 class="spt-card__title"><a href="saas-page-types/{slug(t["name"])}" data-roll>{e(t["name"])}</a></h3>',
           f'            <p class="spt-card__text">{e(t["text"])}</p>']
    if also:
        out.append(f'            <p class="spt-card__also"><span>Also called</span> {e(", ".join(also))}</p>')
    notes = [x for x in t['ex'] if isinstance(x, NOEX)]
    links = [x for x in t['ex'] if not isinstance(x, NOEX)][:2]
    if links:
        out.append('            <p class="spt-card__label">' + ('Example' if len(links) == 1 else 'Examples') + '</p>')
        out.append('            <ul class="spt-card__links" role="list">')
        for x in links:
            co, url = x.split('=', 1)
            out.append(f'              <li><a class="spt-link" href="{e(url)}" target="_blank" rel="noopener" data-roll data-swap="diagonal">{icon(co)}'
                       f'<span class="spt-link__co" data-roll-label>{e(co)}</span><span class="spt-link__url">{e(label(url))}</span>'
                       f'{ARROW}<span class="u-sr"> (opens in a new tab)</span></a></li>')
        out.append('            </ul>')
    elif notes:
        out.append(f'            <p class="spt-card__label">No public example</p>')
        out.append(f'            <p class="spt-card__note">{e(str(notes[0]))}</p>')
    out.append('          </li>')
    return '\n'.join(out)


# Header: favicons overlapping in rows, like a group of avatars
def first_example(company):
    for g in GROUPS:
        for t in g[4]:
            for x in t['ex'][:2]:
                if not isinstance(x, NOEX) and x.split('=', 1)[0] == company:
                    return t['name'], x.split('=', 1)[1]
    raise KeyError(company)


OVERLAP = [
    ['Linear', 'Notion', 'Stripe', 'Figma', 'Slack', 'Shopify', 'HubSpot', 'Zapier'],
    ['Supabase', 'Vercel', 'Intercom', 'Airtable', 'Miro', 'Loom', 'Webflow', 'Dropbox'],
    ['GitHub', 'Twilio', 'Mailchimp', 'Asana', 'ClickUp', 'Framer', 'Cloudflare', 'Zoom'],
]


def overlap():
    rows = []
    for names in OVERLAP:
        tiles = []
        for co in names:
            page_type, url = first_example(co)
            tiles.append(
                f'<li><a class="spt-overlap__tile" href="{e(url)}" target="_blank" rel="noopener">'
                f'{icon(co)}<span class="spt-stack__tip" aria-hidden="true"><b>{e(co)}</b> {e(label(url).split("/")[0])}</span>'
                f'<span class="u-sr">{e(co)} {e(page_type.lower())} example, {e(label(url))} (opens in a new tab)</span></a></li>')
        rows.append('          <ul class="spt-overlap__row" role="list">' + ''.join(tiles) + '</ul>')
    return ('        <div class="spt-overlap" role="group" aria-label="Example brands">\n'
            + '\n'.join(rows) + '\n        </div>')


def main():
    src = open(os.path.join(ROOT, 'resources.html')).read()
    top = src[:src.index('<main id="main"')]
    bottom = src[src.index('  <!-- Footer'):]
    # take whatever title resources.html has now, so a change there can't leak in here
    res_title = re.search(r'<title>([^<]*)</title>', top).group(1)
    top = top.replace(res_title, TITLE)
    top = top.replace('Free Webflow resources from Miniflow: blog posts, a launch checklist, project requirements, '
                      'migration and Figma guides for marketing teams and agencies.', DESC)
    top = top.replace('https://miniflow.agency/resources', 'https://miniflow.agency/saas-page-types')
    top = top.replace('"name": "Miniflow resources"', '"name": "SaaS page types"')
    top = top.replace('<link rel="stylesheet" href="css/blog.css">',
                      '<link rel="stylesheet" href="css/blog.css">\n'
                      '  <link rel="stylesheet" href="css/saas-page-types.css">\n'
                      '  <link rel="stylesheet" href="css/saas-page-detail.css">\n'
                      '  <script src="js/saas-page-types.js" defer></script>')
    # social share image, made for this page
    top = re.sub(r'https://miniflow\.agency/assets/og-[a-z0-9-]+\.jpg\?v=\d+',
                 'https://miniflow.agency/assets/og-saas-page-types.jpg?v=1', top)
    top = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*',
                 r'\1Every page a SaaS website can have: 159 page types with 300+ real examples, from Miniflow', top)
    assert top.count('og-saas-page-types.jpg') == 2, 'resources.html head changed: update the share image'
    assert top.count('saas-page-types') >= 5, 'resources.html head changed: update the replacements'

    total = sum(len(g[4]) for g in GROUPS)
    names = sum(1 + len(t['also']) for g in GROUPS for t in g[4])
    out = [f'''  <main id="main" tabindex="-1">

    <!-- Header ============================================================ -->
    <header class="req-hero post-hero spt-hero">
      <div class="container">
        <div class="spt-hero__text">
          <span class="badge badge--tint">Resources</span>
          <h1 class="req-hero__title u-h2" data-reveal>SaaS page types</h1>
          <p class="req-hero__lead u-body-4">{total} types of page a SaaS marketing website can have, what each one is for, and real examples to learn from.</p>
        </div>
{overlap()}
      </div>
    </header>

    <!-- Search and group links: stick under the navbar while scrolling -->
    <nav class="spt-jump" aria-label="Page groups">
      <div class="container spt-jump__inner">
        <div class="spt-search">
          {SEARCH}
          <label class="u-sr" for="spt-q">Find a page type</label>
          <input class="spt-search__input" id="spt-q" type="search" placeholder="Find a page type" autocomplete="off">
        </div>
        <ul role="list">''']
    for gid, heading, short, _, types in GROUPS:
        out.append(f'          <li><a href="#{gid}">{e(short)} <span>{len(types)}</span></a></li>')
    out.append('''        </ul>
      </div>
      <p class="u-sr" id="spt-status" role="status" aria-live="polite"></p>
    </nav>
''')
    for gid, heading, short, lead, types in GROUPS:
        out.append(f'''    <section class="blog-list blog-list--guides spt-group" id="{gid}" aria-labelledby="{gid}-title">
      <div class="container">
        <div class="spt-group__head">
          <h2 class="blog-list__title" id="{gid}-title">{e(heading)}</h2>
          <p class="spt-group__lead">{e(lead)}</p>
        </div>
        <ul class="spt-cards" role="list">''')
        out.extend(card(t) for t in types)
        out.append('''        </ul>
      </div>
    </section>
''')
    out.append('''    <p class="spt-empty container" id="spt-empty" hidden>No page types match that search.</p>

    <!-- CTA ============================================================ -->
    <section class="blog-list blog-list--guides">
      <div class="container">
        <div class="spt-cta u-grid-bg">
          <div>
            <h2 class="spt-cta__title">Planning a SaaS website?</h2>
            <p class="spt-cta__text">We design and build every one of these pages in Webflow, Astro or Next.js.</p>
          </div>
          <a class="btn btn--secondary" data-roll href="book-a-call">Book a call
            <svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" fill="currentColor"/></svg></a>
        </div>
      </div>
    </section>

  </main>


''')
    open(OUT, 'w').write(top + '\n'.join(out) + bottom)
    missing = sorted({x.split('=', 1)[0] for g in GROUPS for t in g[4] for x in t['ex'][:2]
                      if not isinstance(x, NOEX) and not os.path.exists(os.path.join(ROOT, ICONS, slug(x.split('=', 1)[0]) + '.png'))})
    print(f'saas-page-types.html: {total} page types ({names} names) in {len(GROUPS)} groups')
    if missing:
        print('no icon yet (letter tile used):', ', '.join(missing))


if __name__ == '__main__':
    main()
