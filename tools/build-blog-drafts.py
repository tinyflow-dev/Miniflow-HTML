#!/usr/bin/env python3
"""Build the draft blog posts in tools/blog_drafts_data.py into blog/<slug>.html.

Each draft uses the published post blog/webflow-vs-wordpress-for-marketing-teams.html
as its shell (header, footer, scripts, author box) and replaces the head meta,
JSON-LD, hero, table of contents, side CTA and article body.

Drafts are always "noindex, nofollow". Covers live in assets/blog/<slug>/. They are shown on
blog.html (after the finished posts) but not in sitemap.xml. They are listed under "Draft blog posts" on
internal.html (tools/build-internal.py reads DRAFTS from here).

Run from the repo root:  python3 tools/build-blog-drafts.py
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from blog_drafts_data import POSTS  # noqa: E402

SHELL = os.path.join(ROOT, 'blog', 'webflow-vs-wordpress-for-marketing-teams.html')
SITE = 'https://miniflow.agency'
DATE = '2026-12-31'
DATE_TEXT = '31 December 2026'
ARROW = '<svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" fill="currentColor"/></svg>'
FAQ_ICON = '<span class="home-faq__icon" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'


def curly(s):
    """Straight apostrophes in text (not inside tags) become typographic ones."""
    return re.sub(r'(<[^>]*>)|\'', lambda m: m.group(1) or '\u2019', s)


def attr(s):
    return html.escape(s, quote=True)


def plain(s):
    return re.sub(r'<[^>]+>', '', s)


def read_minutes(p):
    words = ' '.join([p['lead']] + [a + b for a, b in p['tldr']] + p['intro']
                     + [plain(x) for s in p['sections'] for x in s[3]]
                     + [q + a for q, a in p['faq']]).split()
    return max(3, round(len(words) / 220))


def ld(obj):
    return '  <script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + '\n  </script>\n'


def og(p):
    return f"{SITE}/assets/blog/{p['slug']}/cover.jpg"


def cover_alt(p):
    return attr('Cover illustration: ' + curly(plain(p['title'])))


def head_ld(p, url):
    article = {
        '@context': 'https://schema.org', '@type': 'BlogPosting',
        'headline': p['title'], 'description': p['desc'], 'image': og(p),
        'url': url, 'mainEntityOfPage': url,
        'datePublished': DATE, 'dateModified': DATE,
        'author': {'@type': 'Person', 'name': 'Moshfequr Rahman',
                   'url': SITE + '/author/moshfequr-rahman', 'jobTitle': 'Founder',
                   'worksFor': {'@type': 'Organization', 'name': 'Miniflow', 'url': SITE + '/'},
                   'image': SITE + '/assets/team/moshfequr-rahman.jpg'},
        'publisher': {'@type': 'Organization', 'name': 'Miniflow', 'url': SITE + '/',
                      'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/icon-512.png'}},
    }
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Resources', 'item': SITE + '/resources'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + '/blog'},
        {'@type': 'ListItem', 'position': 3, 'name': p['crumb'], 'item': url}]}
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': curly(q), 'acceptedAnswer': {'@type': 'Answer', 'text': curly(a)}}
        for q, a in p['faq']]}
    return ld(article) + ld(crumbs) + ld(faq)


def body(p, mins):
    c = p['crumb']
    out = []
    out.append(f'''    <!-- Post header ====================================================== -->
    <header class="req-hero post-hero">
      <div class="container">
        <nav class="post-crumbs" aria-label="Breadcrumb">
          <ol role="list">
            <li><a href="../resources" data-roll>Resources</a></li>
            <li><a href="../blog" data-roll>Blog</a></li>
            <li aria-current="page">{c}</li>
          </ol>
        </nav>
        <h1 class="req-hero__title u-h2" data-reveal>{p["title"]}</h1>
        <p class="req-hero__lead u-body-4">{p["lead"]}</p>
        <p class="req-hero__note post-meta"><span>By <a class="post-meta__author" href="../author/moshfequr-rahman" rel="author" data-roll>Moshfequr Rahman</a></span> <span aria-hidden="true">·</span> <time datetime="{DATE}">{DATE_TEXT}</time> <span aria-hidden="true">·</span> {mins} min read</p>
      </div>
    </header>

    <div class="post-cover">
      <div class="container">
        <img src="../assets/blog/{p["slug"]}/cover-2x.jpg" alt="{cover_alt(p)}" width="1200" height="630" fetchpriority="high" decoding="async">
      </div>
    </div>

    <!-- Post ============================================================= -->
    <div class="req">
      <div class="req__inner container">
        <div class="post-side">
        <nav class="req__toc" aria-label="On this page">
          <button class="req__toc-toggle" type="button" aria-expanded="false" aria-controls="toc-list">
            <span class="req__toc-toggle-text"><span class="req__toc-toggle-label">On this page</span><span class="req__toc-current" data-toc-current>Jump to a section</span></span>
            <svg class="req__toc-chevron" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
          <p class="req__toc-title">On this page</p>
          <ol class="req__toc-list" id="toc-list" role="list">''')
    for sid, toc, _, _ in p['sections']:
        out.append(f'            <li><a href="#{sid}" data-roll>{toc}</a></li>')
    out.append('            <li><a href="#faq" data-roll>FAQ</a></li>')
    st, stext, shref, slink = p['side']
    out.append(f'''          </ol>
        </nav>

          <aside class="post-side-cta" aria-labelledby="side-cta-title" data-side-cta>
            <p class="post-side-cta__title" id="side-cta-title">{st}</p>
            <p class="post-side-cta__text">{stext}</p>
            <a class="btn btn--secondary post-side-cta__btn" data-roll href="../book-a-call">Book a call
              {ARROW}</a>
            <a class="post-side-cta__link" href="{shref}">{slink}</a>
          </aside>
        </div>

        <article class="legal post">
          <aside class="post-tldr" aria-labelledby="tldr-title">
            <p class="post-tldr__title" id="tldr-title">TL;DR</p>
            <ul>''')
    for b, t in p['tldr']:
        out.append(f'              <li><strong>{b}</strong> {t}</li>')
    out.append('            </ul>\n          </aside>\n\n          <div class="post-intro">')
    for para in p['intro']:
        out.append(f'            <p>{para}</p>')
    out.append('          </div>')
    i = 0
    for sid, _, h, blocks in p['sections']:
        i += sid != 'glance'
        num = '' if sid == 'glance' else f'<span class="post-num" aria-hidden="true">{i:02d}</span>'
        out.append(f'\n          <section class="legal-section" id="{sid}" aria-labelledby="{sid}-title">')
        out.append(f'            <h2 class="legal-section__title" id="{sid}-title">{h}{num}</h2>')
        for blk in blocks:
            out.append('            ' + blk.replace('class="post-table"', 'class="legal-table"'))
        out.append('          </section>')
    out.append(f'''
          <section class="legal-section post-faq" id="faq" aria-labelledby="faq-title">
            <h2 class="legal-section__title" id="faq-title">Questions</h2>
            <div class="home-faq__list">''')
    for q, a in p['faq']:
        out.append(f'''              <details class="home-faq__item" name="post-faq">
                <summary class="home-faq__q"><span>{q}</span>{FAQ_ICON}</summary>
                <div class="home-faq__a"><p>{a}</p></div>
              </details>''')
    nt, ntext, links = p['next']
    out.append(f'''            </div>
          </section>

          <aside class="post-next" aria-label="Related guides">
            <p class="post-next__title">{nt}</p>
            <p>{ntext}</p>
            <ul role="list">''')
    for href, label in links:
        out.append(f'              <li><a href="{href}">{label}</a></li>')
    out.append('            </ul>\n          </aside>\n')
    return curly('\n'.join(out))


def build(shell, p):
    slug = p['slug']
    url = f'{SITE}/blog/{slug}'
    mins = read_minutes(p)
    seo, desc = attr(curly(p['seo_title'])), attr(curly(p['desc']))
    s = shell
    s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', s)
    if 'name="robots"' not in s:
        s = s.replace('  <title>', '  <!-- DRAFT: not reviewed yet. Keep noindex until it is. -->\n  <meta name="robots" content="noindex, nofollow">\n  <title>', 1)
    else:
        s = s.replace('<meta name="robots"', '<!-- DRAFT: not reviewed yet. Keep noindex until it is. -->\n  <meta name="robots"', 1)
    s = re.sub(r'<title>[^<]*</title>', f'<title>{seo}</title>', s, 1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, s, 1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, s, 1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, s, 1)
    for k in ('og:title', 'twitter:title'):
        s = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*', lambda m: m.group(1) + seo, s, 1)
    for k in ('og:description', 'twitter:description'):
        s = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*', lambda m: m.group(1) + desc, s, 1)
    for k in ('og:image', 'twitter:image'):
        s = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*', lambda m: m.group(1) + og(p), s, 1)
    for k in ('og:image:alt', 'twitter:image:alt'):
        s = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*', lambda m: m.group(1) + cover_alt(p), s, 1)
    # JSON-LD: replace the three blocks (article, breadcrumbs, FAQ) with new ones
    blocks = list(re.finditer(r'  <script type="application/ld\+json">.*?</script>\n', s, re.S))
    assert len(blocks) == 3, (slug, len(blocks))
    s = s[:blocks[0].start()] + head_ld(p, url) + s[blocks[-1].end():]
    # Body: from the post header to just before the author box
    a = s.index('    <!-- Post header')
    b = s.index('          <!-- author -->')
    s = s[:a] + body(p, mins) + s[b:]
    assert s.count('<h1') == 1 and 'noindex, nofollow' in s
    return s


MORE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def card(p):
    href, t = 'blog/' + p['slug'], curly(p['title'])
    return f'''          <li>
            <article class="post-card">
              <a class="post-card__media" href="{href}" tabindex="-1" aria-label="{attr(t)}">
                <img src="assets/blog/{p["slug"]}/cover.jpg" alt="" width="1200" height="630" loading="lazy" decoding="async">
              </a>
              <div class="post-card__body">
                <p class="post-card__meta"><span>{p["category"]}</span> <span aria-hidden="true">·</span> <time datetime="{DATE}">{DATE_TEXT}</time> <span aria-hidden="true">·</span> {read_minutes(p)} min read</p>
                <h3 class="post-card__title"><a href="{href}">{t}</a></h3>
                <p class="post-card__text">{curly(p["desc"])}</p>
                <a class="post-card__more" href="{href}" aria-hidden="true" tabindex="-1">Read the post {MORE}</a>
              </div>
            </article>
          </li>'''


def update_blog_list():
    """Show every draft on blog.html, after the finished posts, between markers."""
    path = os.path.join(ROOT, 'blog.html')
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'\n          <!-- drafts -->.*?<!-- /drafts -->', '', s, flags=re.S)
    block = ('\n          <!-- drafts -->\n' + '\n'.join(card(p) for p in POSTS)
             + '\n          <!-- /drafts -->')
    start = s.index('<ul class="post-cards"')
    end = s.index('\n        </ul>', start)
    s = s[:end] + block + s[end:]
    # post count next to "All posts", counted from the cards in the list
    ul = s[start:s.index('\n        </ul>', start)]
    n = ul.count('<article class="post-card">')
    s, k = re.subn(r'(<h2 class="blog-list__title" id="posts-title">All posts)(?: <span class="blog-list__count"[^>]*>\d+</span>)?</h2>',
                   rf'\1 <span class="blog-list__count">{n}</span></h2>', s)
    assert k == 1
    open(path, 'w', encoding='utf-8').write(s)
    print('blog.html: added', len(POSTS), 'draft cards;', n, 'posts in all')


def main():
    shell = open(SHELL, encoding='utf-8').read()
    for p in POSTS:
        path = os.path.join(ROOT, 'blog', p['slug'] + '.html')
        open(path, 'w', encoding='utf-8').write(build(shell, p))
        print('built', 'blog/' + p['slug'] + '.html')
    update_blog_list()


DRAFTS = [('blog/' + p['slug'], p['crumb']) for p in POSTS]

if __name__ == '__main__':
    main()
