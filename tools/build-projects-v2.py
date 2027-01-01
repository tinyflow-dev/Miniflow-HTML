#!/usr/bin/env python3
"""Build projects-v2.html: a version of projects.html where cards with a case
study link to it as well as to the live website.

projects.html stays the source: rerun this after changing it.
    python3 tools/build-projects-v2.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'projects.html'
OUT = ROOT / 'projects-v2.html'
DRAFT = True

# Live site URL (as written in projects.html) -> case study page (clean URL)
CASE_STUDIES = {
    'https://www.csbbd.com/': 'csb-study-abroad-case-study',
    'https://www.reviewxpo.com/': 'reviewxpo-case-study',
    'https://orum-tinyflow-rebuild.webflow.io/': 'orum-case-study',
}

# Projects not on projects.html yet, added after the card named in 'after'
EXTRA_CARDS = [{
    'after': 'https://www.csbbd.com/',
    'url': 'https://www.reviewxpo.com/',
    'name': 'ReviewXpo',
    'title': 'Reviewxpo.com',
    'tag': 'SaaS',
    'text': 'A Shopify app that collects and shows customer reviews.',
    'image': 'assets/projects/reviewxpo-preview.jpg',
}]

ARROW_OUT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
ARROW_RIGHT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'


def card(x):
    return f'''          <article class="project">
            <a class="project__media" href="{x['url']}" target="_blank" rel="noopener" tabindex="-1" aria-label="{x['name']} project">
              <img src="{x['image']}" alt="" width="1022" height="572" loading="lazy" decoding="async">
            </a>
            <div class="project__body">
              <div class="project__top">
                <h3 class="project__title u-h4">{x['title']}</h3>
                <span class="badge badge--light">{x['tag']}</span>
              </div>
              <p class="project__text">{x['text']}</p>
              <div class="project__footer">
                <a class="project__link" data-roll data-swap="diagonal" href="{x['url']}" target="_blank" rel="noopener">Visit website
                  {ARROW_OUT}
                  <span class="u-sr">({x['name']}, opens in a new tab)</span></a>
              </div>
            </div>
          </article>
'''


def add_case_study(article):
    m = re.search(r'class="project__media" href="([^"]+)"', article)
    if not m or m.group(1) not in CASE_STUDIES:
        return article
    url, cs = m.group(1), CASE_STUDIES[m.group(1)]
    name = re.search(r'aria-label="(.+?) project"', article).group(1)
    # The image opens the case study, on this site
    article = article.replace(
        f'class="project__media" href="{url}" target="_blank" rel="noopener" tabindex="-1" aria-label="{name} project"',
        f'class="project__media" href="{cs}" tabindex="-1" aria-label="{name} case study"')
    # Case study link first, live site second
    article = article.replace(
        '<div class="project__footer">',
        f'''<div class="project__footer project__footer--split">
                <a class="project__link project__link--case" data-roll href="{cs}">Read case study
                  {ARROW_RIGHT}
                  <span class="u-sr">({name})</span></a>''', 1)
    return article


def main():
    s = SRC.read_text()

    for x in EXTRA_CARDS:
        if x['url'] in s:
            continue
        i = s.index(f'class="project__media" href="{x["after"]}"')
        end = s.index('</article>', i) + len('</article>\n')
        s = s[:end] + '\n' + card(x) + s[end:]

    s = re.sub(r'          <article class="project">.*?</article>\n',
               lambda m: add_case_study(m.group(0)), s, flags=re.S)

    # Head: own URL, draft noindex, extra styles
    s = s.replace('/projects instead of /projects.html', '/projects-v2 instead of /projects-v2.html')
    s = s.replace('<link rel="canonical" href="https://miniflow.agency/projects">',
                  '<link rel="canonical" href="https://miniflow.agency/projects-v2">')
    s = s.replace('<meta property="og:url" content="https://miniflow.agency/projects">',
                  '<meta property="og:url" content="https://miniflow.agency/projects-v2">')
    s = re.sub(r'\s*<meta name="robots"[^>]*>', '', s)
    if DRAFT:
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n  <meta name="robots" content="noindex, nofollow">', 1) \
            if '<meta charset="utf-8">' in s else s.replace('<head>', '<head>\n  <meta name="robots" content="noindex, nofollow">', 1)
    s = s.replace('</head>', '  <link rel="stylesheet" href="css/projects-v2.css?v=1">\n</head>', 1)

    OUT.write_text(s)
    n = s.count('project__link--case')
    total = s.count('<article class="project">')
    print(f'{OUT.name}: {total} projects, {n} with a case study'
          + (' (draft: noindex)' if DRAFT else ''))


if __name__ == '__main__':
    main()
