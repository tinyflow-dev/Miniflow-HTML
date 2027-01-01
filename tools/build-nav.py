#!/usr/bin/env python3
"""Rebuild the Services and Resources dropdowns in the navbar of every page.

The menus are defined once below (SERVICES, RESOURCES). Each page has four
copies: a visual centre copy for the mouse (aria-hidden, tabindex -1) and the
real copy on the right for keyboard and screen readers. This script rewrites
all four, adds the pixel icons the menus use (one hidden SVG sprite per page)
and links css/nav-mega.css. It's safe to run again after changing the menus.

It also updates the escaped copy of the navbar inside the preview on
accessible-components.html. Run tools/build-components.py afterwards so the
Components page picks up the new navbar.

    python3 tools/build-nav.py
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# (href without prefix, icon, title, subtext)
SERVICES = {
    'groups': [
        ('Design', [
            ('web-design', 'pen', 'Web design', 'Websites designed to convert'),
            ('brand-design', 'palette', 'Brand design', 'Logos, colours and type'),
            ('design-systems', 'layers', 'Design systems', 'Components your team reuses'),
        ]),
        ('Build', [
            ('figma-to-webflow', 'code', 'Figma to Webflow', 'Sites your team can edit visually'),
            ('figma-to-astro', 'bolt', 'Figma to Astro', 'Light, fast sites you own'),
            ('figma-to-nextjs', 'grid', 'Figma to Next.js', 'Sites with logins or live data'),
        ]),
        ('Add', [
            ('sanity-cms', 'doc', 'Sanity CMS', 'Easy editing for custom sites'),
            ('strapi-cms', 'db', 'Strapi CMS', 'Open-source CMS you host'),
            ('integrations', 'plug', 'Integrations', 'Analytics, CRM, email and more'),
        ]),
        ('Improve', [
            ('conversion-focused-websites', 'funnel', 'Conversion-focused websites', 'Turn visitors into leads'),
            ('accessible-websites', 'access', 'Accessible websites', 'Built to WCAG 2.2 AA'),
            ('website-speed-optimization', 'gauge', 'Speed optimization', 'Fast pages on any phone'),
            ('seo-optimization', 'search', 'SEO optimization', 'Found by Google and AI search'),
        ]),
    ],
    'foot': None,
}
RESOURCES = {
    'groups': [
        ('Guides', [
            ('webflow-launch-checklist', 'shield', 'Webflow launch checklist', '83 checks before you go live'),
            ('project-checklist', 'tree', 'Project requirements', 'What we need before we start'),
            ('figma-design-requirements', 'img', 'Figma design requirements', 'Prepare your file for the build'),
            ('wordpress-to-webflow-migration', 'redirect', 'WordPress to Webflow migration', 'How we move your site, step by step'),
        ]),
        ('Insights', [
            ('blog', 'share', 'Blog', 'Articles for marketing teams'),
            ('saas-page-types', 'pages', 'SaaS page types', 'Every page, with real examples'),
            ('saas-glossary', 'book', 'SaaS glossary', 'Business terms in plain English'),
            ('resources', 'link', 'All resources', 'Every guide, checklist and article'),
        ]),
    ],
    # full-width row under the two columns, with counts from that page
    'foot': ('accessible-components', 'person', 'Accessible components', 'Keyboard and screen reader patterns'),
}

# Pixel icons: 7 x 7 dots of 2px on a 3px grid, as in the mega menu demo
ICONS = {
    'code':     ['.......', '..#.#..', '.#...#.', '#..+..#', '.#...#.', '..#.#..', '.......'],
    'bolt':     ['....##.', '...##..', '..##...', '.######', '...##..', '..##...', '.##....'],
    'grid':     ['###.###', '###.###', '###.###', '.......', '###.+++', '###.+++', '###.+++'],
    'doc':      ['####...', '#...#..', '#.###+.', '#....#.', '#.###.#', '#.....#', '#######'],
    'plug':     ['.#...#.', '.#...#.', '#######', '#######', '.#####.', '...#...', '...#...'],
    'target':   ['..###..', '.#...#.', '#..#..#', '#.###.#', '#..#..#', '.#...#.', '..###..'],
    'shield':   ['#######', '#.....#', '#..#..#', '#.###.#', '#..#..#', '.#...#.', '..###..'],
    'tree':     ['..###..', '..###..', '...#...', '.#####.', '.#...#.', '###.###', '###.###'],
    'img':      ['#######', '#.....#', '#.#...#', '#....+#', '#..+###', '#.#####', '#######'],
    'share':    ['.....##', '.....##', '...++..', '##+....', '##+....', '...++..', '.....##'],
    'person':   ['...#...', '...#...', '#######', '...#...', '...#...', '..#.#..', '.#...#.'],
    'link':     ['####...', '#..#...', '#.####.', '####..#', '...####', '...#..#', '...####'],
    'play':     ['#......', '###....', '#####..', '#######', '#####..', '###....', '#......'],
    'bars':     ['.......', '......#', '....#.#', '....#.#', '..#.#.#', '+.#.#.#', '+.#.#.#'],
    'pages':    ['..+++++', '..+...+', '#####.+', '#...#.+', '#...#++', '#...#..', '#####..'],
    'redirect': ['....#..', '....##.', '#######', '#...##.', '#...#..', '#......', '#......'],
    'funnel':   ['#######', '.#####.', '..###..', '..###..', '...#...', '...#...', '...+...'],
    'access':   ['...#...', '.......', '#######', '...#...', '..+#+..', '..#.#..', '.#...#.'],
    'gauge':    ['..###..', '.#...#.', '#....+#', '#...#.#', '#..#..#', '#.....#', '.......'],
    'search':   ['.###...', '#...#..', '#...#..', '#...#..', '.###...', '....#..', '.....##'],
    'pen':      ['...#...', '..#.#..', '.#...#.', '.#.+.#.', '.#...#.', '..#.#..', '..###..'],
    'palette':  ['..###..', '.#...#.', '#.+.+.#', '#.....#', '#.+..#.', '.#..#..', '..##...'],
    'layers':   ['..###..', '.......', '.#####.', '.......', '#######', '.......', '+++++++'],
    'db':       ['.#####.', '#.....#', '.#####.', '#.....#', '.#####.', '#.....#', '.#####.'],
    'book':     ['###.###', '#..#..#', '#+.#.+#', '#..#..#', '#+.#.+#', '#..#..#', '###.###'],
}


def symbol(name):
    rects = []
    for y, row in enumerate(ICONS[name]):
        for x, ch in enumerate(row):
            if ch in '#+':
                fade = ' opacity=".4"' if ch == '+' else ''
                rects.append(f'<rect x="{x * 3}" y="{y * 3}" width="2" height="2"{fade}/>')
    return f'<symbol id="nm-{name}" viewBox="0 0 20 20">{"".join(rects)}</symbol>'


def icon_svg(name):
    """The icon drawn inline (not <use>), so CSS can animate each dot."""
    inner = symbol(name).split('>', 1)[1].rsplit('</symbol>', 1)[0]
    return f'<svg viewBox="0 0 20 20">{inner}</svg>'


SPRITE = ('<svg class="u-sr-sprite nav__sprite" width="0" height="0" aria-hidden="true" focusable="false">'
          + ''.join(symbol(n) for n in ICONS) + '</svg>')


def link(prefix, item, copy, cls='nav__menu-link'):
    href, icon, title, text = item
    if href is None:  # coming soon: plain text, not a link, so it can't be clicked or tabbed to
        return (f'<span class="{cls} nav__menu-link--soon"><span class="nav__menu-icon" aria-hidden="true">'
                f'{icon_svg(icon)}</span>'
                f'<span class="nav__menu-title">{title} <span class="nav__menu-soon">Coming soon</span></span>'
                f'<span class="nav__menu-text">{text}</span></span>')
    if href.startswith('#'):
        href = (prefix or './') + href
    else:
        href = prefix + href
    tab = ' tabindex="-1"' if copy else ''
    # data-roll: the title rolls letter by letter on hover, like the buttons (js/roll.js)
    return (f'<a class="{cls}" href="{href}"{tab} data-roll><span class="nav__menu-icon" aria-hidden="true">'
            f'{icon_svg(icon)}</span>'
            f'<span class="nav__menu-title" data-roll-label>{title}</span><span class="nav__menu-text">{text}</span></a>')


def component_counts():
    """How many components accessible-components.html lists as on the site and in research."""
    page = (ROOT / 'accessible-components.html').read_text(encoding='utf-8')
    return (page.count('<span class="badge badge--tint">On the site</span>'),
            page.count('<span class="badge badge--lime">In research</span>'))


def stats():
    live, research = component_counts()
    return ('<span class="nav__menu-stats">'
            f'<span><b>{live + research}</b> components</span>'
            f'<span><b>{live}</b> on the site</span>'
            f'<span><b>{research}</b> in research</span></span>')


def deco():
    """Pixel skyline for the empty corner under Build / Add (three-column Services menu).
    Bars of 4px dots on a 6px grid, rising from the bottom; the top dot of each bar is faded."""
    import math
    cols, rows, rects = 200, 8, []
    for x in range(cols):
        h = 1 + int((math.sin(x * 0.37) * 0.5 + 0.5) * 3 + (math.sin(x * 1.7 + 1) * 0.5 + 0.5) * 2.5 + (x % 7 == 3) * 2)
        h = max(1, min(rows, h - (x % 11 == 5) * 3))
        for k in range(h):
            y = rows - 1 - k
            op = ' opacity=".35"' if k == h - 1 else ''
            rects.append(f'<rect x="{x * 6}" y="{y * 6}" width="4" height="4"{op}/>')
    return ('<div class="nav__menu-deco" aria-hidden="true"><svg viewBox="0 0 1198 46" preserveAspectRatio="xMinYMax slice" focusable="false">'
            + ''.join(rects) + '</svg></div>')


def menu(spec, menu_id, prefix, copy, indent):
    pad = ' ' * indent
    rows = []
    for name, items in spec['groups']:
        lis = ''.join(f'<li>{link(prefix, it, copy)}</li>' for it in items)
        if copy:  # the centre copy is hidden from screen readers: no ids to repeat
            rows.append(f'{pad}    <div class="nav__menu-group"><p class="nav__menu-label">{name}</p><ul role="list">{lis}</ul></div>')
        else:
            gid = f'{menu_id}-{name.lower()}'
            rows.append(f'{pad}    <div class="nav__menu-group"><p class="nav__menu-label" id="{gid}">{name}</p><ul role="list" aria-labelledby="{gid}">{lis}</ul></div>')
    if spec['foot']:
        foot = link(prefix, spec['foot'], copy, 'nav__menu-link nav__menu-link--plain nav__menu-link--wide')
        foot = foot[:-len('</a>')] + stats() + '</a>'
        rows.append(f'{pad}    <div class="nav__menu-foot">{foot}</div>')
    n = len(spec['groups'])
    wide = ' nav__menu--wide' if spec is RESOURCES else {3: ' nav__menu--three', 4: ' nav__menu--four'}.get(n, '')
    if n in (3, 4):
        rows.append(f'{pad}    {deco()}')
    idattr = '' if copy else f' id="{menu_id}"'
    return (f'<div class="nav__menu nav__menu--mega{wide}"{idattr}>\n{pad}  <div class="nav__menu-panel">\n'
            + '\n'.join(rows) + f'\n{pad}  </div>\n{pad}</div>')


# "Services" and "Resources" are each a link to their own page, with an arrow
# button beside it that opens the menu (hover opens it too). js/nav-menu.js
# adds the arrow keys.
def trigger_re(name, slug):
    return re.compile(
        rf'<button class="nav__link nav__trigger" type="button" data-roll( tabindex="-1"| aria-expanded="false" aria-controls="{slug}-menu")>'
        rf'<span data-roll-label>{name}</span><span class="nav__chevron" aria-hidden="true">(<svg.*?</svg>)</span></button>'
        rf'|<a class="nav__link nav__trigger-link" data-roll href="[^"]*{slug}"( tabindex="-1")?>{name}</a>'
        r'(?:<span class="nav__menu-btn" aria-hidden="true">|<button class="nav__menu-btn"[^>]*>)(<svg.*?</svg>)(?:</span>|</button>)', re.S)


TRIGGERS = [('Services', 'services', trigger_re('Services', 'services')),
            ('Resources', 'resources', trigger_re('Resources', 'resources'))]


def link_triggers(head):
    prefix = re.search(r'class="nav__menu-link" href="((?:\.\./)*)', head).group(1)
    for name, slug, rx in TRIGGERS:
        def repl(m, name=name, slug=slug):
            copy = 'tabindex="-1"' in (m.group(1) or '') or bool(m.group(3))
            svg = m.group(2) or m.group(4)
            if copy:
                return (f'<a class="nav__link nav__trigger-link" data-roll href="{prefix}{slug}" tabindex="-1">{name}</a>'
                        f'<span class="nav__menu-btn" aria-hidden="true">{svg}</span>')
            return (f'<a class="nav__link nav__trigger-link" data-roll href="{prefix}{slug}">{name}</a>'
                    f'<button class="nav__menu-btn" type="button" aria-expanded="false" aria-controls="{slug}-menu" aria-label="Show {slug} menu">{svg}</button>')
        head, n = rx.subn(repl, head)
        # some drafts (home-new) have no Resources dropdown
        assert n == 2 or (n == 0 and name == 'Resources'), f'expected 2 {name} triggers, found {n}'
    return head


MENU_RE = re.compile(r'<div class="nav__menu[ "][^>]*>.*?</div>(?=\s*</li>)', re.S)


def rebuild_header(head):
    def repl(m):
        block = m.group(0)
        is_res = 'launch-checklist' in block
        copy = 'tabindex="-1"' in block
        prefix = re.search(r'href="((?:\.\./)*)', block).group(1)
        mid = re.search(r'id="((?:services|resources)-menu)"', block)
        mid = mid.group(1) if mid else ('resources-menu' if is_res else 'services-menu')
        indent = len(head[:m.start()].rsplit('\n', 1)[-1])
        return menu(RESOURCES if is_res else SERVICES, mid, prefix, copy, indent)
    head, n = MENU_RE.subn(repl, head)
    assert n == 4, f'expected 4 menus, found {n}'
    head = link_triggers(head)
    head = re.sub(r'\s*<svg class="u-sr-sprite nav__sprite".*?</svg>', '', head, flags=re.S)
    return head


def rebuild(doc):
    out, pos = [], 0
    for m in re.finditer(r'<header class="nav">.*?</header>', doc, re.S):
        out += [doc[pos:m.start()], rebuild_header(m.group(0))]
        pos = m.end()
    if not out:
        return doc
    doc = ''.join(out) + doc[pos:]
    if 'css/nav-mega.css' not in doc:
        doc, n = re.subn(r'(<link rel="stylesheet" href="((?:\.\./)*)css/home(?:-update)?\.css[^"]*">)',
                         lambda m: m.group(1) + f'\n  <link rel="stylesheet" href="{m.group(2)}css/nav-mega.css">', doc, count=1)
        assert n == 1, 'no home stylesheet to add css/nav-mega.css after'
    return doc


def main():
    changed = []
    for path in sorted(ROOT.rglob('*.html')):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(('archive/', 'tools/')) or rel == 'components.html':
            continue  # archive is frozen; components.html comes from build-components.py
        src = path.read_text(encoding='utf-8')
        doc = src
        if '<header class="nav">' in doc and 'class="nav__menu' in doc:
            doc = rebuild(doc)
        # escaped navbar copies inside preview iframes (data-doc="...")
        def esc(m):
            inner = html.unescape(m.group(1))
            if '<header class="nav">' not in inner or 'class="nav__menu' not in inner:
                return m.group(0)
            return 'data-doc="' + html.escape(rebuild(inner), quote=True) + '"'
        doc = re.sub(r'data-doc="([^"]*)"', esc, doc)
        if doc != src:
            path.write_text(doc, encoding='utf-8')
            changed.append(rel)
    print(f'navbar updated on {len(changed)} pages')
    for rel in changed:
        print('  ' + rel)


if __name__ == '__main__':
    main()
