#!/usr/bin/env python3
"""Builds saas-glossary.html: SaaS business terms in plain English, grouped,
with a formula and an example where one helps.

Run from the project folder after changing a term below:
    python3 tools/build-saas-glossary.py

The page frame (head, navbar, footer) is copied from saas-page-types.html, and
it uses that page's styles and search script. Each term gets its own link:
saas-glossary#mrr, saas-glossary#churn-rate and so on.

The page is a draft for now: noindex, and not in the menu or sitemap.xml.
To publish it, set DRAFT = False, run this again, and add it to the Resources
menu (tools/build-nav.py), tools/build-sitemap.py and sitemap.xml.
"""
import html, json, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

DRAFT = True
OUT = 'saas-glossary.html'
URL = 'https://miniflow.agency/saas-glossary'
TITLE = 'SaaS glossary: business terms explained | Miniflow'
DESC = ('SaaS business terms in plain English, from MRR, churn and CAC to PLG and usage-based '
        'pricing, with formulas and worked examples.')

# (id, title, lead, [(term, also called, meaning, formula, example)])
GROUPS = [
    ('revenue', 'Revenue', 'How a subscription business counts the money coming in.', [
        ('MRR', 'Monthly recurring revenue',
         'The predictable revenue you earn from subscriptions each month. One-off fees, such as setup or services, are left out.',
         'Sum of every paying customer’s monthly subscription fee',
         '200 customers paying $50 a month is $10,000 MRR. An annual plan of $1,200 counts as $100 MRR.'),
        ('ARR', 'Annual recurring revenue',
         'Recurring revenue over a year. Used most by companies that sell annual contracts.',
         'MRR × 12', '$10,000 MRR is $120,000 ARR.'),
        ('Net new MRR', '',
         'How much MRR grew or shrank in a month, once new sales, upgrades, downgrades and cancellations are all counted.',
         'New MRR + expansion MRR − contraction MRR − churned MRR',
         '$4,000 new + $1,000 expansion − $500 contraction − $1,500 churned = $3,000 net new MRR.'),
        ('Expansion revenue', 'Expansion MRR',
         'Extra revenue from existing customers, through upgrades, more seats, add-ons or more usage.', '', ''),
        ('Contraction revenue', 'Contraction MRR',
         'Revenue lost when existing customers downgrade or remove seats, but don’t cancel.', '', ''),
        ('ARPU', 'Average revenue per user · ARPA, average revenue per account',
         'What an average customer pays each month. B2B companies usually count per account, since one account has many users.',
         'MRR ÷ number of paying customers', '$10,000 MRR from 200 customers is an ARPU of $50.'),
        ('ACV', 'Annual contract value',
         'The average yearly value of a customer contract, without one-off fees. Common in sales-led B2B SaaS.',
         'Total contract value ÷ years in the contract', 'A three-year deal worth $36,000 has an ACV of $12,000.'),
        ('TCV', 'Total contract value',
         'The full value of a contract over its whole term, including one-off fees.', '', ''),
        ('Run rate', 'Revenue run rate',
         'Current revenue turned into a yearly figure, as if this month repeated for 12 months. Quick, but it ignores churn and seasons.',
         'This month’s revenue × 12', ''),
        ('Bookings', '',
         'The value of contracts customers signed in a period, whether or not they’ve been billed or paid yet.', '', ''),
        ('Billings', '',
         'What you invoiced in a period. An annual plan billed upfront is one large billing, but it becomes revenue month by month.', '', ''),
        ('Deferred revenue', 'Unearned revenue',
         'Money customers paid upfront for service you haven’t delivered yet. It turns into revenue as each month of the plan passes.',
         '', 'A customer pays $1,200 in January for a year. In January you earn $100; the other $1,100 is deferred revenue.'),
        ('Gross margin', '',
         'The share of revenue left after the direct cost of running the service: hosting, support and third-party tools. SaaS gross margins are often 70 to 85%.',
         '(Revenue − cost of revenue) ÷ revenue', ''),
    ]),
    ('retention', 'Churn and retention', 'How many customers, and how much revenue, you keep over time.', [
        ('Churn rate', 'Customer churn · logo churn',
         'The share of customers who cancel in a period.',
         'Customers lost in the period ÷ customers at the start',
         'You start the month with 500 customers and 10 cancel: 2% monthly churn.'),
        ('Revenue churn', 'MRR churn · gross revenue churn',
         'The share of MRR lost to cancellations and downgrades. It can differ a lot from customer churn when big and small customers leave at different rates.',
         '(Churned MRR + contraction MRR) ÷ MRR at the start', ''),
        ('Net revenue retention', 'NRR · net dollar retention (NDR)',
         'How much revenue a group of existing customers brings in a year later, counting upgrades, downgrades and cancellations. Over 100% means you grow even without new customers.',
         '(Starting MRR + expansion − contraction − churn) ÷ starting MRR',
         'Customers paying $100,000 a year ago now pay $110,000: NRR is 110%.'),
        ('Gross revenue retention', 'GRR',
         'Like NRR, but without expansion, so it shows only what you keep. It can’t go above 100%.',
         '(Starting MRR − contraction − churn) ÷ starting MRR', ''),
        ('Retention rate', 'Customer retention rate',
         'The share of customers still with you at the end of a period. The opposite of churn rate.',
         '1 − churn rate', ''),
        ('Cohort', 'Cohort analysis',
         'A group of customers who started in the same period, such as everyone who signed up in March. Following cohorts shows whether retention is getting better.', '', ''),
        ('Involuntary churn', 'Passive churn',
         'Customers lost because a payment failed, not because they chose to leave. Card reminders and retries win many of them back.', '', ''),
        ('Logo retention', '',
         'Retention counted in customers (logos) rather than revenue.', '', ''),
        ('Stickiness', 'DAU/MAU',
         'How often people come back to the product. Daily active users divided by monthly active users.',
         'Daily active users ÷ monthly active users',
         '2,000 daily users out of 10,000 monthly users is 20% stickiness: the average user comes back about 6 days a month.'),
    ]),
    ('growth', 'Growth and unit economics', 'What it costs to win a customer, and whether that pays off.', [
        ('CAC', 'Customer acquisition cost',
         'What you spend on sales and marketing to win one new customer.',
         'Sales and marketing spend in a period ÷ new customers in that period',
         '$50,000 spent on sales and marketing for 100 new customers is a CAC of $500.'),
        ('LTV', 'Lifetime value · CLV, customer lifetime value',
         'How much gross profit a customer brings in over the whole time they stay.',
         'ARPU × gross margin ÷ monthly churn rate',
         '$100 a month, 80% gross margin and 2% monthly churn: $100 × 0.8 ÷ 0.02 = $4,000.'),
        ('LTV:CAC ratio', '',
         'Lifetime value compared with acquisition cost. Around 3:1 is often called healthy; much lower means customers cost too much to win.',
         'LTV ÷ CAC', 'An LTV of $4,000 and a CAC of $1,000 gives 4:1.'),
        ('CAC payback period', 'Payback period',
         'How many months a new customer takes to pay back what it cost to win them.',
         'CAC ÷ (ARPU × gross margin)',
         'A CAC of $800 and $100 a month at 80% margin pays back in 10 months.'),
        ('Burn rate', 'Net burn',
         'How much cash the company spends each month beyond what comes in.', '', ''),
        ('Runway', '',
         'How many months the company can keep going at its current burn before cash runs out.',
         'Cash in the bank ÷ monthly net burn', '$1.2m in the bank and $100,000 net burn is 12 months of runway.'),
        ('Burn multiple', '',
         'How much cash you burn for each dollar of new ARR. Lower is better: under 1 is very efficient.',
         'Net burn ÷ net new ARR', ''),
        ('Rule of 40', '',
         'A quick health check: revenue growth rate plus profit margin should add up to 40% or more.',
         'Growth rate % + profit margin %',
         'Growing 30% a year with a 10% profit margin meets the rule: 30 + 10 = 40.'),
        ('Magic number', 'Sales efficiency',
         'How much new recurring revenue each dollar of sales and marketing brings in. Above 0.75 is often seen as a sign to spend more.',
         'Net new ARR in a quarter ÷ sales and marketing spend in the quarter before', ''),
        ('SaaS quick ratio', 'Quick ratio',
         'How fast revenue grows compared with how fast it leaks away. Above 4 is strong.',
         '(New MRR + expansion MRR) ÷ (churned MRR + contraction MRR)', ''),
        ('Conversion rate', '',
         'The share of people who take the next step: visitors who sign up, trials that become paying customers, and so on.',
         'People who converted ÷ people who could have', '1,000 trials and 150 paying customers is a 15% trial conversion rate.'),
    ]),
    ('go-to-market', 'Go-to-market', 'How a SaaS company finds, wins and grows its customers.', [
        ('Go-to-market', 'GTM · GTM strategy',
         'The plan for bringing a product to customers: who you sell to, how they find you, how they buy and who helps them.', '', ''),
        ('PLG', 'Product-led growth',
         'Growth driven by the product itself. People sign up, get value and upgrade on their own, often before talking to sales.', '', ''),
        ('Sales-led growth', 'SLG',
         'Growth driven by a sales team: demos, calls and negotiated contracts. Usual for large, complex or expensive products.', '', ''),
        ('Self-serve', '',
         'Customers can sign up, pay and upgrade without talking to anyone.', '', ''),
        ('Land and expand', '',
         'Start with a small deal in one team, then grow the account into more teams, seats or products over time.', '', ''),
        ('ICP', 'Ideal customer profile',
         'The kind of company that gets the most value from your product and is most worth selling to: its size, industry, tools and needs.', '', ''),
        ('Buyer persona', 'Persona',
         'A profile of a person involved in buying, such as the head of marketing who signs off or the designer who uses the product daily.', '', ''),
        ('MQL', 'Marketing qualified lead',
         'A lead that marketing thinks is worth passing to sales, based on fit and actions such as downloading a guide.', '', ''),
        ('SQL', 'Sales qualified lead',
         'A lead that sales has checked and accepted as a real potential customer.', '', ''),
        ('PQL', 'Product qualified lead',
         'A free or trial user whose use of the product shows they’re ready to buy, such as inviting teammates or hitting a plan limit.', '', ''),
        ('Pipeline', 'Sales pipeline',
         'All the open deals in progress and the stage each one has reached.', '', ''),
        ('ABM', 'Account-based marketing',
         'Marketing aimed at a chosen list of target companies, with messages made for each one, rather than at a broad audience.', '', ''),
        ('Inbound and outbound', '',
         'Inbound: customers find you, through search, content or referrals. Outbound: you reach out to them first, by email, calls or ads.', '', ''),
        ('Sales cycle', '',
         'How long it takes from first contact to a signed deal. Self-serve plans take minutes; enterprise deals can take months.', '', ''),
    ]),
    ('pricing', 'Pricing and packaging', 'How SaaS products charge, and how plans are put together.', [
        ('Freemium', '',
         'A free plan with no time limit, with paid plans for more features, usage or seats.', '', ''),
        ('Free trial', '',
         'Full or near-full access for a limited time, usually 7, 14 or 30 days, before paying.', '', ''),
        ('Reverse trial', '',
         'New users get the paid features free for a while, then drop to the free plan unless they upgrade.', '', ''),
        ('Seat-based pricing', 'Per-user pricing',
         'You pay for each person who uses the product.', '', '10 seats at $12 a seat is $120 a month.'),
        ('Usage-based pricing', 'Pay as you go · consumption pricing',
         'You pay for what you use: API calls, messages sent, storage or minutes.', '', ''),
        ('Tiered pricing', 'Good, better, best',
         'A few plans at rising prices, each with more features or limits.', '', ''),
        ('Flat-rate pricing', '',
         'One price for one plan, whatever the team size or usage.', '', ''),
        ('Hybrid pricing', '',
         'A mix of models, such as a base subscription plus usage on top.', '', ''),
        ('Packaging', '',
         'Which features and limits go into which plan. Often changes more revenue than the price itself.', '', ''),
        ('Add-on', '',
         'An extra paid feature or bundle on top of a plan, such as more storage or a premium integration.', '', ''),
        ('Annual discount', '',
         'A lower price for paying a year upfront, often around two months free.', '', ''),
        ('Enterprise plan', '',
         'The top plan for large companies, with security, admin and support features, and a price agreed with sales.', '', ''),
        ('Overage', '',
         'Charges for going over a plan’s limit, such as extra API calls or seats.', '', ''),
    ]),
    ('product', 'Product and adoption', 'How new users get value, and keep coming back.', [
        ('Onboarding', '',
         'The first steps a new user takes, from signing up to getting set up and seeing value.', '', ''),
        ('Activation', 'Activation rate',
         'The point where a new user does the key action that shows they get the product, such as sending a first invoice. Activation rate is the share who reach it.', '', ''),
        ('Aha moment', '',
         'The moment a new user first feels the value of the product.', '', ''),
        ('Time to value', 'TTV',
         'How long a new customer takes to get real value. The shorter, the better retention tends to be.', '', ''),
        ('Feature adoption', '',
         'The share of users who use a given feature.', '', ''),
        ('Product-market fit', 'PMF',
         'When a product meets a real need well enough that customers stay, pay and recommend it without much pushing.', '', ''),
        ('North star metric', '',
         'The one measure a company uses to track the value customers get, such as nights booked or messages sent.', '', ''),
        ('NPS', 'Net promoter score',
         'Asks how likely customers are to recommend you, from 0 to 10. Scores run from −100 to 100.',
         '% of promoters (9 to 10) − % of detractors (0 to 6)',
         '50% promoters and 10% detractors is an NPS of 40.'),
        ('CSAT', 'Customer satisfaction score',
         'How satisfied customers are with something specific, such as a support chat, usually on a 1 to 5 scale.', '', ''),
        ('Changelog', 'Release notes',
         'A public list of what changed in the product and when.', '', ''),
    ]),
    ('success', 'Customers and contracts', 'Keeping customers happy, and the terms you agree with them.', [
        ('Customer success', 'CS',
         'The team that helps customers get value after they buy, so they renew and grow.', '', ''),
        ('Health score', 'Customer health score',
         'A score that flags accounts at risk, built from signals such as usage, support tickets and NPS.', '', ''),
        ('QBR', 'Quarterly business review',
         'A meeting every quarter with a key customer to review results and plan what comes next.', '', ''),
        ('Renewal', '',
         'When a customer’s contract ends and they sign up for another term.', '', ''),
        ('Upsell', '',
         'Selling an existing customer a higher plan or more seats.', '', ''),
        ('Cross-sell', '',
         'Selling an existing customer a different product.', '', ''),
        ('SLA', 'Service level agreement',
         'What you promise about the service, such as 99.9% uptime or replying within an hour, and what happens if you miss it.', '', ''),
        ('MSA', 'Master services agreement',
         'The main contract with a customer, setting terms that later orders and renewals follow.', '', ''),
        ('DPA', 'Data processing agreement',
         'A contract on how you handle a customer’s personal data. Needed under GDPR.', '', ''),
        ('Uptime', '',
         'The share of time the service is up and working. 99.9% uptime still allows about 43 minutes of downtime a month.', '', ''),
    ]),
    ('models', 'Business and product types', 'The kinds of SaaS companies, and terms you’ll see on their websites.', [
        ('SaaS', 'Software as a service',
         'Software you use online and pay for by subscription, instead of buying and installing it once.', '', ''),
        ('B2B SaaS', '',
         'SaaS sold to businesses, such as project, accounting or design tools.', '', ''),
        ('B2C SaaS', '',
         'SaaS sold to individual people, such as music, fitness or photo apps.', '', ''),
        ('Horizontal SaaS', '',
         'Software for many industries that solves one job, such as email, payroll or video calls.', '', ''),
        ('Vertical SaaS', '',
         'Software built for one industry, such as clinics, restaurants or law firms.', '', ''),
        ('Multi-tenant', '',
         'One copy of the software serves every customer, with each customer’s data kept apart. Most SaaS works this way.', '', ''),
        ('Single-tenant', '',
         'Each customer gets their own copy of the software and database. Usual for strict security needs.', '', ''),
        ('API', 'Application programming interface',
         'A way for other software to connect to your product and use its data or features.', '', ''),
        ('Integration', '',
         'A ready-made connection between your product and another tool, such as Slack or Salesforce.', '', ''),
        ('SSO', 'Single sign-on',
         'Logging in with a company account, such as Google or Okta, instead of a separate password. Often an enterprise feature.', '', ''),
        ('SOC 2', '',
         'An independent audit that checks how a company keeps customer data secure. Larger customers often ask for it.', '', ''),
        ('GDPR', 'General Data Protection Regulation',
         'The EU and UK law on how companies collect and use personal data.', '', ''),
        ('White-label', '',
         'A product another company can sell under its own brand.', '', ''),
    ]),
]


def esc(s):
    return html.escape(s, quote=False)


def json_str(s):
    return json.dumps(s, ensure_ascii=False)


def slug(s):
    s = s.lower().replace(':', '-to-').replace('&', 'and')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def card(t):
    name, also, text, formula, example = t
    out = f'''          <li class="spt-card sgl-card" id="{slug(name)}">
            <h3 class="spt-card__title"><a class="sgl-anchor" href="#{slug(name)}">{esc(name)}</a></h3>
'''
    if also:
        out += f'            <p class="spt-card__also"><span>Also called</span> {esc(also)}</p>\n'
    out += f'            <p class="spt-card__text">{esc(text)}</p>\n'
    if formula:
        out += f'            <p class="spt-card__label">Formula</p>\n            <p class="sgl-formula">{esc(formula)}</p>\n'
    if example:
        out += f'            <p class="sgl-example"><span>Example</span> {esc(example)}</p>\n'
    return out + '          </li>\n'


def group(g):
    gid, title, lead, terms = g
    return f'''    <section class="blog-list blog-list--guides spt-group" id="{gid}" aria-labelledby="{gid}-title">
      <div class="container">
        <div class="spt-group__head">
          <h2 class="blog-list__title" id="{gid}-title">{esc(title)}</h2>
          <p class="spt-group__lead">{esc(lead)}</p>
        </div>
        <ul class="spt-cards" role="list">
{''.join(card(t) for t in terms)}        </ul>
      </div>
    </section>

'''


# Every term needs its own id
ids = [slug(t[0]) for g in GROUPS for t in g[3]]
dupes = {i for i in ids if ids.count(i) > 1}
assert not dupes, f'Two terms share an id: {dupes}'
total = len(ids)

frame = open('saas-page-types.html', encoding='utf-8').read()
top = frame[:frame.index('<main id="main"')]
bottom = frame[frame.index('</main>'):]

# Head: this page's title, description, address and structured data
top = re.sub(r'<title>.*?</title>', f'<title>{esc(TITLE)}</title>', top)
for prop in ('og:title', 'twitter:title'):
    top = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', rf'\g<1>{html.escape(TITLE)}', top)
for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    top = re.sub(rf'(<meta {prop} content=")[^"]*', rf'\g<1>{html.escape(DESC)}', top)
top = top.replace('https://miniflow.agency/saas-page-types', URL)
# social share image, made for this page
top = re.sub(r'https://miniflow\.agency/assets/og-saas-page-types\.jpg\?v=\d+', 'https://miniflow.agency/assets/og-saas-glossary.jpg?v=1', top)
top = re.sub(r'(<meta (?:property|name)="(?:og|twitter):image:alt" content=")[^"]*',
             r'\1Miniflow SaaS glossary: 93 SaaS business terms in plain English, such as MRR, churn rate, CAC, LTV, freemium and PLG', top)
top = re.sub(r'\s*<meta name="robots"[^>]*>', '', top)
if DRAFT:
    top = top.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n  <meta name="viewport"', 1)
top = top.replace('<link rel="stylesheet" href="css/saas-page-types.css">',
                  '<link rel="stylesheet" href="css/saas-page-types.css">\n  <link rel="stylesheet" href="css/saas-glossary.css">')
top = re.sub(r'(js/saas-page-types\.js)(\?v=\d+)?"', r'\1?v=2"', top)


terms_ld = ',\n'.join(
    f'    {{"@type": "DefinedTerm", "name": {json_str(t[0])}, "description": {json_str(t[2])}, "url": "{URL}#{slug(t[0])}"}}'
    for g in GROUPS for t in g[3])
ld = f'''<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "DefinedTermSet",
  "name": "SaaS glossary",
  "url": "{URL}",
  "description": {json_str(DESC)},
  "publisher": {{"@type": "Organization", "name": "Miniflow", "url": "https://miniflow.agency/"}},
  "hasDefinedTerm": [
{terms_ld}
  ]
}}
  </script>'''
top = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: ld, top, count=1, flags=re.S)

# Short names for the group links in the bar
SHORT = {'revenue': 'Revenue', 'retention': 'Retention', 'growth': 'Growth', 'go-to-market': 'Go-to-market',
         'pricing': 'Pricing', 'product': 'Product', 'success': 'Customers', 'models': 'SaaS types'}
jump = ''.join(f'          <li><a href="#{g[0]}">{SHORT[g[0]]} <span>{len(g[3])}</span></a></li>\n' for g in GROUPS)

main = f'''<main id="main" tabindex="-1">

    <!-- Header ============================================================ -->
    <header class="req-hero post-hero">
      <div class="container">
        <span class="badge badge--tint">Resources</span>
        <h1 class="req-hero__title u-h2" data-reveal>SaaS glossary</h1>
        <p class="req-hero__lead u-body-4">{total} SaaS business terms in plain English, from MRR and churn to product-led growth and usage-based pricing, with formulas and worked examples where they help.</p>
      </div>
    </header>

    <!-- Search and group links: stick under the navbar while scrolling -->
    <nav class="spt-jump" aria-label="Glossary groups" data-one="term" data-many="terms">
      <div class="container spt-jump__inner">
        <div class="spt-search">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          <label class="u-sr" for="spt-q">Find a term</label>
          <input class="spt-search__input" id="spt-q" type="search" placeholder="Find a term" autocomplete="off">
        </div>
        <ul role="list">
{jump}        </ul>
      </div>
      <p class="u-sr" id="spt-status" role="status" aria-live="polite"></p>
    </nav>

{''.join(group(g) for g in GROUPS)}    <p class="spt-empty container" id="spt-empty" hidden>No terms match that search.</p>

    <!-- CTA ============================================================ -->
    <section class="blog-list blog-list--guides">
      <div class="container">
        <div class="spt-cta u-grid-bg">
          <div>
            <h2 class="spt-cta__title">Planning a SaaS website?</h2>
            <p class="spt-cta__text">See <a href="saas-page-types">every page a SaaS website can have</a>, or talk to us about building yours in Webflow, Astro or Next.js.</p>
          </div>
          <a class="btn btn--secondary" data-roll href="book-a-call">Book a call
            <svg class="btn__icon" viewBox="0 0 13 13" aria-hidden="true"><path d="M1.5 1.2 12 6.5 1.5 11.8l2.6-5.3z" fill="currentColor"/></svg></a>
        </div>
      </div>
    </section>

  '''

page = top + '<!-- Made by tools/build-saas-glossary.py. Edit the terms there and run it again. -->\n  ' + main + bottom
open(OUT, 'w', encoding='utf-8').write(page)
print(f'{OUT}: {total} terms in {len(GROUPS)} groups' + (' (draft: noindex)' if DRAFT else ''))
