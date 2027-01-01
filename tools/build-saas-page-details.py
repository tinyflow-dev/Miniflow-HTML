#!/usr/bin/env python3
"""Build one details page per SaaS page type: saas-page-types/<slug>.html

    python3 tools/build-saas-page-details.py

Content: tools/saas_page_types_data.py (name, summary, other names, examples)
plus tools/saas_page_details_data.py (why it matters, what to include, mistakes).
The head, navbar and footer are copied from a blog post, which already uses
../ paths and noindex. Rebuild after changing either data file.

INDEX = False keeps every details page out of search (noindex, not in the
sitemap) until they are reviewed. Set it to True to open them up.
"""
import html
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from saas_page_types_data import GROUPS, NOEX  # noqa: E402
from saas_page_details_data import DETAILS  # noqa: E402

spec = importlib.util.spec_from_file_location('spt', os.path.join(ROOT, 'tools', 'build-saas-page-types.py'))
spt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spt)
slug, label, sentence, same, ARROW = spt.slug, spt.label, spt.sentence, spt.same, spt.ARROW

INDEX = False
SHELL = os.path.join(ROOT, 'blog', 'how-to-brief-a-webflow-agency.html')
OUT_DIR = os.path.join(ROOT, 'saas-page-types')
SITE = 'https://miniflow.agency'
DATE = '2026-12-29'
e = html.escape

BTN_ICON = ('<svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" '
            'fill="currentColor"/></svg>')


def icon(company):
    f = f'{spt.ICONS}/{slug(company)}.png'
    if os.path.exists(os.path.join(ROOT, f)):
        return f'<img class="spt-link__icon" src="../{f}" alt="" width="20" height="20" loading="lazy" decoding="async">'
    return f'<span class="spt-link__icon spt-link__icon--letter" aria-hidden="true">{e(company[:1])}</span>'


def item(text):
    return e(text)


def examples(t):
    return [x.split('=', 1) for x in t['ex'] if not isinstance(x, NOEX)][:2]


def head(shell, t, d, url, group):
    top = shell[:shell.index('<main id="main"')]
    h = d['heading']
    for title in (f'{h}: what to include, with examples | Miniflow',
                  f'{h}: what to include and examples | Miniflow',
                  f'{h}: what to include | Miniflow',
                  f'{h} | Miniflow'):
        if len(title) < 60:
            break
    ex = examples(t)
    desc = t['text']
    if ex:
        desc += ' What to include, common mistakes and real examples from ' + ' and '.join(c for c, _ in ex) + '.'
    else:
        desc += ' What to include and common mistakes to avoid.'
    old_title = re.search(r'<title>([^<]*)</title>', top).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', top).group(1)
    old_url = re.search(r'<link rel="canonical" href="([^"]*)"', top).group(1)
    top = top.replace(old_title, e(title)).replace(old_desc, e(desc, quote=True)).replace(old_url, url)
    top = re.sub(r'\s*<!-- SAMPLE POST:.*?-->', '', top, flags=re.S)
    top = top.replace('<meta name="robots" content="noindex, nofollow">',
                      '' if INDEX else '<meta name="robots" content="noindex, follow">')
    top = re.sub(r'https://miniflow\.agency/assets/blog/[^"]+\.jpg', f'{SITE}/assets/og-saas-page-types.jpg?v=1', top)
    top = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*',
                 r'\1Every page a SaaS website can have: 159 page types with 300+ real examples, from Miniflow', top)
    top = top.replace('<link rel="stylesheet" href="../css/blog.css">',
                      '<link rel="stylesheet" href="../css/blog.css">\n'
                      '  <link rel="stylesheet" href="../css/saas-page-types.css">\n'
                      '  <link rel="stylesheet" href="../css/saas-page-detail.css">')
    # structured data: an article plus its breadcrumb trail
    ld = re.findall(r'  <script type="application/ld\+json">.*?</script>\n', top, re.S)
    assert len(ld) == 2, 'blog post head changed: update the structured data'
    article = {
        '@context': 'https://schema.org', '@type': 'Article',
        'headline': title.replace(' | Miniflow', ''), 'description': desc,
        'image': f'{SITE}/assets/og-saas-page-types.jpg?v=1', 'url': url, 'mainEntityOfPage': url,
        'datePublished': DATE, 'dateModified': DATE,
        'author': {'@type': 'Organization', 'name': 'Miniflow', 'url': f'{SITE}/'},
        'publisher': {'@type': 'Organization', 'name': 'Miniflow', 'url': f'{SITE}/',
                      'logo': {'@type': 'ImageObject', 'url': f'{SITE}/assets/icon-512.png'}},
    }
    crumbs = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Resources', 'item': f'{SITE}/resources'},
            {'@type': 'ListItem', 'position': 2, 'name': 'SaaS page types', 'item': f'{SITE}/saas-page-types'},
            {'@type': 'ListItem', 'position': 3, 'name': t['name'], 'item': url},
        ],
    }
    blocks = ''.join(f'  <script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n  </script>\n'
                     for x in (article, crumbs))
    top = top.replace(ld[0], blocks, 1).replace(ld[1], '', 1)
    assert top.count(url) >= 4 and 'og-saas-page-types.jpg' in top, 'head replacements failed for ' + t['name']
    return top


SECTIONS = [('why', 'Why it matters'), ('include', 'What to include'), ('mistakes', 'Common mistakes'),
            ('examples', 'Real examples'), ('related', 'Related page types')]


def body(t, d, group):
    gid, gname, _, _, types = group
    also = [sentence(a) for a in t['also'] if not same(a, t['name'])]
    meta = [f'<a href="../saas-page-types#{gid}" data-roll>{e(gname)}</a>']
    if also:
        meta.append('Also called ' + e(', '.join(also)))
    out = [f'''  <main id="main" tabindex="-1">

    <!-- Header ======================================================== -->
    <header class="req-hero post-hero spd-hero">
      <div class="container">
        <nav class="post-crumbs" aria-label="Breadcrumb">
          <ol role="list">
            <li><a href="../resources" data-roll>Resources</a></li>
            <li><a href="../saas-page-types" data-roll>SaaS page types</a></li>
            <li aria-current="page">{e(t["name"])}</li>
          </ol>
        </nav>
        <h1 class="req-hero__title u-h2" data-reveal>{e(d["heading"])}: what to include, with&nbsp;examples</h1>
        <p class="req-hero__lead u-body-4">{e(t["text"])}</p>
        <p class="req-hero__note post-meta">{' <span aria-hidden="true">·</span> '.join(meta)}</p>
      </div>
    </header>

    <!-- Details ======================================================= -->
    <div class="req">
      <div class="req__inner container">
        <div class="post-side">
        <nav class="req__toc" aria-label="On this page">
          <button class="req__toc-toggle" type="button" aria-expanded="false" aria-controls="toc-list">
            <span class="req__toc-toggle-text"><span class="req__toc-toggle-label">On this page</span><span class="req__toc-current" data-toc-current>Jump to a section</span></span>
            <svg class="req__toc-chevron" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
          <p class="req__toc-title">On this page</p>
          <ol class="req__toc-list" id="toc-list" role="list">''']
    for sid, name in SECTIONS:
        out.append(f'            <li><a href="#{sid}" data-roll>{name}</a></li>')
    out.append(f'''          </ol>
        </nav>

          <aside class="post-side-cta" aria-labelledby="side-cta-title" data-side-cta>
            <p class="post-side-cta__title" id="side-cta-title">Need this page built?</p>
            <p class="post-side-cta__text">We design and build SaaS websites in Webflow, Astro and Next.js, from the homepage to the trust centre.</p>
            <a class="btn btn--secondary post-side-cta__btn" data-roll href="../book-a-call">Book a call
              {BTN_ICON}</a>
            <a class="post-side-cta__link" href="../saas-page-types">See all {sum(len(g[4]) for g in GROUPS)} page types</a>
          </aside>
        </div>

        <article class="legal post spd">''')

    def section(n, sid, title, inner):
        out.append(f'''          <section class="legal-section" id="{sid}" aria-labelledby="{sid}-title">
            <h2 class="legal-section__title" id="{sid}-title">{title}<span class="post-num" aria-hidden="true">{n:02d}</span></h2>
{inner}
          </section>
''')

    section(1, 'why', 'Why it matters', '\n'.join(f'            <p>{e(p)}</p>' for p in d['why']))
    section(2, 'include', 'What to include',
            '            <ol class="spd-list spd-list--do" role="list">\n'
            + '\n'.join(f'              <li>{item(x)}</li>' for x in d['include']) + '\n            </ol>')
    section(3, 'mistakes', 'Common mistakes',
            '            <ul class="spd-list spd-list--dont" role="list">\n'
            + '\n'.join(f'              <li>{e(x)}</li>' for x in d['mistakes']) + '\n            </ul>')
    ex = examples(t)
    notes = [x for x in t['ex'] if isinstance(x, NOEX)]
    if ex:
        links = '\n'.join(
            f'              <li><a class="spt-link" href="{e(url)}" target="_blank" rel="noopener" data-roll data-swap="diagonal">{icon(co)}'
            f'<span class="spt-link__co" data-roll-label>{e(co)}</span><span class="spt-link__url">{e(label(url))}</span>'
            f'{ARROW}<span class="u-sr"> (opens in a new tab)</span></a></li>' for co, url in ex)
        who = ' and '.join(e(c) for c, _ in ex)
        inner = (f'            <p>Here is how {who} {"do" if len(ex) > 1 else "does"} it. Open each one to see the page live '
                 f'before you plan your own.</p>\n'
                 f'            <ul class="spt-card__links spd-examples" role="list">\n{links}\n            </ul>')
    else:
        inner = ('            <p>There is no good public example of this page: '
                 + e(str(notes[0]) if notes else 'it usually sits behind a login.') + '</p>')
    section(4, 'examples', 'Real examples', inner)
    rel = [x for x in types if x['name'] != t['name']][:6]
    if len(rel) < 3:  # small group: borrow from the next group so there are always a few links
        i = next(k for k, g in enumerate(GROUPS) if g[0] == gid)
        rel += GROUPS[(i + 1) % len(GROUPS)][4][:3 - len(rel)]
    cards = '\n'.join(
        f'              <li><a class="spd-rel" href="{slug(x["name"])}" data-roll><span class="spd-rel__name" data-roll-label>{e(x["name"])}</span>'
        f'<span class="spd-rel__text">{e(x["text"])}</span></a></li>' for x in rel)
    section(5, 'related', 'Related page types',
            f'            <ul class="spd-related" role="list">\n{cards}\n            </ul>\n'
            f'            <p class="spd-back"><a href="../saas-page-types#{gid}" data-roll>See all {e(gname.lower())} page types</a></p>')
    out.append('''        </article>
      </div>
    </div>

  </main>


''')
    return '\n'.join(out)


def main():
    shell = open(SHELL, encoding='utf-8').read()
    bottom = shell[shell.index('  <!-- Footer'):]
    os.makedirs(OUT_DIR, exist_ok=True)
    seen, written = set(), []
    for group in GROUPS:
        for t in group[4]:
            s = slug(t['name'])
            assert s not in seen, 'two page types share the slug ' + s
            seen.add(s)
            d = DETAILS[t['name']]
            url = f'{SITE}/saas-page-types/{s}'
            page = head(shell, t, d, url, group) + body(t, d, group) + bottom
            path = os.path.join(OUT_DIR, s + '.html')
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != page:
                open(path, 'w', encoding='utf-8').write(page)
            written.append(s)
    # remove pages for types that no longer exist
    for f in os.listdir(OUT_DIR):
        if f.endswith('.html') and f[:-5] not in seen:
            os.remove(os.path.join(OUT_DIR, f))
    print(f'saas-page-types/: {len(written)} details pages ({"indexable" if INDEX else "noindex"})')


if __name__ == '__main__':
    main()
