#!/usr/bin/env python3
"""Blog author: byline, author box and author page.

    python3 tools/build-author.py

- Every post in blog/ gets the author in its byline (linked to the author
  page), in its structured data (a Person, not the company) and in a short
  "Written by" box at the end of the article.
- author/<slug>.html lists all of the author's posts, drafts included, in Blog page order.

Head, navbar and footer come from a blog post (../ paths). Run again after
adding or editing a post. Fill in LINKEDIN to show the profile link.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://miniflow.agency'
e = html.escape

AUTHOR = {
    'name': 'Moshfequr Rahman',
    'slug': 'moshfequr-rahman',
    'title': 'Founder',
    'email': 'moshfequr@miniflow.agency',
    'linkedin': '',
    'photo': 'assets/team/moshfequr-rahman.avif',  # 240px square, shown in a circle
    'photo_jpg': 'assets/team/moshfequr-rahman.jpg',  # 400px, for the structured data  # personal LinkedIn URL: shown on the page and in the structured data once filled in
    # facts the site already states about Miniflow; replace with a personal bio when there is one
    'bio': ('Moshfequr Rahman is the founder of Miniflow, a website development studio that builds fast, '
            'CMS-ready websites on Webflow, Astro and Next.js for marketing teams and design agencies.'),
}
INDEX = False  # the author page stays out of search until reviewed
URL = f'{SITE}/author/{AUTHOR["slug"]}'
OUT = os.path.join(ROOT, 'author', AUTHOR['slug'] + '.html')
CSS = '  <link rel="stylesheet" href="../css/author.css">'


def initials():
    return ''.join(w[0] for w in AUTHOR['name'].split()[:2]).upper()


def avatar(cls, size, eager=False):
    """The photo in a circle, or initials when there is no photo. alt is empty: the name is right beside it."""
    if AUTHOR.get('photo'):
        load = '' if eager else ' loading="lazy"'
        return (f'<img class="{cls}" src="../{AUTHOR["photo"]}" alt="" width="{size}" height="{size}"{load} decoding="async">')
    return f'<span class="{cls}" aria-hidden="true">{initials()}</span>'


def person():
    p = {'@type': 'Person', 'name': AUTHOR['name'], 'url': URL, 'jobTitle': AUTHOR['title'],
         'worksFor': {'@type': 'Organization', 'name': 'Miniflow', 'url': f'{SITE}/'}}
    if AUTHOR.get('photo_jpg'):
        p['image'] = f'{SITE}/{AUTHOR["photo_jpg"]}'
    if AUTHOR['linkedin']:
        p['sameAs'] = [AUTHOR['linkedin']]
    return p


def links(prefix=''):
    out = [f'<a href="mailto:{AUTHOR["email"]}" data-roll>Email</a>']
    if AUTHOR['linkedin']:
        out.append(f'<a href="{e(AUTHOR["linkedin"])}" target="_blank" rel="noopener me" data-roll>LinkedIn'
                   '<span class="u-sr"> (opens in a new tab)</span></a>')
    return out


def author_box():
    items = ''.join(f'<li>{x}</li>' for x in links())
    return (f'          <!-- author -->\n'
            f'          <aside class="post-author" aria-label="About the author">\n'
            f'            {avatar("post-author__avatar", 56)}\n'
            f'            <div class="post-author__text">\n'
            f'              <p class="post-author__label">Written by</p>\n'
            f'              <p class="post-author__name"><a href="../author/{AUTHOR["slug"]}" rel="author" data-roll>{e(AUTHOR["name"])}</a>, {e(AUTHOR["title"])} of Miniflow</p>\n'
            f'              <p class="post-author__bio">{e(AUTHOR["bio"])}</p>\n'
            f'              <ul class="post-author__links" role="list">{items}<li><a href="../author/{AUTHOR["slug"]}" data-roll>All posts by {e(AUTHOR["name"].split()[0])}</a></li></ul>\n'
            f'            </div>\n'
            f'          </aside>\n'
            f'          <!-- /author -->\n')


def update_post(path):
    s = open(path, encoding='utf-8').read()
    src = s
    # byline
    s = re.sub(r'<(?:span|a) class="post-meta__author"[^>]*>[^<]*</(?:span|a)>',
               f'<a class="post-meta__author" href="../author/{AUTHOR["slug"]}" rel="author" data-roll>{e(AUTHOR["name"])}</a>', s)
    # structured data: author is a Person
    s, n = re.subn(r'"author": \{.*?\n  \}(?=,\n  "publisher")',
                   '"author": ' + json.dumps(person(), indent=2, ensure_ascii=False).replace('\n', '\n  '), s, count=1, flags=re.S)
    assert n == 1, 'no author block in the structured data of ' + path
    # author box at the end of the article
    s = re.sub(r'          <!-- author -->\n.*?          <!-- /author -->\n', '', s, flags=re.S)
    assert s.count('        </article>') == 1, 'expected one </article> in ' + path
    s = s.replace('        </article>', author_box() + '        </article>')
    if CSS not in s:
        s = s.replace('<link rel="stylesheet" href="../css/blog.css">', '<link rel="stylesheet" href="../css/blog.css">\n' + CSS, 1)
    if s != src:
        open(path, 'w', encoding='utf-8').write(s)
    return s


def post_info(slug, s):
    get = lambda pat: html.unescape(re.search(pat, s, re.S).group(1))
    return {
        'slug': slug,
        'title': get(r'<h1[^>]*>(.*?)</h1>'),
        'desc': get(r'<meta name="description" content="([^"]*)"'),
        'date': get(r'<time datetime="([^"]*)"'),
        'date_text': get(r'<time datetime="[^"]*">([^<]*)</time>'),
        'read': (re.search(r'(\d+ min read)', s) or re.search(r'()', s)).group(1),
    }


def blog_cards():
    """Post cards from blog.html, keyed by post slug, with paths made relative to author/."""
    src = open(os.path.join(ROOT, 'blog.html'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'          <li>\n            <article class="post-card">.*?          </li>', src, re.S):
        card = m.group(0)
        slug = re.search(r'href="blog/([^"#?]+)"', card).group(1)
        card = re.sub(r'(href|src)="(?!https?:|#|/|\.\./|mailto:)([^"]+)"', r'\1="../\2"', card)
        out[slug] = card
    return out


def page(shell, posts):
    top = shell[:shell.index('<main id="main"')]
    bottom = shell[shell.index('  <!-- Footer'):]
    title = f'{AUTHOR["name"]}, {AUTHOR["title"]} of Miniflow | Miniflow'
    desc = (f'Articles by {AUTHOR["name"]}, {AUTHOR["title"].lower()} of Miniflow, on Webflow, Astro and Next.js '
            'websites for marketing teams and agencies.')
    old = {k: re.search(p, top).group(1) for k, p in {
        'title': r'<title>([^<]*)</title>', 'desc': r'<meta name="description" content="([^"]*)"',
        'url': r'<link rel="canonical" href="([^"]*)"'}.items()}
    top = top.replace(old['title'], e(title)).replace(old['desc'], e(desc, quote=True)).replace(old['url'], URL)
    top = re.sub(r'\s*<!-- SAMPLE POST:.*?-->', '', top, flags=re.S)
    top = re.sub(r'\s*<meta name="robots" content="[^"]*">', '', top)
    if not INDEX:
        top = top.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                          '<meta name="viewport" content="width=device-width, initial-scale=1">\n  <meta name="robots" content="noindex, follow">', 1)
    top = top.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="profile">')
    top = re.sub(r'https://miniflow\.agency/assets/[^"]+\.jpg(?:\?v=\d+)?(?=")', f'{SITE}/assets/og-blog.jpg?v=1', top)
    top = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', r'\1Miniflow blog', top)
    ld = re.findall(r'  <script type="application/ld\+json">.*?</script>\n', top, re.S)
    profile = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': URL, 'name': title.replace(' | Miniflow', ''),
               'mainEntity': person()}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Resources', 'item': f'{SITE}/resources'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': f'{SITE}/blog'},
        {'@type': 'ListItem', 'position': 3, 'name': AUTHOR['name'], 'item': URL}]}
    blocks = ''.join(f'  <script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n  </script>\n'
                     for x in (profile, crumbs))
    top = top.replace(ld[0], blocks, 1)
    for x in ld[1:]:
        top = top.replace(x, '', 1)
    top = top.replace('<script src="../js/toc.js" defer></script>', '')
    bottom = bottom.replace('  <script src="../js/toc.js" defer></script>\n', '').replace('  <script src="../js/post-cta.js" defer></script>\n', '')

    # the same cards as the Blog page: copied from blog.html, with ../ paths
    listed = blog_cards()
    cards = []
    for p in posts:
        if p['slug'] in listed:
            cards.append(listed[p['slug']])
            continue
        meta = f'<time datetime="{p["date"]}">{e(p["date_text"])}</time>' + (f' <span aria-hidden="true">·</span> {p["read"]}' if p['read'] else '')
        cards.append(f'''          <li>
            <article class="post-card">
              <div class="post-card__body">
                <p class="post-card__meta">{meta}</p>
                <h3 class="post-card__title"><a href="../blog/{p["slug"]}">{e(p["title"])}</a></h3>
                <p class="post-card__text">{e(p["desc"])}</p>
              </div>
            </article>
          </li>''')
    contact = ''.join(f'<li>{x}</li>' for x in links())
    main = f'''  <main id="main" tabindex="-1">

    <!-- Author =========================================================== -->
    <header class="req-hero post-hero author-hero">
      <div class="container">
        <nav class="post-crumbs" aria-label="Breadcrumb">
          <ol role="list">
            <li><a href="../resources" data-roll>Resources</a></li>
            <li><a href="../blog" data-roll>Blog</a></li>
            <li aria-current="page">{e(AUTHOR["name"])}</li>
          </ol>
        </nav>
        <div class="author-hero__row">
          {avatar("author-hero__avatar", 80, eager=True)}
          <div>
            <h1 class="req-hero__title u-h2" data-reveal>{e(AUTHOR["name"])}</h1>
            <p class="author-hero__role">{e(AUTHOR["title"])}, Miniflow</p>
          </div>
        </div>
        <p class="req-hero__lead u-body-4">{e(AUTHOR["bio"])}</p>
        <ul class="author-hero__links" role="list">{contact}</ul>
      </div>
    </header>

    <!-- Posts ============================================================= -->
    <section class="blog-list author-posts" aria-labelledby="posts-title">
      <div class="container">
        <h2 class="blog-list__title" id="posts-title">Articles by {e(AUTHOR["name"].split()[0])} <span class="author-posts__count">{len(posts)}</span></h2>
        <ul class="post-cards" role="list">
{chr(10).join(cards)}
        </ul>
      </div>
    </section>

  </main>


'''
    return top + main + bottom


def main():
    blog = os.path.join(ROOT, 'blog')
    posts = []
    for f in sorted(os.listdir(blog)):
        if f.endswith('.html'):
            s = update_post(os.path.join(blog, f))
            # every post is listed, drafts included (they keep their own noindex tag)
            posts.append(post_info(f[:-5], s))
    # same order as the Blog page; posts not on it go last, newest first
    order = list(blog_cards())
    posts.sort(key=lambda p: p['date'], reverse=True)
    posts.sort(key=lambda p: order.index(p['slug']) if p['slug'] in order else len(order))
    shell = open(os.path.join(blog, 'how-to-brief-a-webflow-agency.html'), encoding='utf-8').read()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(page(shell, posts))
    print(f'author/{AUTHOR["slug"]}.html: {len(posts)} posts listed; bylines and author boxes updated'
          + ('' if AUTHOR['linkedin'] else ' (no LinkedIn link yet)'))


if __name__ == '__main__':
    main()
