#!/usr/bin/env python3
"""Builds case-study pages, one per project in CASES below.

Run from the project folder after changing a case study:
    python3 tools/build-case-study.py

The page frame (head, navbar, footer, contact block) is copied from
projects.html, so menu and footer changes there are picked up on the next run.

Pages are drafts while DRAFT is True: noindex, and not in the menu or
sitemap.xml. To publish one, set its DRAFT to False, run this again, link it
from its card on projects.html, and add it to tools/build-sitemap.py and
sitemap.xml.

Facts about the client come from their live website. Don't add results,
numbers or quotes here unless the client has confirmed them.
"""
import html, json, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

ARROW = '<svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" fill="currentColor"/></svg>'
OUT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'

CASES = [{
    'DRAFT': True,
    'shot_style': 'gradient',
    'file': 'csb-study-abroad-case-study.html',
    'name': 'CSB Study Abroad',
    'site': 'https://www.csbbd.com/',
    'site_label': 'csbbd.com',
    'image': 'assets/projects/csb/csb-home.jpg',  # full-width screenshot, 1920 wide
    'image_size': (1920, 1080),
    'image_alt': 'The CSB Study Abroad homepage, with the headline “Study abroad is closer than you think” and a “Start your journey now” button',
    'title': 'CSB Study Abroad: Webflow website case study | Miniflow',
    'desc': ('How Miniflow built the CSB Study Abroad website in Webflow: six destination guides, '
             'a scholarship assessment form and CMS pages the team runs themselves.'),
    'h1': 'A study-abroad website that takes students from first question to application',
    'lead': ('CSB Study Abroad has helped students in Bangladesh apply to universities overseas for over 18 years. '
             'Their website had to answer the questions students ask first, show why they can trust CSB, '
             'and turn that interest into requests for free counselling.'),
    'facts': [
        ('Client', 'CSB Study Abroad'),
        ('Industry', 'Education consultancy'),
        ('Offices', 'Dhaka and Sylhet, Bangladesh'),
        ('Platform', 'Webflow'),
    ],
    # Shown as tags under the intro
    'services': ['Web design', 'Webflow development', 'CMS setup', 'Forms'],
    # A client quote: (quote, name, role). Leave as None until the client has approved one.
    'quote': None,
    'ba_title': 'From a lot of information to one clear next step',
    'built_title': 'A Webflow site the CSB team runs themselves',
    # The challenge and our approach, side by side
    'challenge': ('CSB offers a lot: six destinations, more than 230 partner universities, a full list of services, '
                  'plus events and news every month. Put in front of a student all at once, that is a lot to sort through, '
                  'and the one thing CSB needs, a request for counselling, can get lost.'),
    'approach': ('We gave every destination the same set of sections: overview, admissions, intakes, programs, universities, '
                 'cost, cities, work rights, articles and questions, with tabs to jump between them. Proof and a call to action '
                 'sit on every page, and every button leads to one short form, so students always know the next step.'),
    # Screenshots of key pages: (file, caption, alt text)
    'gallery': [
        ('assets/projects/csb/csb-canada.jpg', 'Destination guide',
         'The Study in Canada page: a large photo of Vancouver, a “Get started for free” button and tabs for overview, admissions, intake, programs, universities, cost, cities, work, articles and Q&A'),
        ('assets/projects/csb/csb-apply.jpg', 'Scholarship assessment form',
         'The Apply now page: an illustration beside a form headed “Fill up the following form to get assessed for up to 70% scholarship”'),
        ('assets/projects/csb/csb-services.jpg', 'Services for students',
         'The Services for students page, with a photo of a counsellor and a student and the start of the student counselling section'),
        ('assets/projects/csb/csb-about.jpg', 'About CSB',
         'The About us page, with a group photo of the CSB team and a “Start your journey now” button'),
    ],
    'brief': [
        ('Students compare countries before anything else',
         'Students choose a country first, then a university. Each destination needed its own guide covering costs, intakes, work rights and common questions.'),
        ('Trust decides who they call',
         'Families are trusting an agency with a big decision, so proof had to be easy to find: years in business, partner universities, awards, accreditation and real student reviews.'),
        ('The team publishes every week',
         'Events, news, partner universities and courses change all the time. CSB’s counsellors needed to add them without asking a developer.'),
    ],
    'built': [
        ('Destination guides',
         'One page for each country: Australia, Canada, New Zealand, Malaysia, the UK and the USA. Each has cost tables in local currency and Bangladeshi taka, intakes, course lengths, cities, FAQs and related articles.'),
        ('Scholarship assessment form',
         'A short form that asks for level of study, destination and English test, so counsellors know what a student needs before the first call. Students can be assessed for scholarships of up to 70%.'),
        ('Content the team manages',
         'CMS collections for news, events, partner universities and courses, so the homepage and country pages stay current on their own.'),
        ('Proof on every page',
         'Key numbers, student reviews, partner quotes, awards from universities and the ICEF accreditation, placed beside the calls to action.'),
        ('A clear path to apply',
         'A three-step “Consult, Apply, Fly” section and “Request a callback” buttons on every service lead to the same application form.'),
        ('Services and about pages',
         'Counselling, university applications, visa guidance, accommodation and pre-departure briefings, each explained with a callback button.'),
    ],
    'pages': [
        ('Home', []),
        ('Destinations', ['Australia', 'Canada', 'New Zealand', 'Malaysia', 'UK', 'USA']),
        ('Services', []),
        ('About', []),
        ('Apply now', []),
        ('CMS', ['Blog', 'Events', 'Partner universities', 'Courses']),
    ],
    # CSB's own figures, as shown on their website. Not project results.
    'numbers': [
        ('18+', 'years helping students'),
        ('230+', 'partner universities'),
        ('9,500+', 'students placed'),
        ('40,000+', 'students counselled'),
    ],
    'numbers_note': 'CSB’s own figures, as shown on csbbd.com.',
    'more': [
        ('Riverside.fm', 'https://riverside.com/', 'assets/projects/riverside-preview.avif', (1022, 572), 'Podcast'),
        ('Gable.ai', 'https://www.gable.ai/', 'assets/projects/gable-preview.avif', (1022, 572), 'Data & AI'),
    ],
}, {
    'DRAFT': True,
    'shot_style': 'gradient',  # gradient | dark | mesh | grid | lime, or None for plain
    'file': 'reviewxpo-case-study.html',
    'name': 'ReviewXpo',
    'site': 'https://www.reviewxpo.com/',
    'site_label': 'reviewxpo.com',
    'image': 'assets/projects/reviewxpo/reviewxpo-home.jpg',  # full-width screenshot, 1920 wide
    'image_size': (1920, 1080),
    'image_alt': 'The ReviewXpo homepage, with the headline “Skyrocket Sales With Customer Reviews”, a “Boost Sales” button and review cards for Shopify and Wix stores',
    'title': 'ReviewXpo: Shopify app website case study | Miniflow',
    'desc': ('How Miniflow redesigned the ReviewXpo website in Webflow: a Shopify app landing page, '
             'clear pricing, and partner and affiliate pages that lead to installs.'),
    'h1': 'A website redesign for a Shopify reviews app, built to turn visitors into installs',
    'lead': ('ReviewXpo is a Shopify app that collects, moderates and shows customer reviews with the help of AI, '
             'used by more than 1,000 online stores. Its website had to explain the app in seconds, '
             'prove that it works and send store owners straight to the install.'),
    'facts': [
        ('Client', 'ReviewXpo'),
        ('Industry', 'SaaS, Shopify app'),
        ('Product', 'Customer reviews for Shopify and Wix'),
        ('Platform', 'Webflow'),
    ],
    'services': ['Website redesign', 'Webflow development', 'CMS setup'],
    # (quote, name, role, photo): from Arifur's review on reviews.html
    'quote': ('Miniflow took the time to understand my industry. They knew what our visitors wanted, and they did '
              'an exceptional job to meet those needs. We’ve seen great improvements in impression and conversion '
              'after the redesign. I vouch for them!',
              'Arifur Rahaman Naim', 'CEO at ReviewXpo', 'assets/reviews/arifur-rahaman-naim.png'),
    'ba_title': 'From a feature list to a reason to install',
    'challenge': ('ReviewXpo competes with much bigger review apps on the Shopify App Store. Store owners compare '
                  'a few apps in minutes, so the site had to say what the app does, show proof that it works and '
                  'answer pricing questions before a visitor moved on to the next listing.'),
    'approach': ('We built the redesign around the install. Every page leads to the Shopify App Store listing. '
                 'The Shopify reviews app page works as a long landing page with a step-by-step walkthrough, store '
                 'results and FAQs, and pricing, partner, affiliate and changelog pages answer what store owners '
                 'ask before they commit.'),
    'gallery': [
        ('assets/projects/reviewxpo/reviewxpo-shopify-reviews-app.jpg', 'Shopify reviews app page',
         'The Shopify reviews app page: the headline “Boost Sales Instantly With Automated Social Proof”, a “Boost Sales For Free” button, the stats 1000+ storefronts empowered and 34% more conversion, and review card graphics'),
        ('assets/projects/reviewxpo/reviewxpo-pricing.jpg', 'Pricing',
         'The pricing page: the headline “Propel Your ECom Store: More For Less”, a monthly and yearly switch, and four plans, Free, Starter at $9, Pro at $49 and Power at $99 a month'),
        ('assets/projects/reviewxpo/reviewxpo-affiliate.jpg', 'Affiliate program',
         'The affiliate page: the headline “Earn An Extra $1k/Month In Passive” beside an earnings calculator with sliders for referrals on each plan'),
        ('assets/projects/reviewxpo/reviewxpo-changelog.jpg', 'Changelog',
         'The changelog page: a dark header titled Changelog, year tabs for 2025, 2024 and 2023, and the latest update, version 4.12.1'),
    ],
    'brief': [
        ('Explain an AI product in seconds',
         'ReviewXpo collects, moderates, shows and replies to reviews. Visitors needed to understand all four steps at a glance, without reading a manual.'),
        ('Prove it works for stores like theirs',
         'Store owners trust other stores. Results, numbers and logos from real ReviewXpo customers had to sit right beside every call to action.'),
        ('Grow through partners, not just ads',
         'Apps, agencies and creators bring in new stores, so the site needed clear pages for partners and for an affiliate program.'),
    ],
    'built_title': 'A Webflow site that sells the app on every page',
    'built': [
        ('Shopify reviews app page',
         'A long landing page with headline stats, five steps from collecting to tracking reviews, store results, a guide with a table of contents and an FAQ.'),
        ('Pricing',
         'Four plans, Free, Starter, Pro and Power, with a monthly and yearly switch, a full comparison table and answers to billing questions.'),
        ('Store results',
         'Short customer stories from stores such as LushLuxe and Ben Shaker, each with two numbers and a link to the full case study.'),
        ('Partners and affiliates',
         'A partner directory with tabs for app, service, content and theme partners, and an affiliate page with an earnings calculator.'),
        ('Changelog',
         'Every release by year, so store owners can see the app is actively improved before they install it.'),
        ('Blog and comparisons',
         'A blog with guides and “ReviewXpo vs” comparison posts, written to answer the searches store owners make when choosing an app.'),
    ],
    'pages': [
        ('Home', []),
        ('Solutions', ['Shopify reviews app', 'Wix', 'eCommerce']),
        ('Features', []),
        ('Pricing', []),
        ('Grow with us', ['Partners', 'Affiliate program']),
        ('Resources', ['Blog', 'Help center', 'Changelog', 'Support']),
    ],
    # ReviewXpo's own figures, as shown on their website. Not project results.
    'numbers': [
        ('1,000+', 'online stores using the app'),
        ('50k+', 'reviews collected a month'),
        ('100+', 'partner collaborations'),
        ('4', 'plans, from free to Power'),
    ],
    'numbers_note': 'ReviewXpo’s own figures, as shown on reviewxpo.com.',
    'more': [
        ('Workstreet.com', 'https://www.workstreet.com/', 'assets/projects/workstreet-preview.avif', (1022, 574), 'Cybersecurity'),
        ('Riverside.fm', 'https://riverside.com/', 'assets/projects/riverside-preview.avif', (1022, 572), 'Podcast'),
    ],
}, {
    'DRAFT': True,
    'shot_style': 'gradient',
    'file': 'orum-case-study.html',
    'name': 'Orum',
    'site': 'https://orum-tinyflow-rebuild.webflow.io/',
    'site_label': 'the rebuild',
    'image': 'assets/projects/orum/orum-home.jpg',  # full-width screenshot, 1920 wide
    'image_size': (1920, 1080),
    'image_alt': 'The rebuilt Orum homepage, with the headline “Conversations that drive your sales growth”, “Get Started Free” and “Request Demo” buttons, and a row of customer logos',
    'title': 'Orum: SaaS website rebuilt in Webflow | Miniflow',
    'desc': ('How Miniflow rebuilt the Orum marketing site in Webflow: product, solution, customer, '
             'pricing and company pages made from one set of reusable sections.'),
    'h1': 'The Orum marketing site, rebuilt in Webflow page by page',
    'lead': ('Orum is an AI dialer for outbound sales teams: it automates the slow parts of calling so reps spend '
             'their day in conversations. We rebuilt its marketing site in Webflow, from the homepage to product, '
             'pricing and company pages, so the team can edit and add pages without a developer.'),
    'facts': [
        ('Website', 'Orum'),
        ('Industry', 'SaaS, sales software'),
        ('Product', 'AI dialer for outbound sales'),
        ('Platform', 'Webflow'),
    ],
    'services': ['Webflow development', 'Website rebuild', 'CMS setup', 'Interactions'],
    'quote': None,
    'ba_title': 'From one-off pages to a system of sections',
    'challenge': ('A SaaS site like Orum’s grows fast: every new feature, team type and integration needs a page. '
                  'Built as one-off pages, each launch means new design and development work, and pages slowly '
                  'stop matching each other.'),
    'approach': ('We rebuilt the site from a small set of reusable sections: a hero with product cards, feature '
                 'rows, logo strips, customer stories and a closing call to action. Product, solution and '
                 'customer pages are put together from the same parts, so a new page is mostly new copy.'),
    'gallery': [
        ('assets/projects/orum/orum-dialer.jpg', 'AI dialer page',
         'The AI dialer page: the headline “Work smarter, not harder, with AI”, “Get Started Free” and “Request Demo” buttons, and a photo of a rep with prospect note cards'),
        ('assets/projects/orum/orum-salesfloor.jpg', 'Salesfloor page',
         'The Salesfloor page: the centred headline “Bring back the buzz the Salesfloor.” above a photo of a busy office with a weekday badge row'),
        ('assets/projects/orum/orum-integration.jpg', 'Integrations',
         'The integrations page: the headline “Seamlessly integrate with your sales CRM” and cards for Salesforce, Outreach and Salesloft'),
        ('assets/projects/orum/orum-pricing.jpg', 'Pricing',
         'The pricing page: the headline “Build stronger customer relationships with Orum” and four plans, Free Trial, Launch, Ascend, marked most popular, and Beyond'),
    ],
    'brief': [
        ('Explain the product to three audiences',
         'Reps, sales managers and sales leaders each care about something different, so the site needed a clear path for each of them.'),
        ('Keep every page on brand',
         'Orum’s mint, blue and dark green look, its product cards and its photography had to stay the same from the homepage to the smallest feature page.'),
        ('Make new pages easy to add',
         'Feature, solution and customer pages keep coming. The marketing team needed to build them in Webflow without starting from scratch.'),
    ],
    'built_title': 'A Webflow site built from reusable sections',
    'built': [
        ('Homepage',
         'A hero with product cards, a scrolling logo strip, “How Orum works” feature rows, product cards, customer stories and a closing call to action.'),
        ('Product pages',
         'Pages for the AI dialer, Salesfloor and reporting, each built from the same hero, feature and proof sections.'),
        ('Solutions',
         'A page for each team type, starting with SDRs, with weekly stats cards that show the product in use.'),
        ('Integrations',
         'A grid of the CRMs and sales tools Orum connects to, such as Salesforce, Outreach and Salesloft.'),
        ('Pricing',
         'Four plans, from Free Trial to Beyond, and a three-step form that asks team size, contact preference and role before sales gets in touch.'),
        ('Customers and company',
         'A customer stories listing, an about page with values, benefits and open roles, a partners page and a blog.'),
    ],
    'pages': [
        ('Home', []),
        ('Product', ['Overview', 'AI dialer', 'Salesfloor', 'Reporting', 'Integrations']),
        ('Solutions', ['For SDRs']),
        ('Customers', []),
        ('Pricing', []),
        ('Company', ['About us', 'Partners', 'Blog']),
    ],
    # Counted from the rebuilt site. Not business results.
    'numbers': [
        ('12', 'pages in the rebuild'),
        ('5', 'product pages from one set of sections'),
        ('4', 'pricing plans'),
        ('3', 'steps in the pricing form'),
    ],
    'numbers_note': 'Counted from the rebuilt site, not Orum’s business results.',
    'more': [
        ('Workstreet.com', 'https://www.workstreet.com/', 'assets/projects/workstreet-preview.avif', (1022, 574), 'Cybersecurity'),
        ('Gable.ai', 'https://www.gable.ai/', 'assets/projects/gable-preview.avif', (1022, 572), 'Data & AI'),
    ],
}]



SHOT_STYLES = [
    ('gradient', 'Gradient', 'Forest green into lime.'),
    ('dark', 'Dark', 'Deep green with a soft glow behind the image.'),
    ('mesh', 'Mesh', 'Pale patches of mint, lime and cream.'),
    ('grid', 'Grid', 'Thin grid lines on cream.'),
    ('lime', 'Lime', 'Flat lime with a fine dot pattern.'),
    (None, 'Plain', 'No backdrop, just the image with a thin border.'),
]


def shot_label(c):
    """Draft helper: names the live style when the options are shown."""
    if not c.get('shot_compare'):
        return ''
    name = next(n for k, n, _ in SHOT_STYLES if k == c.get('shot_style'))
    return f'        <p class="cs-compare__label"><strong>Option 1: {name} (current).</strong></p>\n'


def shot_compare(c, w, h):
    """Draft helper: the other header styles, stacked under the live one."""
    if not c.get('shot_compare'):
        return ''
    out = '        <!-- Style options to compare (remove shot_compare when one is picked) -->\n'
    n = 1
    for key, name, note in SHOT_STYLES:
        if key == c.get('shot_style'):
            continue
        n += 1
        cls = 'cs-shot' + (f' cs-shot--{key}' if key else '')
        code = f"'{key}'" if key else 'None'
        out += f'''        <div class="cs-compare">
          <p class="cs-compare__label"><strong>Option {n}: {name}.</strong> {note} Set <code>'shot_style': {code}</code>.</p>
          <figure class="{cls}">
            <img src="{c["image"]}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">
          </figure>
        </div>
'''
    return out


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def build(c):
    url = 'https://miniflow.agency/' + c['file'][:-5]
    frame = open('projects.html', encoding='utf-8').read()
    top = frame[:frame.index('<main id="main"')]
    contact = frame[frame.index('    <!-- Contact'):frame.index('</main>')]
    reviews = frame[frame.index('    <!-- Reviews'):frame.index('    <!-- FAQ')]
    bottom = frame[frame.index('</main>'):]

    # Head: this page's title, description, address and structured data
    top = re.sub(r'<title>.*?</title>', f'<title>{esc(c["title"])}</title>', top)
    for prop in ('og:title', 'twitter:title'):
        top = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + attr(c['title']), top)
    for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        top = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + attr(c['desc']), top)
    top = top.replace('https://miniflow.agency/projects"', url + '"')
    top = top.replace('/projects instead of /projects.html', f'/{c["file"][:-5]} instead of /{c["file"]}')
    top = re.sub(r'(<meta (?:property|name)="(?:og|twitter):image:alt" content=")[^"]*',
                 lambda m: m.group(1) + attr(f'Miniflow case study: the {c["name"]} website'), top)
    top = re.sub(r'\s*<meta name="robots"[^>]*>', '', top)
    if c['DRAFT']:
        top = top.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="viewport"', 1)
    top = top.replace('<link rel="stylesheet" href="css/blog.css">',
                      '<link rel="stylesheet" href="css/blog.css?v=2">\n  <link rel="stylesheet" href="css/case-study.css?v=11">\n  <script src="js/case-study.js" defer></script>')
    top = top.replace('<link rel="stylesheet" href="css/blog.css?v=2">\n  <link rel="stylesheet" href="css/blog.css?v=2">',
                      '<link rel="stylesheet" href="css/blog.css?v=2">')

    ld = json.dumps([{
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': c['h1'],
        'description': c['desc'],
        'url': url,
        'image': 'https://miniflow.agency/' + c['image'],
        'about': {'@type': 'Organization', 'name': c['name'], 'url': c['site']},
        'author': {'@type': 'Organization', 'name': 'Miniflow', 'url': 'https://miniflow.agency/'},
        'publisher': {'@type': 'Organization', 'name': 'Miniflow', 'url': 'https://miniflow.agency/'},
    }, {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Projects', 'item': 'https://miniflow.agency/projects'},
            {'@type': 'ListItem', 'position': 2, 'name': c['name'], 'item': url},
        ],
    }], ensure_ascii=False, indent=2)
    top = re.sub(r'<script type="application/ld\+json">.*?</script>',
                 lambda m: '<script type="application/ld+json">\n' + ld + '\n  </script>', top, count=1, flags=re.S)

    facts = ''.join(f'          <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>\n' for k, v in c['facts'])
    facts += (f'          <div><dt>Website</dt><dd><a href="{c["site"]}" target="_blank" rel="noopener">{esc(c["site_label"])}'
              f'<span class="u-sr"> (opens in a new tab)</span></a></dd></div>\n')
    brief = ''.join(f'''          <li class="cs-point">
            <span class="cs-point__num" aria-hidden="true">{i:02d}</span>
            <h3 class="cs-point__title">{esc(t)}</h3>
            <p>{esc(p)}</p>
          </li>
''' for i, (t, p) in enumerate(c['brief'], 1))
    built = ''.join(f'''          <li class="cs-card">
            <h3 class="cs-card__title">{esc(t)}</h3>
            <p>{esc(p)}</p>
          </li>
''' for t, p in c['built'])

    def page_item(name, kids):
        sub = ''
        if kids:
            sub = '<ul role="list">' + ''.join(f'<li>{esc(k)}</li>' for k in kids) + '</ul>'
        return f'          <li><span>{esc(name)}</span>{sub}</li>\n'
    pages = ''.join(page_item(n, k) for n, k in c['pages'])
    numbers = ''.join(f'          <div class="cs-num"><dt>{esc(l)}</dt><dd>{esc(n)}</dd></div>\n' for n, l in c['numbers'])

    more = ''
    for name, href, img, (w, h), tag in c['more']:
        more += f'''          <article class="project">
            <a class="project__media" href="{href}" target="_blank" rel="noopener" tabindex="-1" aria-label="{attr(name)} project">
              <img src="{img}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">
            </a>
            <div class="project__body">
              <div class="project__top">
                <h3 class="project__title u-h4">{esc(name)}</h3>
                <span class="badge badge--light">{esc(tag)}</span>
              </div>
              <div class="project__footer">
                <a class="project__link" data-roll data-swap="diagonal" href="{href}" target="_blank" rel="noopener">Visit website
                  {OUT_ICON}
                  <span class="u-sr">({esc(name)}, opens in a new tab)</span></a>
              </div>
            </div>
          </article>
'''

    tags = ''.join(f'<li class="badge badge--light">{esc(t)}</li>' for t in c['services'])
    quote = ''
    if c.get('quote'):
        q, qn, qr, qimg = (list(c['quote']) + [''])[:4]
        face = f'<img class="spotlight__avatar" src="{qimg}" alt="" width="56" height="56" loading="lazy">' if qimg else ''
        # Same markup and styles as the featured review on the homepage (css/home-update.css)
        quote = f'''    <!-- Client quote: homepage featured review style ====================== -->
    <section class="cs-section cs-section--spotlight" aria-label="What the client says">
      <div class="container">
        <figure class="spotlight__card">
          <blockquote class="spotlight__quote">
            <p>“{esc(q)}”</p>
          </blockquote>
          <figcaption class="spotlight__client">
            <span class="spotlight__person">
              {face}
              <span class="spotlight__meta">
                <span class="spotlight__name">{esc(qn)}</span>
                <span class="spotlight__role">{esc(qr)}</span>
              </span>
            </span>
          </figcaption>
        </figure>
      </div>
    </section>

'''
    gallery = ''.join(f'''          <li>
            <figure class="cs-gallery__item">
              <a href="{src}" target="_blank" rel="noopener"><img src="{src}" alt="{attr(alt)}" width="1440" height="900" loading="lazy" decoding="async"><span class="u-sr"> (view full size)</span></a>
              <figcaption>{esc(cap)}</figcaption>
            </figure>
          </li>
''' for src, cap, alt in c['gallery'])

    w, h = c['image_size']
    main = f'''<main id="main" tabindex="-1">

    <!-- Header ============================================================ -->
    <header class="req-hero post-hero cs-hero">
      <div class="container">
        <div class="post-crumbs-row">
          <nav class="post-crumbs" aria-label="Breadcrumb"><ol role="list"><li><a href="projects" data-roll>Projects</a></li><li aria-current="page">{esc(c["name"])}</li></ol></nav>
          <span class="badge badge--tint">Case study</span>
        </div>
        <h1 class="req-hero__title u-h2" data-reveal>{esc(c["h1"])}</h1>
        <p class="req-hero__lead u-body-4">{esc(c["lead"])}</p>
        <div class="cs-services">
          <p class="cs-services__label" id="services-label">Services provided</p>
          <ul class="cs-services__list" role="list" aria-labelledby="services-label">{tags}</ul>
        </div>
        <div class="req-hero__actions">
          <a class="btn btn--primary" data-roll href="{c["site"]}" target="_blank" rel="noopener">Visit {esc(c["site_label"])}
            {ARROW}<span class="u-sr"> (opens in a new tab)</span></a>
          <a class="btn btn--secondary" data-roll href="book-a-call">Start a project
            {ARROW}</a>
        </div>
      </div>
    </header>

    <!-- Facts and screenshot =============================================== -->
    <section class="cs-intro" aria-label="Project overview">
      <div class="container">
        <dl class="cs-facts">
{facts}        </dl>
{shot_label(c)}        <figure class="cs-shot{(' cs-shot--' + c['shot_style']) if c.get('shot_style') else ''}">
          <img src="{c["image"]}" alt="{attr(c["image_alt"])}" width="{w}" height="{h}" fetchpriority="high" decoding="async">
        </figure>
{shot_compare(c, w, h)}      </div>
    </section>

{quote}    <!-- The brief =========================================================== -->
    <section class="cs-section" aria-labelledby="brief-title">
      <div class="container cs-split">
        <div class="cs-split__head">
          <span class="badge badge--light">The brief</span>
          <h2 class="cs-title u-h3" id="brief-title" data-reveal>What the website had to do</h2>
        </div>
        <ol class="cs-points" role="list">
{brief}        </ol>
      </div>
    </section>

    <!-- Challenge and approach ============================================ -->
    <section class="cs-section" aria-labelledby="ba-title">
      <div class="container">
        <div class="cs-head">
          <span class="badge badge--light">Challenge and approach</span>
          <h2 class="cs-title u-h3" id="ba-title" data-reveal>{esc(c["ba_title"])}</h2>
        </div>
        <div class="cs-ba">
          <div class="cs-ba__col">
            <h3 class="cs-ba__label">The challenge</h3>
            <p>{esc(c["challenge"])}</p>
          </div>
          <div class="cs-ba__col cs-ba__col--after u-grid-bg">
            <h3 class="cs-ba__label">Our approach</h3>
            <p>{esc(c["approach"])}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- What we built ======================================================= -->
    <section class="cs-section" aria-labelledby="built-title">
      <div class="container">
        <div class="cs-head">
          <span class="badge badge--light">What we built</span>
          <h2 class="cs-title u-h3" id="built-title" data-reveal>{esc(c["built_title"])}</h2>
        </div>
        <ul class="cs-cards" role="list">
{built}        </ul>
      </div>
    </section>

    <!-- Key pages ========================================================== -->
    <section class="cs-section" aria-labelledby="gallery-title">
      <div class="container">
        <div class="cs-head">
          <span class="badge badge--light">Key pages</span>
          <h2 class="cs-title u-h3" id="gallery-title" data-reveal>A closer look at the site</h2>
        </div>
        <ul class="cs-gallery" role="list">
{gallery}        </ul>
      </div>
    </section>

    <!-- Site map and numbers ================================================ -->
    <section class="cs-section" aria-labelledby="map-title">
      <div class="container cs-pair">
        <div class="cs-box u-grid-bg">
          <h2 class="cs-box__title" id="map-title">How the site is organised</h2>
          <ul class="cs-tree" role="list">
{pages}          </ul>
        </div>
        <div class="cs-box">
          <h2 class="cs-box__title">{esc(c["name"])} in numbers</h2>
          <dl class="cs-nums">
{numbers}          </dl>
          <p class="cs-note">{esc(c["numbers_note"])}</p>
        </div>
      </div>
    </section>

{reviews}    <!-- More projects ======================================================= -->
    <section class="projects projects--page cs-more" aria-labelledby="more-title">
      <div class="container">
        <div class="cs-head cs-head--row">
          <h2 class="cs-title u-h3" id="more-title">More projects</h2>
          <a class="btn btn--secondary" data-roll href="projects">See all projects
            {ARROW}</a>
        </div>
        <div class="projects__grid">
{more}        </div>
      </div>
    </section>

{contact}'''
    note = f'<!-- Made by tools/build-case-study.py. Edit the case study there and run it again. -->\n  '
    open(c['file'], 'w', encoding='utf-8').write(top + note + main + '  ' + bottom.lstrip())
    print(f'{c["file"]}' + (' (draft: noindex)' if c['DRAFT'] else ''))


for c in CASES:
    build(c)
