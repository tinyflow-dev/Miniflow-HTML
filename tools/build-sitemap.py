#!/usr/bin/env python3
"""Builds sitemap.html: every public page of the site, grouped by category.

Run from the project folder:  python3 tools/build-sitemap.py
The page frame (head, navigation, footer) is copied from
accessibility-statement.html. Each card's description is read from that page's
meta description, so run this again after changing pages or adding one to PAGES.
Only list pages visitors can reach from the menu or footer: no drafts.
"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://miniflow.agency'

# (category, intro, [(file without .html, label)])
PAGES = [
    ('Main pages', 'Who we are, our work and how to reach us.', [
        ('index', 'Home'),
        ('projects', 'Projects'),
        ('reviews', 'Reviews'),
        ('book-a-call', 'Book a call'),
    ]),
    ('Services', 'What we design, build, add and improve, and the platforms we build on.', [
        ('services', 'All services'),
        ('web-design', 'Web design'),
        ('brand-design', 'Brand design'),
        ('design-systems', 'Design systems'),
        ('figma-to-webflow', 'Figma to Webflow'),
        ('figma-to-astro', 'Figma to Astro'),
        ('figma-to-nextjs', 'Figma to Next.js'),
        ('sanity-cms', 'Sanity CMS'),
        ('strapi-cms', 'Strapi CMS'),
        ('integrations', 'Integrations'),
        ('conversion-focused-websites', 'Conversion-focused websites'),
        ('accessible-websites', 'Accessible websites'),
        ('website-speed-optimization', 'Speed optimization'),
        ('seo-optimization', 'SEO optimization'),
        ('white-label-partner', 'White-label agency partner'),
    ]),
    ('Resources', 'Guides, checklists and articles you can use on your own project.', [
        ('resources', 'Resources'),
        ('blog', 'Blog'),
        ('figma-design-requirements', 'Figma design requirements'),
        ('project-checklist', 'Project requirements'),
        ('webflow-launch-checklist', 'Webflow launch checklist'),
        ('wordpress-to-webflow-migration', 'WordPress to Webflow migration'),
        ('saas-page-types', 'SaaS page types'),
    ]),
    ('Blog posts', 'Articles for marketing teams on Webflow, WordPress and moving between them.', [
        ('blog/wordpress-to-webflow-migration-checklist', 'WordPress to Webflow migration checklist'),
        ('blog/webflow-vs-wordpress-for-marketing-teams', 'Webflow vs WordPress'),
    ]),
    ('R&D', 'Patterns we research and test before they go on the site.', [
        ('accessible-components', 'Accessible components'),
    ]),
    ('Legal', 'How we handle your data and what you can expect from this site.', [
        ('privacy-policy', 'Privacy policy'),
        ('terms-of-use', 'Terms of use'),
        ('cookie-policy', 'Cookie policy'),
        ('accessibility-statement', 'Accessibility statement'),
    ]),
]

TITLE = 'Sitemap: every page on the Miniflow website | Miniflow'
DESC = 'Every page on the Miniflow website in one place: services, projects, reviews, resources and legal pages.'
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def describe(page):
    m = re.search(r'<meta name="description" content="([^"]*)"', read(page + '.html'))
    return m.group(1) if m else ''


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


total = sum(len(p) for _, _, p in PAGES)
jump = '\n'.join(
    f'          <li><a href="#{slug(c)}" data-roll>{html.escape(c)} <span>{len(p)}</span></a></li>' for c, _, p in PAGES)

groups = []
for cat, intro, pages in PAGES:
    cards = []
    for page, label in pages:
        href = './' if page == 'index' else page
        path = '/' if page == 'index' else '/' + page
        cards.append(f'''          <li>
            <a class="smap-card" href="{href}" aria-label="{html.escape(label)} page" aria-describedby="smap-{page.replace('/', '-')}">
              <span class="smap-card__top"><span class="smap-card__title">{html.escape(label)}</span><span class="smap-card__arrow">{ARROW}</span></span>
              <span class="smap-card__text" id="smap-{page.replace('/', '-')}">{describe(page)}</span>
              <span class="smap-card__path" aria-hidden="true">{path}</span>
            </a>
          </li>''')
    s = slug(cat)
    groups.append(f'''      <section class="smap-group" id="{s}" aria-labelledby="{s}-title">
        <div class="smap-group__head">
          <h2 class="smap-group__title u-h3" id="{s}-title">{html.escape(cat)} <span class="smap-group__count">({len(pages)})</span></h2>
          <p class="smap-group__intro">{html.escape(intro)}</p>
        </div>
        <ul class="smap-grid" role="list">
{chr(10).join(cards)}
        </ul>
      </section>''')

main = f'''  <main id="main" tabindex="-1">
    <!-- Made by tools/build-sitemap.py. Don't edit by hand: run the script again instead. -->

    <!-- Page header ====================================================== -->
    <header class="req-hero">
      <div class="container">
        <span class="badge badge--tint">Sitemap</span>
        <h1 class="req-hero__title u-h2" data-reveal>Every page on the site</h1>
        <p class="req-hero__lead u-body-4">All <strong class="smap-total">{total}</strong> pages of the Miniflow website, grouped by what they are for.</p>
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
{chr(10).join(groups)}
      </div>
    </div>
  </main>'''

s = read('accessibility-statement.html')
old_title = re.search(r'<title>([^<]*)</title>', s).group(1)
old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
s = s.replace(old_title, TITLE).replace(old_desc, DESC)
# the legal shell is noindex; the sitemap page is listed in sitemap.xml, so keep it indexable
s = re.sub(r'\n\s*<meta name="robots"[^>]*>', '', s, count=1)
s = s.replace(BASE + '/accessibility-statement', BASE + '/sitemap')
# social share image, made for this page
s = re.sub(r'https://miniflow\.agency/assets/og-[a-z0-9-]+\.jpg\?v=\d+', 'https://miniflow.agency/assets/og-sitemap.jpg?v=1', s)
s = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', lambda m: m.group(1) + 'Miniflow: Every page in one place. 24 pages in 6 categories, with pages grouped by category', s)
s = s.replace('<link rel="stylesheet" href="css/legal.css">', '<link rel="stylesheet" href="css/sitemap.css?v=11">')
s = s.replace('  <script src="js/toc.js" defer></script>\n', '')
s = re.sub(r'  <main id="main" tabindex="-1">.*?</main>', lambda _: main, s, count=1, flags=re.S)
assert 'legal-section' not in s and 'css/sitemap.css' in s and '/sitemap"' in s and s.count('og-sitemap.jpg') == 2

with open(os.path.join(ROOT, 'sitemap.html'), 'w', encoding='utf-8') as f:
    f.write(s)
print(f'sitemap.html: {total} pages in {len(PAGES)} categories')
