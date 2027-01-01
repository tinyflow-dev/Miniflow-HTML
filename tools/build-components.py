#!/usr/bin/env python3
"""Builds components.html: every component on the site, used ones first.

Run from the project folder after changing the site:
    python3 tools/build-components.py

A component counts as "in use" when it is visible on at least one page in LIVE.
When a page launches, add it to LIVE. To list a new component, add it to C.
"""
import glob, html, os, re, sys
from html.parser import HTMLParser

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

# Pages visitors can reach from the menus and footer (plus the 404 page)
LIVE = {'index': 'Homepage', 'sitemap': 'Sitemap', 'resources': 'Resources', 'blog': 'Blog', 'projects': 'Projects', 'reviews': 'Reviews', 'book-a-call': 'Book a call',
        'figma-to-webflow': 'Figma to Webflow', 'figma-to-astro': 'Figma to Astro', 'figma-to-nextjs': 'Figma to Next.js',
        'sanity-cms': 'Sanity CMS', 'white-label-partner': 'White-label partner', 'integrations': 'Integrations', 'webflow-pricing': 'Webflow pricing',
        'webflow-launch-checklist': 'Launch checklist', 'project-checklist': 'Project requirements',
        'figma-design-requirements': 'Figma requirements', 'wordpress-to-webflow-migration': 'Migration guide', 'saas-page-types': 'SaaS page types',
        'privacy-policy': 'Privacy', 'terms-of-use': 'Terms', 'cookie-policy': 'Cookies',
        'accessibility-statement': 'Accessibility', '404': '404 page'}
# Pages that exist but are hidden or drafts
DRAFT = {'webflow-accessibility': 'Webflow accessibility', 'reviewxpo-case-study': 'Reviewxpo case study', 'projects-v2': 'Projects v2', 'orum-case-study': 'Orum case study', 'nextjs-accessibility': 'Nextjs accessibility', 'csb-study-abroad-case-study': 'Csb study abroad case study', 'blog/white-label-webflow-development-for-agencies': 'Blog: white label webflow development for agencies', 'blog/website-redesign-or-rebuild': 'Blog: website redesign or rebuild', 'blog/website-conversion-audit-checklist': 'Blog: website conversion audit checklist', 'blog/webflow-vs-astro-vs-nextjs-for-marketing-sites': 'Blog: webflow vs astro vs nextjs for marketing sites', 'blog/webflow-cms-vs-headless-cms': 'Blog: webflow cms vs headless cms', 'blog/wcag-2-2-checklist-for-marketing-websites': 'Blog: wcag 2 2 checklist for marketing websites', 'blog/saas-website-pages-checklist': 'Blog: saas website pages checklist', 'blog/how-to-make-your-marketing-website-load-fast': 'Blog: how to make your marketing website load fast', 'blog/how-to-get-your-website-cited-in-ai-answers': 'Blog: how to get your website cited in ai answers', 'blog/figma-to-webflow-handoff-checklist': 'Blog: figma to webflow handoff checklist', 'astro-accessibility': 'Astro accessibility', 'figma-to-webflow-v2': 'Figma to Webflow, version 2', 'about': 'About', 'pricing': 'Pricing', 'pricing-v2': 'Pricing, version 2', 'book-a-call-v2': 'Book a call, version 2', 'accessible-web-development': 'Accessible web development', 'conversion-focused-websites': 'Conversion-focused websites', 'accessible-websites': 'Accessible websites', 'speed-and-seo-optimization': 'Speed and SEO optimization', 'website-speed-optimization': 'Website speed optimization', 'seo-optimization': 'SEO optimization', 'services': 'Services', 'web-design': 'Web design', 'brand-design': 'Brand design', 'design-systems': 'Design systems', 'strapi-cms': 'Strapi CMS', 'saas-glossary': 'SaaS glossary',
         'home-new': 'Homepage draft (home-new)', 'home-services': 'Homepage draft (services by menu)', 'oldhome': 'Old homepage', 'integrations-options': 'Integrations options',
         'style-guide': 'Style guide', 'index-status': 'Index status', 'meta-status': 'Meta status', 'internal': 'Internal pages',
         'blog/how-to-brief-a-webflow-agency': 'Blog post: brief an agency',
         'blog/webflow-seo-settings-before-launch': 'Blog post: SEO settings',
         'blog/webflow-vs-wordpress-for-marketing-teams': 'Blog post: Webflow vs WordPress',
         'blog/wordpress-to-webflow-migration-checklist': 'Blog post: migration checklist'}
# Sections taken off every page, kept only so the components page can show them
ARCHIVE = {'archive/closing-banner': 'Removed from the site', 'archive/homepage': 'Removed from the site',
           'archive/contact-form': 'Removed from the site', 'archive/service-headers': 'Removed from the site',
           'archive/nda-notes': 'Removed from the site', 'archive/service-reviews': 'Removed from the site'}
NAMES = {**LIVE, **DRAFT, **ARCHIVE}
POST = 'blog/wordpress-to-webflow-migration-checklist'
VOID = {'img', 'br', 'meta', 'link', 'input', 'hr', 'source', 'base', 'col', 'embed', 'wbr'}


class Node:
    __slots__ = ('tag', 'cls', 'hidden', 'a', 'b', 'top')


class Tree(HTMLParser):
    """Flat list of elements with their position in the source."""
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src, self.nodes, self.stack = src, [], []
        self.lines = [0] + [m.end() for m in re.finditer('\n', src)]
        self.feed(src)

    def pos(self):
        l, c = self.getpos()
        return self.lines[l - 1] + c

    def add(self, tag, attrs):
        n, at = Node(), dict(attrs)
        n.tag, n.cls, n.a = tag, (at.get('class') or '').split(), self.pos()
        n.b = n.a + len(self.get_starttag_text())
        n.hidden = 'hidden' in at or any(p.hidden for p in self.stack)
        n.top = bool(self.stack) and self.stack[-1].tag in ('main', 'body')
        self.nodes.append(n)
        return n

    def handle_starttag(self, tag, attrs):
        n = self.add(tag, attrs)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.add(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i].tag == tag:
                self.stack[i].b = self.src.index('>', self.pos()) + 1
                del self.stack[i:]
                break


PAGES = {}
for path in sorted(glob.glob('*.html') + glob.glob('blog/*.html')):
    key = path[:-5]
    if key in ('components', 'accessible-components'):  # pages that show components
        continue
    if key not in NAMES:
        sys.exit(f'{path} is new: add it to LIVE or DRAFT in this script.')
    src = open(path, encoding='utf-8').read()
    if key.startswith('blog/'):
        src = src.replace('="../', '="')
    PAGES[key] = Tree(src)
for key in ARCHIVE:
    PAGES[key] = Tree(open(f'tools/{key}.html', encoding='utf-8').read())


def find(key, sel, has='', no='', hidden=True):
    """Elements matching 'cls.other'. has / no: regex the element's code must / must not match."""
    t, need = PAGES[key], sel.split('.')
    out = []
    for n in t.nodes:
        if all(c in n.cls for c in need) and (hidden or not n.hidden):
            code = t.src[n.a:n.b]
            if (not has or re.search(has, code)) and not (no and re.search(no, code)):
                out.append(code)
    return out


def first(key, sel, n=0, **k):
    r = find(key, sel, **k)
    if len(r) <= n:
        sys.exit(f'"{sel}" not found on {key}')
    return re.sub(r'^(<\w+[^>]*?)\shidden(?=[\s>])', r'\1', r[n])


def S(name, text, sel, page, **k):
    """A full-width section."""
    return dict(name=name, text=text, sel=sel, page=page, kind='section', **k)


def E(name, text, sel, page, **k):
    """A small element, shown at its real size."""
    return dict(name=name, text=text, sel=sel, page=page, kind='element', **k)


CHECK = '<div class="req"><div class="req__inner container">{toc}<div class="req__groups">{x}</div></div></div>'
LEGAL = '<div class="req"><div class="req__inner container">{toc}<div class="legal">{x}</div></div></div>'
DARK = 'background:var(--color-dark-green)'
FIRST_BTN = r'^<\w+[^>]*class="[^"]*btn--'

C = [
    # Sections ---------------------------------------------------------------
    S('Navigation bar', 'Logo, links, two dropdowns and a button. Hover or click Services or Resources to open its menu.', 'nav', 'projects', has='nav__right', min=380),
    S('Navigation bar, logo only', 'Simple header without links, for pages with one goal.', 'nav', 'book-a-call', no='nav__right'),
    S('Homepage hero', 'Headline and buttons over the moving wave, with the draggable project slider (desktop only).', 'hero', 'index', has='class="stairs"', js=['hero-wave']),
    S('Homepage hero, vertical slider', 'Option B, kept for later. Headline on the left, projects looping up a vertical slider on the right; the cards above and below are smaller and faded.', 'hero', 'archive/homepage', has='class="vslide"'),
    S('Page header', 'Badge, title, intro and button at the top of inner pages.', 'req-hero', 'projects', no='post-crumbs'),
    S('Featured review', 'One highlighted quote with corner handles, under the homepage hero.', 'spotlight', 'index', pad=True),
    S('Featured review, with video', 'The highlighted quote beside a video review that plays when clicked. Removed from the homepage, kept here only.', 'spotlight', 'archive/homepage', has='vreview', pad=True),
    S('Client logos', 'A grid of company logos.', 'brands', 'index', pad=True),
    S('Project grid', 'Project cards with a screenshot, category and link.', 'projects', 'index'),
    S('Project grid, placeholders', 'The homepage project cards before the screenshots load: each one shows the grey placeholder picture.', 'projects', 'archive/homepage', has='projects-placeholder'),
    S('Reviews: one large, two small', 'The current reviews section, with a lime lead review.', 'voices', 'index'),
    S('Reviews: full-width rows', 'One review per row, with a coloured client panel.', 'stories', 'reviews', pad=True),
    S('Tech stack cards', 'Dark section listing the platforms you build on.', 'stack', 'index'),
    S('Improve cards', 'Four cards linking to the conversion, accessibility, speed and SEO pages, each with a pixel icon and three ticks.', 'improve', 'index'),
    S('Integrations, brand colours', 'Raised tool blocks with each logo in its own colour.', 'integrations.integrations--brand', 'archive/homepage'),
    S('Integrations, logo wall', 'Logo tiles with a +more tile that links to the Integrations page.', 'intwall', 'index'),
    S('Integrations list', 'One row per type of tool, with a title on the left and tool blocks on the right.', 'integ-group', 'integrations', wrap='<div class="integ integrations--brand"><div class="container">{x}</div></div>'),
    S('Why choose us', 'Four reasons in a 2 x 2 grid with square bullets.', 'svc-why', 'figma-to-webflow-v2'),
    S('Case studies', 'Screenshot beside the industry, platform, scope and what we did.', 'svc-studies', 'figma-to-webflow-v2'),
    S('Deliverables', 'What comes with every build, and what is added when needed.', 'svc-deliver', 'figma-to-webflow-v2'),
    S('White-label for agencies', 'Dark band explaining how agency partnerships work.', 'svc-agency', 'figma-to-webflow-v2'),
    S('Pricing, projects or monthly', 'A switch between one-time project prices and monthly plans.', 'pricing.wprice', 'webflow-pricing'),
    S("What's included", 'Two rows of moving labels with a pause button.', 'coverage', 'index', inline='coverage__toggle'),
    S('Contact section', 'Intro with three steps and the email card. The original closing block.', 'contact', 'index', inline='copy-email'),
    S('Closing banner', 'Dark banner with a Book a call button. Removed from every page, kept here only.', 'cta', 'archive/closing-banner'),
    S('FAQ, two columns', 'Intro on the left, questions on the right.', 'home-faq', 'projects'),
    S('Booking section', 'What happens on the call and what to have ready, beside the calendar (not loaded in this preview).', 'bk2', 'book-a-call'),
    S('Booking section, version 2', 'Intro and quote beside the Calendly calendar (not loaded in this preview).', 'book', 'book-a-call-v2'),
    S('Checklist with side menu', 'Numbered group of checklist items, with an On this page menu. One group shown.', 'req-group', 'project-checklist', wrap=CHECK, no='lc-item'),
    S('Tickable launch checklist', 'Checklist visitors can tick off, with a progress bar. One group shown.', 'lc-progress', 'webflow-launch-checklist', wrap=CHECK, show='req-group'),
    S('Process steps', 'Numbered steps in a row, at the end of the guides.', 'req-steps', 'webflow-launch-checklist'),
    S('Why migrate', 'Reasons and requirements, at the top of the migration guide.', 'mig-why', 'wordpress-to-webflow-migration'),
    S('Service page header', 'Headline beside a design and live picture you can drag to compare.', 'svc-hero', 'archive/service-headers', has='handoff', js=['handoff']),
    S('Figma to Astro header', 'Headline beside a picture of a Figma design turning into an Astro component, then a live site.', 'svc-hero', 'figma-to-astro', has='assets/stack/astro.png'),
    S('Figma to Next.js header', 'Headline beside a picture of a Figma design turning into Next.js code, then a live web app.', 'svc-hero', 'figma-to-nextjs', has='assets/stack/next.png'),
    S('Sanity CMS header', 'Headline beside a picture of content in Sanity Studio, the code that fetches it and the live site.', 'svc-hero', 'sanity-cms', has='assets/stack/sanity.png'),
    S('Figma to Webflow header', 'Headline beside a picture of a Figma design turning into code, then a live Webflow site.', 'svc-hero', 'figma-to-webflow', has='assets/stack/webflow.png'),
    S('CMS page header', 'Headline beside a small editor that updates the sample page as you type.', 'svc-hero', 'archive/service-headers', has='class="studio"', js=['live-edit']),
    S('NDA note', 'Orange block above the projects: our best work is under NDA, with locked previews that unlock when you hover the email button.', 'svc-nda.svc-nda--orange', 'figma-to-astro', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, lime', 'Earlier version: the same block in lime, replaced by orange.', 'svc-nda.svc-nda--lime-shots', 'archive/nda-notes', no='svc-nda--orange', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, pale lime', 'Earlier version: a slim pale lime box with a lock icon and a Book a call button.', 'svc-nda', 'archive/nda-notes', no=r'^<\w+[^>]*svc-nda--', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, dark', 'Earlier version: a dark green band with a lime button.', 'svc-nda.svc-nda--dark', 'archive/nda-notes', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, locked previews', 'Earlier version: grey box with the text beside three blurred, locked website previews.', 'svc-nda.svc-nda--shots', 'archive/nda-notes', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, stamp', 'Earlier version: solid lime with a large heading and a tilted UNDER NDA stamp.', 'svc-nda.svc-nda--lime', 'archive/nda-notes', no='lime-shots', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('NDA note, confidential file', 'Earlier version: the text beside a client list with blacked-out names and a Confidential label.', 'svc-nda.svc-nda--redact', 'archive/nda-notes', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('Figma to Webflow table', 'What each part of a design file becomes on the site.', 'svc-map', 'figma-to-webflow'),
    S('Platform choice', 'Two cards that help visitors pick between platforms.', 'svc-pick', 'figma-to-astro'),
    S('Code and hosting', 'The path from GitHub to the live site, and the hosts to choose from.', 'svc-ship', 'figma-to-nextjs'),
    S('CMS comparison', 'Webflow CMS and Sanity side by side, with a short answer.', 'svc-vs', 'sanity-cms'),
    S('Client story', 'A project screenshot beside the client\'s review. Removed from the service pages, kept here only.', 'svc-case', 'archive/service-reviews'),
    S('Service page client quote', 'The highlighted client quote the build and CMS pages showed. Removed from the service pages, kept here only.', 'spotlight', 'archive/service-reviews', pad=True),
    S('Proof facts', 'Four key facts in a row, from the design and improve service pages. Removed from those pages, kept here only.', 'a11y-sec', 'archive/service-reviews', has='a11y-proof--no-quote'),
    S('Why section with client quote', 'Client quote beside the key facts, from the design and improve service pages. Removed from those pages, kept here only.', 'a11y-sec', 'archive/service-reviews', has='a11y-quote'),
    S('Inside the build', 'Pick a layer to see the matching part of a sample page.', 'svc-inside', 'archive/service-headers'),
    S('What the quote depends on', 'What changes the price, and what every quote includes.', 'svc-cost', 'figma-to-webflow'),
    S('Handover list', 'Heading on the left, what the team gets on the right.', 'svc-care', 'figma-to-webflow'),
    S('Text page', 'Long text with a side menu, for legal pages and articles. One part shown.', 'legal-section', 'privacy-policy', wrap=LEGAL, no='post-check'),
    S('404 message', 'The page-not-found design.', 'nf', '404'),
    S('Footer, earlier version', 'White, with link columns and an outlined wordmark.', 'footer', 'archive/homepage'),
    S('Footer', 'Dark green, with a pixel edge and links in a framed grid.', 'foot', 'index'),
    S('Reviews: three equal cards', 'The earlier reviews design, replaced by the one with a lime lead review.', 'reviews', 'archive/homepage'),
    S('Homepage hero, earlier version', 'Squares light up on hover and click. No project slider.', 'hero', 'home-new', no='class="stairs"'),
    S('Brands and agencies', 'Two logo groups side by side: brands and partner agencies.', 'partners', 'home-new', pad=True),
    S('How we work', 'Process section with steps.', 'process', 'home-new', pad=True),
    S('Figma handoff banner', 'Dark banner that sits under the projects grid.', 'figma-cta', 'home-new', wrap='<section class="projects"><div class="container">{x}</div></section>'),
    S('Comparison table', 'Miniflow compared with the alternatives.', 'compare', 'home-new'),
    S('Pricing plans', 'Plan cards with features and prices.', 'pricing', 'pricing'),
    S('Two ways to work', 'A one-time project beside a monthly retainer: starting price, what we cover and what you get.', 'pv2-paths', 'pricing-v2'),
    S('Project or retainer table', 'One-time project and monthly retainer compared, row by row.', 'pv2-compare', 'pricing-v2'),
    S('Contact form', 'Project enquiry form. Not on any page; the email card is used instead.', 'form', 'archive/contact-form', wrap='<section class="contact"><div class="container">{x}</div></section>'),
    S('Team section', 'Team member cards.', 'team', 'about'),
    S('Blog post list', 'Post cards with a cover, date and summary.', 'blog-list', 'blog', no='blog-list--guides', pad=True),
    S('Guide cards', 'Links to the guides and checklists.', 'blog-list.blog-list--guides', 'blog', pad=True),
    S('Blog post header', 'Breadcrumb, title, author and date.', 'req-hero', POST, has='post-crumbs'),
    S('Blog post cover', 'Wide image under the post header.', 'post-cover', POST),
    S('Integrations, plain', 'Tool blocks in brand palette colours.', 'integrations', 'integrations-options', no=r'^<\w+[^>]*integrations--'),
    S('Integrations, single colour', 'Tool blocks with one-colour logos.', 'integrations.integrations--mono', 'integrations-options'),
    S('First homepage design', 'The whole page from before the redesign, kept for reference.', 'mf-page', 'oldhome'),
    S('Contact steps, numbered', 'The earlier steps list, replaced by the one with square bullets.', 'contact__steps', 'archive/homepage', no='steps--squares', wrap='<section class="contact"><div class="container">{x}</div></section>'),
    # Small elements ---------------------------------------------------------
    E('Button, primary', 'Green fill. The main action on a page.', 'btn.btn--primary', 'index', no='nav__cta'),
    E('Button, outline', 'The default button, for second actions.', 'btn', 'index', no=FIRST_BTN),
    E('Button, lime', 'Stands out on dark green.', 'btn.btn--secondary', 'index', bg=DARK),
    E('Button, light outline', 'Second action on dark green.', 'btn.btn--ghost-light', 'index', bg=DARK),
    E('Badge, tint', 'Small label above section titles.', 'badge.badge--tint', 'index'),
    E('Badge, lime', 'Section label for dark backgrounds.', 'badge.badge--lime', 'index', bg=DARK),
    E('Badge, light', 'Category tag on project cards.', 'badge.badge--light', 'index'),
    E('Logo', 'Logo mark with the wordmark. Hover to see it move.', 'logo', 'index'),
    E('Email card', 'Email address with send and copy buttons.', 'mail-card', 'index', inline='copy-email'),
    E('Table', 'Data table, used for the cookie list.', 'legal-table', 'cookie-policy', wrap='<div class="legal">{x}</div>'),
    E('Next guide link', 'Link card to the next guide.', 'req-next', 'figma-design-requirements'),
    E('Button, dark', 'Near-black fill.', 'btn.btn--dark', 'style-guide'),
    E('Button, green', 'Brighter green, for dark sections.', 'btn.btn--green', 'style-guide', bg=DARK),
    E('Button, white', 'White fill, for dark sections.', 'btn.btn--light', 'style-guide', bg=DARK),
    E('Badge, plain', 'The basic badge without a colour style.', 'badge', 'style-guide', no=r'^<\w+[^>]*class="[^"]*badge--'),
    E('Stat tag', 'A label with a number beside it.', 'tag', 'style-guide'),
    E('Link chip', 'Small rounded link with an icon.', 'chip', 'style-guide'),
    E('Card, white', 'Basic card with a footer.', 'card', 'style-guide', no=r'^<\w+[^>]*class="[^"]*card--', size=380),
    E('Card, outlined', 'Card with a border and icon tile.', 'card.card--outline', 'style-guide', size=380),
    E('Card, dark', 'Dark green card with the grid pattern.', 'card.card--dark', 'style-guide', size=380),
    E('Form field', 'Text input for forms.', 'field', 'style-guide', size=380),
    E('Article summary', 'Key points at the top of a blog post.', 'post-tldr', POST, wrap='<div class="legal">{x}</div>'),
    E('Article image', 'Image or diagram with a caption.', 'post-figure', POST, wrap='<div class="legal">{x}</div>'),
    E('Article checklist', 'Quick checklist at the end of a post.', 'post-check', POST, wrap='<div class="legal">{x}</div>'),
    E('Related guides', 'Links shown after a post.', 'post-next', POST, wrap='<div class="legal">{x}</div>'),
    E('Article side banner', 'Small Book a call card beside a post.', 'post-side-cta', POST, size=300),
]

SKIP_JS = {'local-links', 'reveal', 'nav-cta', 'post-cta', 'split'}


def document(c):
    """A small page holding one component, with the styles and scripts of the page it comes from."""
    t = PAGES[c['page']]
    k = {x: c[x] for x in ('has', 'no') if x in c}
    x = first(c['page'], c['show']) if 'show' in c else first(c['page'], c['sel'], **k)
    if 'pad' in c:  # sections that rely on the one above for their top space
        x = f'<div style="padding-top:64px">{x}</div>'
    if 'wrap' in c:
        toc = first(c['page'], 'req__toc') if '{toc}' in c['wrap'] else ''
        x = c['wrap'].replace('{toc}', toc).replace('{x}', x)
    x = re.sub(r'<iframe.*?</iframe>', '<p style="display:grid;place-items:center;min-height:420px;margin:0">Calendly calendar</p>', x, flags=re.S)
    # icons that live in a sprite elsewhere on the page
    have = set(re.findall(r'<symbol[^>]*id="([^"]+)"', x))
    if set(re.findall(r'<use href="#([^"]+)"', x)) - have:
        x = ''.join(find(c['page'], 'u-sr-sprite')) + x
    css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', t.src)
    js = [j for j in re.findall(r'<script src="js/([\w-]+)\.js"', t.src) if j not in SKIP_JS] + c.get('js', [])
    head = ''.join(f'<link rel="stylesheet" href="{u}">' for u in css)
    head += ''.join(f'<script src="js/{j}.js" defer></script>' for j in js)
    if c['kind'] == 'element':
        size = f'max-width:{c["size"]}px' if 'size' in c else ''
        x = f'<div style="padding:32px;{c.get("bg", "background:#fff")}"><div style="{size}">{x}</div></div>'
    if 'inline' in c:
        x += ''.join(s for s in re.findall(r'<script>.*?</script>', t.src, re.S) if c['inline'] in s)
    body = re.search(r'<body[^>]*>', t.src)[0]
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><base target="_blank">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">{head}'
            f'<style>body{{display:flow-root;margin:0;min-height:0}}</style></head>{body}{x}</body></html>')


used, unused, covered = [], [], set()
for c in C:
    covered.add(c['sel'].split('.')[0])
    k = {x: c[x] for x in ('has', 'no') if x in c}
    c['live'] = [] if c.get('off') else [p for p in LIVE if find(p, c['sel'], hidden=False, **k)]
    c['draft'] = [p for p in NAMES if p not in c['live'] and find(p, c['sel'], **k)]
    c['id'] = re.sub(r'[^a-z0-9]+', '-', c['name'].lower()).strip('-')
    (used if c['live'] else unused).append(c)

# Tell the person running this about sections nobody has listed yet
covered |= {'mf-hero', 'mf-columns', 'skip-link', 'req', 'container', 'options-intro', 'integ', 'svc-nda-section'}
for key, t in PAGES.items():
    for n in t.nodes:
        if n.top and key != 'style-guide' and n.cls and n.cls[0] not in covered and not set(n.cls) & covered and n.tag not in ('script', 'noscript', 'svg'):
            print(f'Not listed yet: .{n.cls[0]} on {key}')

esc = html.escape


def page_links(keys):
    return ', '.join(f'<a href="{"./" if k == "index" else k}">{esc(NAMES[k])}</a>' for k in keys)


# Toolbar above each preview: focus view button, then this block's sizes
EXPAND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SIZES = ('<button type="button" data-width="1440" aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4"/></svg>Desktop</button>'
         '<button type="button" data-width="768" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M11 18h2"/></svg>Tablet</button>'
         '<button type="button" data-width="375" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/></svg>Phone</button>')


def card(c, is_used):
    if is_used:
        where = f'<p class="cmp__where"><strong>Used on {len(c["live"])} page{"s" if len(c["live"]) != 1 else ""}:</strong> {page_links(c["live"])}</p>'
    elif all(p in ARCHIVE for p in c['draft']):
        where = '<p class="cmp__where"><strong>Not on any page.</strong> <span>Removed from the site and kept here only</span></p>'
    else:
        where = f'<p class="cmp__where"><strong>Found only on:</strong> {page_links(c["draft"])} <span>(hidden, draft or switched off)</span></p>'
    return f'''        <article class="cmp" id="{c['id']}">
          <div class="cmp__head">
            <h3 class="cmp__name">{esc(c['name'])}</h3>
            <span class="cmp__status cmp__status--{'used' if is_used else 'unused'}">{'In use' if is_used else 'Not in use'}</span>
            <code class="cmp__class">.{c['sel'].split('.')[-1]}</code>
            <p class="cmp__text">{esc(c['text'])}</p>
            {where}
          </div>
          <div class="ac-preview">
            <div class="ac-toolbar">
              <div class="ac-toolbar__start"><span class="ac-toolbar__label">Preview</span><button class="ac-expand" type="button" aria-haspopup="dialog" aria-label="Open {esc(c['name'])} in focus view" data-tip="Open in focus view">{EXPAND}</button></div>
              <div class="ac-sizes" role="group" aria-label="Preview size: {esc(c['name'])}">{SIZES}</div>
            </div>
            <div class="cmp__stage" data-kind="{c['kind']}" data-min="{c.get('min', 0)}" data-width="1440">
              <iframe class="cmp__frame" title="Preview: {esc(c['name'])}" data-doc="{esc(document(c))}"></iframe>
            </div>
          </div>
        </article>
'''


def part(pid, title, text, items, is_used):
    out = f'''    <section class="cmp-part" id="{pid}" aria-labelledby="{pid}-title">
      <div class="cmp-wrap">
        <h2 class="cmp-part__title u-h2" id="{pid}-title">{title} <span class="cmp-part__count">{len(items)}</span></h2>
        <p class="cmp-part__text u-body-4">{text}</p>
'''
    for kind, label in (('section', 'Sections'), ('element', 'Small elements')):
        group = [c for c in items if c['kind'] == kind]
        if not group:
            continue
        out += f'        <h3 class="cmp-part__sub">{label} ({len(group)})</h3>\n        <ul class="cmp-index" role="list">\n'
        out += ''.join(f'          <li><a href="#{c["id"]}">{esc(c["name"])}</a></li>\n' for c in group) + '        </ul>\n'
        out += ''.join(card(c, is_used) for c in group)
    return out + '      </div>\n    </section>\n'


guide = PAGES['style-guide'].src
head = guide[:guide.index('</head>')]
head = re.sub(r'<title>.*?</title>', '<title>Components | Miniflow</title>', head)
head = re.sub(r'(<meta name="description" content=")[^"]*', r'\1Every component on the Miniflow site: in use first, then not in use.', head)
page = head + f'''  <link rel="stylesheet" href="css/components.css?v=5">
  <script src="js/components.js?v=11" defer></script>
</head>
<!-- Made by tools/build-components.py. Don't edit by hand: run the script again instead. -->
<body>
  <header class="sg-header u-grid-bg">
    <div class="cmp-wrap">
      <span class="badge badge--lime">Design system</span>
      <h1 class="sg-header__title u-display">Miniflow <em>Components</em></h1>
      <p class="sg-header__lead u-body-4">Every component built for the site, shown live. Components in use come first, then those not in use. Colours, type and spacing are in the <a href="style-guide">style guide</a>.</p>
    </div>
  </header>

  <div class="cmp-bar">
    <div class="cmp-bar__inner cmp-wrap">
      <nav aria-label="Component lists">
        <a href="#in-use">In use <span>{len(used)}</span></a>
        <a href="#not-in-use">Not in use <span>{len(unused)}</span></a>
      </nav>
      <button type="button" class="cmp-bar__switch" data-device role="switch" aria-checked="false">Device mockup</button>
    </div>
  </div>

  <main>
{part('in-use', 'In use', 'Visible on at least one page that visitors can reach.', used, True)}
{part('not-in-use', 'Not in use', 'Built, but only on hidden pages, drafts or the style guide. Ready to use when you need them.', unused, False)}  </main>
</body>
</html>
'''
open('components.html', 'w', encoding='utf-8').write(page)
print(f'components.html: {len(used)} in use, {len(unused)} not in use')
for c in unused:
    print('  not in use:', c['name'], '|', ', '.join(c['draft']))
