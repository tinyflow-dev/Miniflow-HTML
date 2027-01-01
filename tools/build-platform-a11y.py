#!/usr/bin/env python3
"""Builds the accessibility pages for each platform:
webflow-accessibility.html, astro-accessibility.html, nextjs-accessibility.html.

Run from the project folder after changing the copy below:
    python3 tools/build-platform-a11y.py

The page frame (head, navbar, contact block, footer) and the styles come from
accessible-websites.html, the general accessibility page these sit under.

The pages are drafts while DRAFT is True: noindex, and not in the menu or
sitemap.xml. To publish them, set DRAFT = False, run this again, and add them
to tools/build-nav.py, tools/build-sitemap.py and sitemap.xml.
"""
import html, json, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

DRAFT = True

ARROW = '<svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" fill="currentColor"/></svg>'
CHEV = '<svg class="btn__icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
YES = '<svg class="mark mark--yes" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FAQ_ICON = '<span class="home-faq__icon" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'

# Shared by every page -------------------------------------------------------
SHARED_FAQ = [
    ('What does WCAG 2.2 AA mean?',
     'WCAG is the international standard for web accessibility, and AA is the level most laws and companies ask for. '
     'It covers things like colour contrast, keyboard use, visible focus, form labels and content that moves.'),
    ('Do accessibility overlays or plugins make a site accessible?',
     'No. A plugin can’t fix missing labels, a menu that only works with a mouse or a confusing page structure. '
     'Those have to be built right in the site itself.'),
]

PAGES = [{
    'file': 'webflow-accessibility.html',
    'platform': 'Webflow',
    'title': 'Accessible Webflow websites, WCAG 2.2 AA | Miniflow',
    'desc': ('Accessible Webflow websites built to WCAG 2.2 AA: semantic tags, keyboard-friendly '
             'menus and forms, calm interactions and testing beyond the Audit panel.'),
    'h1': 'Accessible Webflow websites.',
    'lead': ('We build Webflow websites that everyone can use, to WCAG 2.2 level AA. Your team keeps editing in '
             'the Designer and the CMS, and the site stays accessible as it grows.'),
    'short': [
        ('Built to WCAG 2.2 AA in Webflow:', 'the standard most laws and companies ask for, met with Webflow’s own tools and a little custom code.'),
        ('Safe for your team to edit:', 'accessible components and CMS fields, so new pages stay accessible without a developer.'),
        ('Tested beyond the Audit panel:', 'Webflow’s audit catches some issues. We also test with a keyboard, a screen reader and zoom.'),
    ],
    'gaps_lead': 'Webflow can build accessible sites, but it doesn’t do it for you. These are the problems we find most often when we review a Webflow site.',
    'gaps': [
        ('&lt;div&gt;', 'Everything is a div',
         'Div blocks are the default, so pages often have no header, nav, main or footer. Screen reader users lose the shortcuts they rely on.'),
        ('H2 → H5', 'Headings picked for their size',
         'A heading tag gets chosen because it looks right, so the outline jumps from H2 to H5 and stops making sense.'),
        ('Menu ▾', 'Menus that need a mouse',
         'Custom dropdowns and mega menus built with interactions often can’t be opened with a keyboard, and don’t say whether they’re open.'),
        ('alt=""', 'CMS images with no alt text',
         'Images added through the CMS have no alt text unless a field is set up for it and filled in every time.'),
        ('outline: 0', 'Focus outlines removed',
         'The browser’s focus ring is often styled away, and nothing replaces it, so keyboard users can’t see where they are.'),
        ('Motion', 'Interactions that never stop',
         'Scroll animations, sliders and looping effects play for everyone, including people who’ve asked their device to reduce motion.'),
    ],
    'gives': [
        'A Tag setting for div blocks: header, nav, main, section, footer and more',
        'Alt text fields on images, and alt text you can bind to a CMS field',
        'Custom attributes, so elements can carry ARIA labels and states',
        'Focus and focus-visible states in the Style panel',
        'An Audit panel that flags missing alt text and skipped headings',
    ],
    'adds': [
        'The right tag on every section, with one H1 and headings in order',
        'Required alt text fields in every CMS collection that holds images',
        'Menus, tabs and dialogs from our tested components, with the right ARIA states',
        'A visible focus style on every link, button and field',
        'Reduced-motion versions of every interaction, and pause buttons for moving content',
        'Form labels, clear errors and announced success messages on Webflow forms',
    ],
    'faq': [
        ('Is Webflow good for accessibility?',
         'Yes, when the site is built with care. Webflow gives you semantic tags, alt text, custom attributes and focus states, '
         'but it doesn’t add them for you. The result depends on how the site is built and tested.'),
        ('Is Webflow’s Audit panel enough?',
         'It’s a good start, but no. Automated checks find only part of the problems. Whether a menu works with a keyboard, '
         'or a page makes sense to a screen reader, has to be tested by a person.'),
        ('Will the site stay accessible when our team adds pages?',
         'That’s the goal. We build reusable components and CMS fields with accessibility built in, and show your team '
         'what to check, such as alt text and heading order, when they publish.'),
        ('Can you fix our existing Webflow site?',
         'Yes. We review it against WCAG 2.2 AA, give you a list of what to fix in order of impact, and fix it as a one-time '
         'project or on a monthly retainer.'),
    ],
    'related': ('figma-to-webflow', 'Figma to Webflow'),
}, {
    'file': 'astro-accessibility.html',
    'platform': 'Astro',
    'title': 'Accessible Astro websites, WCAG 2.2 AA | Miniflow',
    'desc': ('Accessible Astro websites built to WCAG 2.2 AA: semantic HTML first, islands that work with '
             'a keyboard, accessible view transitions and real testing.'),
    'h1': 'Accessible Astro websites.',
    'lead': ('We build Astro websites that everyone can use, to WCAG 2.2 level AA. Astro sends plain, fast HTML, '
             'and we make sure every interactive part on top of it works for everyone.'),
    'short': [
        ('Built to WCAG 2.2 AA in Astro:', 'the standard most laws and companies ask for, starting from clean, semantic HTML.'),
        ('Fast for everyone:', 'little or no JavaScript by default, which helps people on older phones and slow connections too.'),
        ('Tested, not assumed:', 'Astro’s dev toolbar flags some issues. We also test with a keyboard, a screen reader and zoom.'),
    ],
    'gaps_lead': 'Astro gives you a great starting point, but the interactive parts are where accessibility usually breaks. These are the problems we look for.',
    'gaps': [
        ('client:load', 'Islands that break the keyboard',
         'Interactive islands built in React, Vue or Svelte often use clickable divs instead of buttons, so they can’t be reached with Tab.'),
        ('Hydrating…', 'Buttons that do nothing yet',
         'An island can show up before its JavaScript loads. If a menu button does nothing for a second, people think the site is broken.'),
        ('View transitions', 'Page changes nobody hears',
         'With client-side navigation, the new page has to be announced and focus put somewhere sensible, or screen reader users get lost.'),
        ('## → ####', 'Markdown with messy headings',
         'Blog posts and docs written in Markdown or MDX often skip heading levels, and the page outline stops making sense.'),
        ('alt=""', 'Images described badly',
         'Astro asks for alt text on its Image component, but an empty or vague value still gets through. Alt text has to say something useful.'),
        ('Motion', 'Animations for everyone',
         'Scroll effects and animated islands play even for people who’ve asked their device to reduce motion.'),
    ],
    'gives': [
        'Plain HTML by default, so headings, links and forms work without JavaScript',
        'An Image component that asks for alt text on every image',
        'A dev toolbar that flags common accessibility problems while we build',
        'View transitions that announce the new page and turn off their animations when reduced motion is on',
        'Islands, so JavaScript loads only where it’s needed',
    ],
    'adds': [
        'Native buttons, links and form fields in every island, never clickable divs',
        'Islands that make sense before they load, with a working fallback where possible',
        'Focus moved to the right place after every client-side page change',
        'Content collections with checks for alt text and heading order',
        'Menus, tabs and dialogs from our tested components',
        'Reduced-motion versions of our own animations',
    ],
    'faq': [
        ('Is Astro good for accessibility?',
         'Yes. Astro sends plain HTML with little or no JavaScript, which is a strong starting point. The interactive islands, '
         'menus and forms still have to be built and tested with care.'),
        ('Do Astro view transitions work with screen readers?',
         'They can. Astro announces the new page title after a client-side navigation. We also check where focus lands and '
         'that animations stop when reduced motion is on.'),
        ('Can you use React or Vue components and keep the site accessible?',
         'Yes. We use them as islands where they add something, and build them with native elements, keyboard support and '
         'the right ARIA states, or use well-tested libraries.'),
        ('Can you move our site to Astro and fix accessibility on the way?',
         'Yes. A rebuild is a good time to fix the page structure, headings, forms and contrast, so the new site starts out accessible.'),
    ],
    'related': ('figma-to-astro', 'Figma to Astro'),
}, {
    'file': 'nextjs-accessibility.html',
    'platform': 'Next.js',
    'title': 'Accessible Next.js websites, WCAG 2.2 AA | Miniflow',
    'desc': ('Accessible Next.js websites built to WCAG 2.2 AA: semantic React components, focus handled on '
             'route changes, accessible forms and real testing.'),
    'h1': 'Accessible Next.js websites.',
    'lead': ('We build Next.js websites that everyone can use, to WCAG 2.2 level AA. Fast pages, interactive features '
             'and a headless CMS, without leaving keyboard and screen reader users behind.'),
    'short': [
        ('Built to WCAG 2.2 AA in Next.js:', 'the standard most laws and companies ask for, in every React component we write.'),
        ('Checked as we code:', 'linting for accessibility mistakes in the code, then tests in the browser before every release.'),
        ('Tested, not assumed:', 'we test with a keyboard, a screen reader and zoom, not only automated tools.'),
    ],
    'gaps_lead': 'Next.js doesn’t stop you building an accessible site, but React makes some mistakes very easy. These are the ones we look for.',
    'gaps': [
        ('onClick', 'Clickable divs',
         'A div with a click handler looks like a button but can’t be reached with Tab or pressed with Enter, and a screen reader doesn’t call it a button.'),
        ('router.push', 'Lost focus after a page change',
         'After a client-side navigation, focus can stay on the link that was clicked, so keyboard and screen reader users start in the wrong place.'),
        ('Loading…', 'Changes nobody hears',
         'Loading states, filters and form results update the page silently. Without a live region, screen reader users don’t know anything happened.'),
        ('aria-*', 'ARIA used wrongly',
         'Custom components with the wrong roles or states can be worse than none, telling assistive technology something that isn’t true.'),
        ('&lt;Modal&gt;', 'Dialogs that trap or leak focus',
         'Modals and drawers often let focus slip behind them, or don’t return it to the button that opened them.'),
        ('Motion', 'Animation libraries everywhere',
         'Page and scroll animations play for everyone, including people who’ve asked their device to reduce motion.'),
    ],
    'gives': [
        'A route announcer that reads out the new page after a client-side navigation',
        'An Image component that asks for alt text',
        'Accessibility lint rules in the default ESLint setup',
        'A lang attribute and page titles set per route through the Metadata API',
        'Server rendering, so content is in the HTML before JavaScript loads',
    ],
    'adds': [
        'Native buttons, links and form fields in every component',
        'Focus moved to the main heading or content after route changes, where it helps',
        'Live regions for loading states, filters and form results',
        'Dialogs, menus and tabs from our tested components or proven libraries',
        'Reduced-motion versions of page and scroll animations',
        'Keyboard, screen reader and zoom tests on every key page',
    ],
    'faq': [
        ('Is Next.js good for accessibility?',
         'Yes. Next.js has a route announcer, alt text checks on images and accessibility lint rules. But most of a site is your '
         'own React components, and those have to be built and tested with care.'),
        ('Does Next.js handle focus when the page changes?',
         'It announces the new page, but focus can stay where it was. We check every key route and move focus where it helps '
         'keyboard and screen reader users.'),
        ('Which component libraries do you use?',
         'We use our own tested components, or well-known accessible libraries for complex widgets, and test the result either '
         'way, because a library alone doesn’t guarantee an accessible page.'),
        ('Can you fix accessibility in our existing Next.js app?',
         'Yes. We review it against WCAG 2.2 AA, list what to fix in order of impact, and fix it in your codebase as a project or on a retainer.'),
    ],
    'related': ('figma-to-nextjs', 'Figma to Next.js'),
}]


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def nb(s):
    """Keep the last two words of a heading together, like the rest of the site."""
    i = s.rfind(' ')
    return s if i < 0 else s[:i] + '&nbsp;' + s[i + 1:]


frame = open('accessible-websites.html', encoding='utf-8').read()
TOP = frame[:frame.index('<main id="main"')]
BOTTOM = frame[frame.index('    <!-- Contact'):]

# Shared parts of <main>, copied from accessible-websites.html so they stay the same
def cut(start, end):
    return frame[frame.index(start):frame.index(end)]

DECO = re.search(r'<div class="dsx-deco acx-deco".*?</div>\n', frame, re.S).group(0)
CHECKS = cut('    <section class="a11y-sec a11y-sec--white" aria-labelledby="checks-title">', '    <!-- Why')
PROOF = cut('    <section class="a11y-sec" aria-labelledby="proof-title">', '    <!-- Who')


def build(p):
    name = p['platform']
    slug = p['file'][:-5]
    url = 'https://miniflow.agency/' + slug

    top = re.sub(r'<title>.*?</title>', f'<title>{esc(p["title"])}</title>', TOP)
    for prop in ('og:title', 'twitter:title'):
        top = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + attr(p['title']), top)
    for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        top = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + attr(p['desc']), top)
    top = top.replace('https://miniflow.agency/accessible-websites"', url + '"')
    top = top.replace('/accessible-websites instead of /accessible-websites.html', f'/{slug} instead of /{p["file"]}')
    top = re.sub(r'\s*<meta name="robots"[^>]*>', '', top)
    if DRAFT:
        top = top.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="viewport"', 1)

    top = re.sub(r'\s*<link rel="stylesheet" href="css/platform-a11y\.css[^"]*">', '', top)
    top = top.replace('<link rel="stylesheet" href="css/improve-pages.css">',
                      '<link rel="stylesheet" href="css/improve-pages.css">\n  <link rel="stylesheet" href="css/blog.css?v=2">\n  <link rel="stylesheet" href="css/platform-a11y.css?v=2">')
    faq = p['faq'] + SHARED_FAQ
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'Service', 'name': f'Accessible {name} websites', 'serviceType': 'Web development', 'url': url,
         'description': p['desc'], 'areaServed': 'Worldwide',
         'provider': {'@type': 'Organization', 'name': 'Miniflow', 'url': 'https://miniflow.agency/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Accessible websites', 'item': 'https://miniflow.agency/accessible-websites'},
            {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
    ]}, ensure_ascii=False, indent=2)
    top = re.sub(r'<script type="application/ld\+json">.*?</script>',
                 lambda m: '<script type="application/ld+json">\n' + ld + '\n  </script>', top, count=1, flags=re.S)

    deco = DECO.replace('<span class="ipx-chip">WCAG 2.2&nbsp;AA</span>',
                        f'<span class="ipx-chip">{esc(name)} · WCAG 2.2&nbsp;AA</span>')
    short = ''.join(f'            <li>{YES}<span><strong>{esc(t)}</strong> {esc(d)}</span></li>\n' for t, d in p['short'])
    gaps = ''.join(f'          <li class="a11y-card"><div class="dsm-art" aria-hidden="true"><span class="ip-tag">{art}</span></div>'
                   f'<h3 class="a11y-card__title">{nb(esc(t))}</h3><p>{esc(d)}</p></li>\n' for art, t, d in p['gaps'])
    gives = ''.join(f'<li>{YES}<span>{esc(x)}</span></li>' for x in p['gives'])
    adds = ''.join(f'<li>{YES}<span>{esc(x)}</span></li>' for x in p['adds'])
    faqs = ''.join(f'''          <details class="home-faq__item" name="home-faq"{" open" if i == 0 else ""}>
            <summary class="home-faq__q"><span>{nb(esc(q))}</span>{FAQ_ICON}</summary>
            <div class="home-faq__a"><p>{esc(a)}</p></div>
          </details>
''' for i, (q, a) in enumerate(faq))
    others = [x for x in PAGES if x is not p]
    rel_href, rel_label = p['related']
    more = ', '.join(f'<a href="{o["file"][:-5]}">{esc(o["platform"])}</a>' for o in others)

    main = f'''<main id="main" tabindex="-1">

    <!-- Header =========================================================== -->
    <header class="req-hero a11y-hero dsx-hero">
      <div class="container">
        {deco}        <div class="post-crumbs-row">
          <nav class="post-crumbs" aria-label="Breadcrumb"><ol role="list"><li><a href="accessible-websites" data-roll>Accessible websites</a></li><li aria-current="page">{esc(name)}</li></ol></nav>
        </div>
        <h1 class="req-hero__title u-h1" data-reveal>{nb(esc(p["h1"]))}</h1>
        <p class="req-hero__lead u-body-4">{esc(p["lead"])}</p>
        <div class="req-hero__actions">
          <a class="btn btn--primary" data-roll href="book-a-call">Book a call
            {ARROW}</a>
          <a class="btn" data-roll href="accessible-components">See our accessible components</a>
        </div>
      </div>
    </header>

    <!-- In short ========================================================= -->
    <section class="a11y-short" aria-labelledby="short-title">
      <div class="container">
        <div class="a11y-short__box">
          <h2 class="a11y-short__title" id="short-title">In short</h2>
          <ul class="a11y-short__list" role="list">
{short}          </ul>
        </div>
      </div>
    </section>

    <!-- Common problems ================================================== -->
    <section class="a11y-sec" aria-labelledby="gaps-title">
      <div class="container">
        <div class="section-head">
          <div class="section-head__text">
            <span class="badge badge--tint">What goes&nbsp;wrong</span>
            <h2 class="section-head__title u-h2" id="gaps-title" data-reveal>Where {esc(name)} sites usually&nbsp;fail.</h2>
            <p class="section-head__lead u-body-4">{esc(p["gaps_lead"])}</p>
          </div>
        </div>
        <ul class="a11y-cards" role="list">
{gaps}        </ul>
      </div>
    </section>

    <!-- Platform vs us =================================================== -->
    <section class="a11y-sec a11y-sec--white" aria-labelledby="how-title">
      <div class="container">
        <div class="section-head">
          <div class="section-head__text">
            <span class="badge badge--tint">How we build&nbsp;it</span>
            <h2 class="section-head__title u-h2" id="how-title" data-reveal>What {esc(name)} gives you, and what we&nbsp;add.</h2>
            <p class="section-head__lead u-body-4">{esc(name)} has useful accessibility features. They only help when they’re used on every page, and the rest has to be built and&nbsp;tested.</p>
          </div>
        </div>
        <div class="a11y-checks pa-split">
          <div class="a11y-checks__group"><h3 class="a11y-checks__title">What {esc(name)} gives&nbsp;you</h3><ul class="a11y-checks__list" role="list">{gives}</ul></div>
          <div class="a11y-checks__group pa-split__ours"><h3 class="a11y-checks__title">What we add on every&nbsp;site</h3><ul class="a11y-checks__list" role="list">{adds}</ul></div>
        </div>
      </div>
    </section>

{CHECKS.replace('class="a11y-sec a11y-sec--white"', 'class="a11y-sec"', 1)}{PROOF}    <!-- How we work ====================================================== -->
''' + cut('    <section class="req-steps svc-steps"', '    <!-- Who') + f'''    <!-- Other platforms ================================================= -->
    <section class="a11y-why u-grid-bg" aria-labelledby="why-title">
      <div class="container a11y-why__inner">
        <div>
          <span class="badge badge--lime">Not on {esc(name)}?</span>
          <h2 class="a11y-why__title u-h2" id="why-title" data-reveal>The same standard on every&nbsp;platform.</h2>
        </div>
        <div class="a11y-why__text">
          <p>We build to WCAG 2.2 AA whatever the platform. See accessible websites in {more}, or read how we approach <a href="accessible-websites">accessible websites</a> in general.</p>
          <p>Starting from a design? See how we handle <a href="{rel_href}">{esc(rel_label)}</a>.</p>
        </div>
      </div>
    </section>

    <!-- FAQ ============================================================== -->
    <section class="home-faq" id="faq" aria-labelledby="faq-title">
      <div class="home-faq__inner container">
        <div class="home-faq__intro">
          <span class="badge badge--tint">FAQ</span>
          <h2 class="home-faq__title u-h2" id="faq-title" data-reveal>{esc(name)} accessibility&nbsp;questions.</h2>
          <p class="home-faq__lead u-body-4">Not sure where your {esc(name)} site stands? Book a call and we’ll take a&nbsp;look.</p>
          <a class="btn btn--primary" data-roll href="book-a-call">Book a call
            {ARROW}</a>
        </div>
        <div class="home-faq__list">
{faqs}        </div>
      </div>
    </section>

'''
    note = '<!-- Made by tools/build-platform-a11y.py. Edit the copy there and run it again. -->\n  '
    open(p['file'], 'w', encoding='utf-8').write(top + note + main + BOTTOM)
    print(p['file'] + (' (draft: noindex)' if DRAFT else ''))


for p in PAGES:
    build(p)
