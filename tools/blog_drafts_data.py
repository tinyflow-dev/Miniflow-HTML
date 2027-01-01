# Draft blog posts, built into blog/<slug>.html by tools/build-blog-drafts.py.
# Every draft is noindex, nofollow and kept off the blog list and the sitemap
# until it is reviewed. To publish one, move it out of this file into a
# hand-finished post (or set 'publish': True once that option exists).
#
# Body blocks are HTML. Links inside a post are relative to blog/:
# another post is "slug", a site page is "../page".

POSTS = [

# 1 --------------------------------------------------------------------------
dict(
slug='white-label-webflow-development-for-agencies',
crumb='White-label Webflow development',
category='Agencies',
title='White-label Webflow development: how agencies ship more sites without hiring',
seo_title='White-label Webflow development for agencies | Miniflow',
desc='How white-label Webflow development works for design and marketing agencies: what a partner does, how handoff and NDAs work, pricing models and red flags.',
lead='What a white-label development partner does, how the work stays under your brand, and how to tell a good partner from a risky one.',
tldr=[
 ('You keep the client:', 'a white-label partner builds under your name, works to your process and never contacts your client unless you ask.'),
 ('It turns hiring into a variable cost:', 'you take on more projects without adding developers you have to keep busy between them.'),
 ('Quality depends on the handoff:', 'clear Figma files, a written scope and one point of contact matter more than the partner’s rate.'),
 ('Test before you commit:', 'start with one small page or landing page and judge speed, accuracy and communication.'),
],
intro=[
 'Most design and marketing agencies hit the same wall. Sales are good, design is strong, but development is the bottleneck. Hiring a full-time Webflow developer is slow and expensive, and the work arrives in waves.',
 'White-label development is how many agencies get past that wall. This guide explains how it works in practice, from NDAs to handoff, and what to check before you trust a partner with your client’s site.',
],
sections=[
 ('what', 'What it is', 'What white-label development actually means', [
  '<p>A white-label partner designs nothing and sells nothing to your client. They take your approved designs and build the site, and the finished work is delivered as yours. Your client sees your agency, your project manager and your invoices.</p>',
  '<p>In practice the partner usually works inside your Webflow workspace, uses your naming and handoff conventions, and joins your Slack or project tool under your agency’s name if you want them to.</p>',
 ]),
 ('when', 'When it makes sense', 'When it makes sense for an agency', [
  '<ul><li><strong>Uneven workload:</strong> three builds in one month and none the next.</li><li><strong>New platforms:</strong> a client wants Astro or Next.js and your team only knows Webflow.</li><li><strong>Specialist work:</strong> accessibility audits, CMS migrations or complex interactions.</li><li><strong>Margin pressure:</strong> your developers are fully booked on retainers and new builds keep slipping.</li></ul>',
  '<p>It makes less sense if development is the core of what you sell and you want that skill in-house long term.</p>',
 ]),
 ('process', 'How it works', 'How a white-label project runs', [
  '<ol><li><strong>NDA first.</strong> Sign it before you share client names, files or prices.</li><li><strong>Brief and scope.</strong> Share the Figma file, page list, CMS needs, integrations and deadline. You get a fixed quote back.</li><li><strong>Build.</strong> The partner builds in stages, usually starting with the style guide and global components.</li><li><strong>Review.</strong> You review on a staging link before the client sees anything.</li><li><strong>Handoff.</strong> The site is transferred to your or your client’s workspace, with notes on how to edit it.</li></ol>',
  '<p>Our <a href="../white-label-partner">white-label partner process</a> follows the same steps, and we work as part of your team, not a separate supplier.</p>',
 ]),
 ('pricing', 'Pricing models', 'Common pricing models', [
  '<p>Most partners price in one of three ways:</p><ul><li><strong>Fixed price per project:</strong> best when designs are final. You know your margin before you start.</li><li><strong>Per page or per template:</strong> simple to quote, but watch for CMS templates and interactions priced separately.</li><li><strong>Monthly retainer:</strong> a set number of hours or requests each month, which suits agencies with steady work.</li></ul>',
  '<p>Whatever the model, ask what counts as a revision, what happens when the design changes mid-build and who pays for Webflow plans.</p>',
 ]),
 ('quality', 'Checking quality', 'How to check a partner’s quality', [
  '<ul><li>Open a site they built and test it on your phone. Does it feel fast? Does it match the design?</li><li>Ask to see a project in the Webflow Designer. Are classes named clearly? Could your team edit it?</li><li>Run a free accessibility and speed check, such as Lighthouse, on a live site.</li><li>Ask how they handle feedback rounds and what their usual response time is.</li></ul>',
 ]),
 ('red-flags', 'Red flags', 'Red flags to watch for', [
  '<ul><li>No NDA, or reluctance to sign yours.</li><li>Quotes with no written scope.</li><li>They want to talk to your client directly without asking you.</li><li>Portfolio sites that are slow, break on mobile or are hard to edit.</li><li>No clear plan for handoff, training or fixes after launch.</li></ul>',
 ]),
],
faq=[
 ('Will my client know we used a partner?', 'Not unless you tell them. A white-label partner works under your agency’s name, signs an NDA and does not contact your client directly unless you ask them to.'),
 ('Who owns the website code?', 'You or your client do. The site is built in, or transferred to, a Webflow workspace you control, and the partner keeps no rights to the work.'),
 ('How fast can a white-label partner start?', 'Usually within a week once the designs and scope are ready. Small pages can start in a few days; full sites depend on the partner’s schedule and the size of the build.'),
],
side=('Need extra development hands?', 'We build Webflow, Astro and Next.js sites under your agency’s name, with an NDA from day one.', '../white-label-partner', 'How our white-label work runs'),
next=('Working with a development partner?', 'Start with a clear brief and design files that are ready to build.', [
 ('figma-to-webflow-handoff-checklist', 'Figma to Webflow: how to prepare your files for a smooth build'),
 ('../white-label-partner', 'Our white-label partner service'),
]),
),

# 2 --------------------------------------------------------------------------
dict(
slug='figma-to-webflow-handoff-checklist',
crumb='Figma to Webflow handoff',
category='Figma to Webflow',
title='Figma to Webflow: how to prepare your design files for a smooth build',
seo_title='Figma to Webflow handoff checklist | Miniflow',
desc='How to prepare Figma files for a Webflow build: styles, components, auto layout, responsive frames, CMS content, interactions and assets, with a checklist.',
lead='A designer’s checklist for Figma files that build quickly, look right on every screen and are easy for your team to edit later.',
tldr=[
 ('Styles before screens:', 'set colour, type and spacing styles in Figma so they become reusable classes and variables in Webflow.'),
 ('Show every screen size:', 'design at least desktop and mobile, and note what happens to layouts in between.'),
 ('Mark what is CMS content:', 'blog posts, case studies and team members should be designed as repeatable templates.'),
 ('Explain motion in words:', 'a short note or video for each interaction saves rounds of guessing.'),
],
intro=[
 'Most delays in a Figma to Webflow build don’t come from development. They come from questions: what happens to this layout on a tablet, is this text from the CMS, what does this button do on hover?',
 'This checklist covers what to sort out in Figma before handoff, so the developer can build straight through and your team gets a site that matches the design.',
],
sections=[
 ('styles', 'Styles and variables', 'Set up styles and variables', [
  '<ul><li><strong>Colours:</strong> name them by role (text, background, accent) as well as by shade.</li><li><strong>Type:</strong> one text style for each heading level and body size, with line height and letter spacing set.</li><li><strong>Spacing:</strong> a small spacing scale, such as 4, 8, 16, 24, 32, 48, 64, used consistently.</li></ul>',
  '<p>These map directly to Webflow variables and classes. A file with 40 slightly different greys becomes a site with 40 classes nobody can maintain.</p>',
 ]),
 ('components', 'Components', 'Build with components and auto layout', [
  '<p>Buttons, cards, navigation, footers and form fields should be Figma components with variants for each state. Use auto layout so spacing and alignment are clear. If something is meant to stretch, wrap or stay fixed, auto layout shows it.</p>',
 ]),
 ('responsive', 'Screen sizes', 'Design for every screen size', [
  '<p>Webflow builds for desktop, tablet and phone. At minimum, design desktop and mobile for every unique section. For complex sections, such as pricing tables or large grids, add a tablet frame too.</p>',
  '<p>Where you don’t design a size, write a note: “stacks to one column”, “scrolls sideways”, “menu becomes a drawer”.</p>',
 ]),
 ('cms', 'CMS content', 'Mark what comes from the CMS', [
  '<p>Anything your team will add often, such as posts, case studies, jobs or team members, should be a CMS collection. Design one template page and one list card, and show long and short examples so the layout holds up with real content.</p>',
 ]),
 ('motion', 'Interactions', 'Explain interactions and motion', [
  '<p>Prototypes help, but a sentence is often clearer: “Fade up 16px on scroll, 0.4s, once.” Note hover and focus states, and say which animations should switch off for people who prefer reduced motion.</p>',
 ]),
 ('assets', 'Assets', 'Prepare images, icons and fonts', [
  '<ul><li>Export icons and logos as SVG.</li><li>Supply photos at around twice their display size; the developer will compress them.</li><li>Confirm your font licence covers web use, and share the files or the Google Fonts name.</li></ul>',
  '<p>Our <a href="../figma-design-requirements">Figma design requirements</a> page has the full list we work from.</p>',
 ]),
],
faq=[
 ('Do I need to design a tablet layout?', 'Not always. For simple sections, desktop and mobile frames with a short note are enough. Design tablet frames for complex layouts such as pricing tables, comparison grids or multi-column footers.'),
 ('Can Webflow match my Figma design exactly?', 'Yes, Webflow gives full control over layout, type and spacing. The closer your Figma file follows consistent styles and auto layout, the faster and more exact the build will be.'),
 ('Should I use Figma variables?', 'Yes if you can. Figma variables for colour and spacing map well to Webflow variables, which makes the site easier to update later.'),
],
side=('Ready to hand off?', 'Send us your Figma file and we’ll tell you what’s missing before we quote.', '../figma-to-webflow', 'How our Figma to Webflow builds work'),
next=('Turning designs into a live site?', 'We build pixel-accurate, editable Webflow sites from your Figma files.', [
 ('../figma-to-webflow', 'Figma to Webflow development'),
 ('../figma-design-requirements', 'Our Figma design requirements'),
]),
),

# 3 --------------------------------------------------------------------------
dict(
slug='webflow-vs-astro-vs-nextjs-for-marketing-sites',
crumb='Webflow vs Astro vs Next.js',
category='Platforms',
title='Webflow, Astro or Next.js: which should your marketing site run on?',
seo_title='Webflow vs Astro vs Next.js for marketing sites | Miniflow',
desc='Webflow, Astro or Next.js for a marketing website: how they compare on editing, speed, SEO, content, integrations, cost and who needs to maintain them.',
lead='A plain comparison of three ways to build a marketing site, and the questions that decide which one fits your team.',
tldr=[
 ('Webflow:', 'best when marketers need to build and edit pages themselves without developers.'),
 ('Astro:', 'best for very fast, content-heavy sites where a developer is on hand and content lives in a headless CMS.'),
 ('Next.js:', 'best when the marketing site sits next to a web app, or needs logins, personalisation or heavy integrations.'),
 ('Decide by who edits:', 'the platform matters less than who will change the site every week.'),
],
intro=[
 'We build on all three, so we see the same question from both sides. Each one can produce a fast, well-ranked site. The real differences are in who can edit it, what it costs to change and how it grows.',
],
sections=[
 ('glance', 'At a glance', 'The short version', [
  '<div class="post-table" role="region" aria-label="Webflow, Astro and Next.js compared" tabindex="0"><table><thead><tr><th scope="col"></th><th scope="col">Webflow</th><th scope="col">Astro</th><th scope="col">Next.js</th></tr></thead><tbody><tr><th scope="row">Who edits</th><td>Marketers, visually</td><td>Editors in a headless CMS</td><td>Editors in a headless CMS</td></tr><tr><th scope="row">New page layouts</th><td>Built by your team</td><td>Developer, or CMS page builder</td><td>Developer, or CMS page builder</td></tr><tr><th scope="row">Speed</th><td>Good</td><td>Excellent</td><td>Very good</td></tr><tr><th scope="row">Hosting</th><td>Included</td><td>Your choice (Netlify, Vercel, Cloudflare)</td><td>Usually Vercel</td></tr><tr><th scope="row">App features</th><td>Limited</td><td>Some</td><td>Full</td></tr></tbody></table></div>',
 ]),
 ('webflow', 'Webflow', 'When Webflow fits', [
  '<p>Webflow is a visual builder with hosting and a CMS included. Your team can launch landing pages, edit copy and publish posts without waiting for a developer. It suits marketing teams that change the site often and don’t have engineers to spare.</p>',
  '<p>Its limits are CMS item caps on each plan, paid seats for editors and less freedom for app-style features.</p>',
 ]),
 ('astro', 'Astro', 'When Astro fits', [
  '<p>Astro builds pages ahead of time and sends very little JavaScript, which makes it one of the fastest options for content sites. Content usually lives in a headless CMS like <a href="../strapi-cms">Strapi</a> or <a href="../sanity-cms">Sanity</a>, so editors work in a form-based interface rather than on the page.</p>',
  '<p>It suits teams with a developer available and sites with lots of content, documentation or SEO pages.</p>',
 ]),
 ('nextjs', 'Next.js', 'When Next.js fits', [
  '<p>Next.js is a React framework that handles both static pages and app features like logins, dashboards and personalised content. If your product is already built in React, the marketing site can share components and design tokens with it.</p>',
  '<p>It needs the most developer time to run, so it pays off when the site does more than marketing.</p>',
 ]),
 ('choose', 'How to choose', 'Four questions that decide it', [
  '<ol><li><strong>Who changes the site every week?</strong> Marketers alone points to Webflow.</li><li><strong>Do you have a developer?</strong> If yes, Astro and Next.js open up.</li><li><strong>Does the site share anything with your product?</strong> Logins, data or components point to Next.js.</li><li><strong>How much content is there?</strong> Thousands of pages point to Astro or Next.js with a headless CMS.</li></ol>',
 ]),
],
faq=[
 ('Which is best for SEO?', 'All three can rank well. Webflow has SEO settings built in; Astro and Next.js give developers full control. Speed, content and structure matter more than the platform.'),
 ('Can marketers edit an Astro or Next.js site?', 'Yes, through a headless CMS such as Strapi or Sanity. Editors change text, images and posts in a form-based interface; new page layouts usually need a developer or a pre-built set of sections.'),
 ('Can we move from Webflow to Astro later?', 'Yes, but it is a rebuild, not an export. Content can be moved to a headless CMS and designs reused, so planning the content structure early makes a later move easier.'),
],
side=('Not sure which to pick?', 'Tell us about your team and site. We’ll recommend the platform that fits, not the one we prefer.', '../services', 'See what we build'),
next=('Choosing a platform?', 'We build on Webflow, Astro and Next.js from the same Figma files.', [
 ('../figma-to-astro', 'Figma to Astro'),
 ('../figma-to-nextjs', 'Figma to Next.js'),
 ('webflow-vs-wordpress-for-marketing-teams', 'Webflow vs WordPress for marketing teams'),
]),
),

# 4 --------------------------------------------------------------------------
dict(
slug='wcag-2-2-checklist-for-marketing-websites',
crumb='WCAG 2.2 checklist',
category='Accessibility',
title='WCAG 2.2 AA for marketing websites: a plain-English checklist',
seo_title='WCAG 2.2 AA checklist for marketing websites | Miniflow',
desc='A plain-English WCAG 2.2 AA checklist for marketing websites: contrast, keyboard use, focus, forms, images, video, motion and what changed in 2.2.',
lead='What WCAG 2.2 AA asks of a marketing site, in plain words, with the checks your team can run in an afternoon.',
tldr=[
 ('AA is the usual target:', 'it is the level most laws and procurement teams refer to.'),
 ('Most issues are basic:', 'low contrast, missing alt text, unlabelled forms and things you can’t reach with a keyboard.'),
 ('2.2 adds six AA and A checks:', 'focus not hidden, target size, no dragging-only actions, consistent help, no repeated entry and easier logins.'),
 ('Tools find about a third:', 'automated scans help, but keyboard and screen reader checks find the rest.'),
],
intro=[
 'Accessibility guidelines can read like legal text. This checklist turns WCAG 2.2 AA into checks a marketing team can understand and act on, grouped by what you see on a typical marketing site.',
 'It is a starting point, not a full audit, but it covers the issues we find on almost every site we review.',
],
sections=[
 ('visual', 'Colour and text', 'Colour, contrast and text', [
  '<ul><li>Body text has a contrast ratio of at least 4.5:1; large text at least 3:1.</li><li>Buttons, form borders and icons have at least 3:1 contrast against their background.</li><li>Colour is never the only way to show meaning, such as an error.</li><li>Text can be zoomed to 200% without breaking the layout.</li></ul>',
 ]),
 ('keyboard', 'Keyboard', 'Keyboard and focus', [
  '<ul><li>Every link, button, menu and form can be reached and used with the Tab key.</li><li>A visible focus outline shows where you are.</li><li>Focused items are not hidden behind sticky headers or cookie banners (new in 2.2).</li><li>Menus and pop-ups can be closed with Escape and don’t trap focus.</li></ul>',
 ]),
 ('content', 'Images and media', 'Images, video and motion', [
  '<ul><li>Meaningful images have alt text; decorative ones have empty alt.</li><li>Videos have captions; audio has a transcript.</li><li>Anything that moves for more than five seconds can be paused.</li><li>Animations respect the “reduce motion” setting.</li></ul>',
 ]),
 ('forms', 'Forms', 'Forms and buttons', [
  '<ul><li>Every field has a visible label, not just placeholder text.</li><li>Errors say what went wrong and how to fix it.</li><li>Click targets are at least 24 by 24 pixels, or spaced apart (new in 2.2).</li><li>People aren’t asked for the same information twice in one process (new in 2.2).</li><li>Logins don’t rely on memory puzzles; pasting passwords works (new in 2.2).</li></ul>',
 ]),
 ('structure', 'Structure', 'Page structure', [
  '<ul><li>One H1 per page, and headings in order.</li><li>Links say where they go; avoid a page full of “Read more”.</li><li>The page language is set, and every page has a unique title.</li><li>Help or contact links appear in the same place on every page (new in 2.2).</li></ul>',
 ]),
 ('test', 'How to test', 'How to test in an afternoon', [
  '<ol><li>Run an automated scan such as Lighthouse or axe on your top five pages.</li><li>Unplug your mouse and use each page with the keyboard only.</li><li>Zoom to 200% and check nothing overlaps.</li><li>Turn on VoiceOver or NVDA and listen to your homepage and main form.</li></ol>',
  '<p>For a full review, see our <a href="../accessible-websites">accessible websites</a> service.</p>',
 ]),
],
faq=[
 ('Is WCAG 2.2 a legal requirement?', 'It depends on where you operate and who you serve. Many laws, such as the European Accessibility Act, point to WCAG at level AA. Even where it is not required, meeting it reduces legal risk and helps more people use your site.'),
 ('Does an accessibility overlay make my site compliant?', 'No. Overlays don’t fix the underlying code and can make the site harder to use with assistive technology. Fixing the site itself is the reliable route.'),
 ('How often should we test?', 'Check new pages and templates before launch, and run a broader review at least once a year or after a redesign.'),
],
side=('Want a proper audit?', 'We test with a keyboard and screen readers, not just a scanner, and fix what we find.', '../accessible-websites', 'Our accessibility service'),
next=('Making your site accessible?', 'We build and fix sites to WCAG 2.2 AA on Webflow, Astro and Next.js.', [
 ('../accessible-websites', 'Accessible websites'),
 ('../webflow-accessibility', 'Webflow accessibility'),
]),
),

# 5 --------------------------------------------------------------------------
dict(
slug='how-to-make-your-marketing-website-load-fast',
crumb='Make your website load fast',
category='Speed',
title='How to make your marketing website load fast on any phone',
seo_title='How to make your marketing website load fast | Miniflow',
desc='How to speed up a marketing website: what Core Web Vitals measure, the usual causes of slow pages, and fixes for images, fonts, scripts and third-party tools.',
lead='What makes marketing sites slow, how Google measures it, and the fixes that make the biggest difference.',
tldr=[
 ('Google measures three things:', 'how fast the main content appears (LCP), how quickly the page reacts (INP) and how much it jumps around (CLS).'),
 ('Images are usually the problem:', 'large, uncompressed hero images and videos slow most pages.'),
 ('Third-party scripts come next:', 'chat widgets, tag managers and tracking pixels add up quickly.'),
 ('Test on a real phone:', 'your office laptop on fast Wi-Fi hides most speed problems.'),
],
intro=[
 'A slow site costs leads before anyone reads a word. Visitors on phones leave, ads cost more per click and search rankings slip. The good news is that most marketing sites are slow for the same handful of reasons.',
],
sections=[
 ('vitals', 'Core Web Vitals', 'What Core Web Vitals measure', [
  '<ul><li><strong>Largest Contentful Paint (LCP):</strong> how long the main content takes to appear. Aim for 2.5 seconds or less.</li><li><strong>Interaction to Next Paint (INP):</strong> how quickly the page responds to taps and clicks. Aim for 200 milliseconds or less.</li><li><strong>Cumulative Layout Shift (CLS):</strong> how much the page jumps while loading. Aim for 0.1 or less.</li></ul>',
  '<p>Google uses real visitor data, so these scores reflect your actual audience, including people on older phones.</p>',
 ]),
 ('images', 'Images and video', 'Fix images and video first', [
  '<ul><li>Serve modern formats such as AVIF or WebP.</li><li>Size images to how they display; don’t ship a 4000px photo into a 600px card.</li><li>Lazy-load images below the first screen, but never the hero image.</li><li>Replace autoplay background videos with a poster image on phones.</li></ul>',
 ]),
 ('fonts', 'Fonts', 'Load fonts carefully', [
  '<p>Use two font families at most, host them yourself, preload the one used in headings and use <code>font-display: swap</code> so text appears straight away. Each extra weight is another file to download.</p>',
 ]),
 ('scripts', 'Scripts', 'Cut third-party scripts', [
  '<p>List every tool loaded on the site: analytics, chat, heatmaps, A/B testing, ad pixels. Remove what nobody uses, and delay the rest until after the page has loaded or the visitor interacts.</p>',
 ]),
 ('layout', 'Layout shift', 'Stop the page jumping', [
  '<p>Set width and height on images and videos, reserve space for cookie banners and embeds, and avoid inserting content above what people are already reading.</p>',
 ]),
 ('test', 'How to test', 'How to test speed properly', [
  '<ol><li>Check field data in PageSpeed Insights or Google Search Console.</li><li>Run Lighthouse in mobile mode for detailed fixes.</li><li>Open the site on a mid-range phone on mobile data.</li></ol>',
  '<p>Our <a href="../website-speed-optimization">website speed optimization</a> service covers all of this, with before and after scores.</p>',
 ]),
],
faq=[
 ('Does site speed affect SEO?', 'Yes. Core Web Vitals are part of Google’s page experience signals. They are rarely the deciding factor alone, but a slow site loses visitors, which hurts results either way.'),
 ('Is Webflow fast?', 'Webflow sites can be very fast. Speed depends mostly on image sizes, fonts, interactions and third-party scripts, all of which can be tuned.'),
 ('What is a good PageSpeed score?', 'Aim for 90 or above on mobile in Lighthouse, but treat passing Core Web Vitals in real-user data as the goal that matters.'),
],
side=('Is your site slow?', 'We find what’s slowing it down and fix it, with before and after scores.', '../website-speed-optimization', 'Our speed service'),
next=('Want a faster site?', 'Speed, SEO and accessibility work best when fixed together.', [
 ('../website-speed-optimization', 'Website speed optimization'),
 ('../seo-optimization', 'SEO optimization'),
]),
),

# 6 --------------------------------------------------------------------------
dict(
slug='how-to-get-your-website-cited-in-ai-answers',
crumb='Get cited in AI answers',
category='SEO',
title='How to get your website cited in AI answers',
seo_title='How to get your website cited in AI answers | Miniflow',
desc='How to make your website easier for ChatGPT, Gemini and AI search to find, understand and cite: clear answers, structure, schema, proof and tracking.',
lead='Practical steps to help AI search tools understand your business and recommend it, without chasing tricks.',
tldr=[
 ('AI tools still read web pages:', 'they favour pages that are clear, well structured and easy to quote.'),
 ('Answer real questions:', 'put direct answers to buyer questions near the top of relevant pages.'),
 ('Structure helps machines too:', 'clear headings, tables, lists and schema make content easier to extract.'),
 ('Proof travels:', 'reviews, case studies and mentions on other sites shape what AI says about you.'),
],
intro=[
 'More buyers now ask ChatGPT, Gemini or Google’s AI answers before they ever click a link. Answer engine optimisation, or AEO, is the work of making your site easy for those tools to find, trust and quote.',
 'Most of it is good SEO and clear writing. Here is what matters for a marketing site.',
],
sections=[
 ('questions', 'Questions', 'Start with the questions buyers ask', [
  '<p>List the questions your sales team hears every week: what it costs, how long it takes, how you compare to alternatives, who it is for. Each one deserves a clear, quotable answer on your site, in the first sentence or two of the relevant section.</p>',
 ]),
 ('structure', 'Structure', 'Write in a structure AI can quote', [
  '<ul><li>One topic per page, with a heading that matches the question.</li><li>Short paragraphs that make sense on their own.</li><li>Tables for comparisons and lists for steps.</li><li>Specific facts: numbers, timelines, platforms, locations.</li></ul>',
 ]),
 ('technical', 'Technical basics', 'Get the technical basics right', [
  '<ul><li>Pages are crawlable, fast and render their text without JavaScript tricks.</li><li>Schema markup for your organisation, articles, FAQs and services.</li><li>A clear sitemap and no important pages hidden behind forms.</li><li>Check your robots.txt doesn’t block AI crawlers you want to reach you.</li></ul>',
 ]),
 ('proof', 'Proof', 'Build proof beyond your own site', [
  '<p>AI tools combine many sources. Reviews on platforms like Clutch or G2, mentions in industry articles and consistent descriptions across your profiles all shape how they describe you. Keep your company description the same everywhere.</p>',
 ]),
 ('measure', 'Measuring', 'How to measure it', [
  '<ul><li>Ask the AI tools your buyers use the questions you want to rank for, and record the answers monthly.</li><li>Watch referral traffic from AI tools in your analytics.</li><li>Add “How did you hear about us?” to your contact form.</li></ul>',
 ]),
],
faq=[
 ('Is AEO different from SEO?', 'It builds on SEO. Crawlable, fast, well-structured pages with useful content help both. AEO puts more weight on direct answers, clear facts and mentions on other sites.'),
 ('Does schema markup make AI cite us?', 'It helps tools understand your pages but guarantees nothing. Clear content and outside proof matter more.'),
 ('Should we block AI crawlers?', 'That depends on your goals. If you want AI tools to recommend you, blocking their crawlers makes that harder. Many marketing sites allow them and protect only private or paid content.'),
],
side=('Want to be found in AI answers?', 'We structure your site and content so search engines and AI tools can understand it.', '../seo-optimization', 'Our SEO service'),
next=('Improving how you’re found?', 'Start with the basics that help both search and AI.', [
 ('webflow-seo-settings-before-launch', 'Webflow SEO: the settings to check before launch'),
 ('../seo-optimization', 'SEO optimization'),
]),
),

# 7 --------------------------------------------------------------------------
dict(
slug='website-conversion-audit-checklist',
crumb='Website conversion audit',
category='Conversion',
title='Website conversion audit: 15 checks before you spend more on ads',
seo_title='Website conversion audit checklist: 15 checks | Miniflow',
desc='A 15-point website conversion audit for marketing teams: messaging, calls to action, forms, proof, pricing, speed and tracking, checked before you buy more traffic.',
lead='Fifteen checks that show why visitors leave without getting in touch, and what to fix first.',
tldr=[
 ('Fix the leak before adding water:', 'more traffic to a page that doesn’t convert just costs more.'),
 ('Clarity beats cleverness:', 'visitors should know what you do and who it’s for within five seconds.'),
 ('Forms lose the most leads:', 'every extra field and unclear next step costs enquiries.'),
 ('Measure before you change:', 'make sure form submissions and calls are tracked first.'),
],
intro=[
 'When leads drop, the first instinct is to buy more traffic. Often the problem is the website itself. Run these checks on your homepage, top landing pages and contact page before you raise the ad budget.',
],
sections=[
 ('message', 'Messaging', 'Messaging (checks 1 to 4)', [
  '<ol><li>The headline says what you do and who it’s for, in plain words.</li><li>The page matches the ad or search that brought people there.</li><li>Benefits come before features.</li><li>Jargon is replaced with words your buyers use.</li></ol>',
 ]),
 ('cta', 'Calls to action', 'Calls to action (checks 5 to 7)', [
  '<ol start="5"><li>There is one main action on each page, and it is visible without scrolling.</li><li>The button says what happens next, such as “Book a 20-minute call”.</li><li>There is a lower-commitment option for people not ready to talk.</li></ol>',
 ]),
 ('forms', 'Forms', 'Forms (checks 8 to 10)', [
  '<ol start="8"><li>Only ask for what you need to reply.</li><li>Errors are clear and don’t wipe what was typed.</li><li>The thank-you message says what happens next and when.</li></ol>',
 ]),
 ('proof', 'Proof', 'Proof and trust (checks 11 to 13)', [
  '<ol start="11"><li>Client logos, reviews or results appear near the main call to action.</li><li>Case studies show real outcomes, not just screenshots.</li><li>Pricing, or at least a starting price, is easy to find.</li></ol>',
 ]),
 ('tech', 'Speed and tracking', 'Speed and tracking (checks 14 and 15)', [
  '<ol start="14"><li>The page loads in under three seconds on a phone. See <a href="how-to-make-your-marketing-website-load-fast">how to make your site load fast</a>.</li><li>Form submissions, calls and bookings are tracked as conversions.</li></ol>',
 ]),
 ('next', 'What to fix first', 'What to fix first', [
  '<p>Start with tracking, then the highest-traffic page. Fix the headline and main call to action, then the form. Change one thing at a time where you can, so you know what worked.</p>',
 ]),
],
faq=[
 ('What is a good website conversion rate?', 'It varies widely by industry and offer. B2B service sites often see one to three percent of visitors enquire. Compare against your own past results rather than a general average.'),
 ('How long before we see results?', 'Quick fixes such as clearer headlines and shorter forms can show results within weeks, depending on traffic. Lower-traffic sites need longer to be sure.'),
 ('Do we need A/B testing tools?', 'Not at first. With modest traffic, fixing clear problems is faster than testing. A/B tests become useful once you have enough visitors for reliable results.'),
],
side=('Not getting enough leads?', 'We review your site, find where visitors drop off and fix the pages that matter most.', '../conversion-focused-websites', 'Our conversion service'),
next=('Want a site that converts?', 'We design and build websites around the action you want visitors to take.', [
 ('../conversion-focused-websites', 'Conversion-focused websites'),
 ('../saas-page-types', 'SaaS page types, with examples'),
]),
),

# 8 --------------------------------------------------------------------------
dict(
slug='webflow-cms-vs-headless-cms',
crumb='Webflow CMS vs headless CMS',
category='CMS',
title='Webflow CMS or a headless CMS like Strapi: which does your team need?',
seo_title='Webflow CMS vs headless CMS (Strapi, Sanity) | Miniflow',
desc='Webflow CMS vs a headless CMS such as Strapi or Sanity: how they compare on editing, content limits, multiple channels, languages, cost and developer needs.',
lead='When Webflow’s built-in CMS is enough, and when your content is better off in a headless CMS.',
tldr=[
 ('Webflow CMS is simplest:', 'content and design live in one place and editors see changes on the page.'),
 ('Headless CMS is more flexible:', 'one source of content can feed your site, app, docs and other channels.'),
 ('Scale changes the answer:', 'very large archives, complex relationships or many languages favour headless.'),
 ('Headless needs developers:', 'you need someone to build and maintain the front end.'),
],
intro=[
 'Every marketing site needs somewhere to keep posts, case studies and other repeatable content. The choice is usually between the CMS built into your site builder and a separate headless CMS. Here is how to decide.',
],
sections=[
 ('webflow', 'Webflow CMS', 'What Webflow CMS does well', [
  '<p>Content and design live together. Editors update text and images directly on the page, and collections plug straight into templates your team can style visually. There is no separate system to host or connect.</p>',
  '<p>The trade-offs are item limits on each plan, simpler field types and content that is mainly built for one website.</p>',
 ]),
 ('headless', 'Headless CMS', 'What a headless CMS does well', [
  '<p>A headless CMS such as <a href="../strapi-cms">Strapi</a> or <a href="../sanity-cms">Sanity</a> stores content separately and sends it to any front end through an API. That suits teams publishing to more than one place, managing thousands of entries or working in several languages.</p>',
  '<p>Editors work in forms rather than on the page, though live previews can close that gap.</p>',
 ]),
 ('compare', 'Compared', 'How they compare', [
  '<div class="post-table" role="region" aria-label="Webflow CMS and headless CMS compared" tabindex="0"><table><thead><tr><th scope="col"></th><th scope="col">Webflow CMS</th><th scope="col">Headless CMS</th></tr></thead><tbody><tr><th scope="row">Editing</th><td>On the page</td><td>In forms, with preview</td></tr><tr><th scope="row">Content volume</th><td>Capped by plan</td><td>Very large</td></tr><tr><th scope="row">Channels</th><td>Mainly one website</td><td>Any site, app or channel</td></tr><tr><th scope="row">Developer needed</th><td>For setup</td><td>For setup and ongoing work</td></tr><tr><th scope="row">Hosting</th><td>Included</td><td>Cloud plan or self-hosted</td></tr></tbody></table></div>',
 ]),
 ('choose', 'How to choose', 'How to choose', [
  '<ul><li>Choose Webflow CMS if marketers run the site alone and content fits within plan limits.</li><li>Choose a headless CMS if content feeds more than one channel, needs complex relationships or will grow into thousands of entries.</li><li>If you might move later, plan collection fields carefully now so content can be exported cleanly.</li></ul>',
 ]),
],
faq=[
 ('Can Webflow be used with a headless CMS?', 'Yes, with sync tools or custom integrations, but it adds complexity. If you need headless content, a front end such as Astro or Next.js is usually simpler.'),
 ('Is Strapi free?', 'Strapi’s open-source version is free to self-host; you pay for hosting and maintenance. Strapi also offers paid cloud plans.'),
 ('Which is easier for editors?', 'Webflow’s on-page editing is usually easier to learn. A well-set-up headless CMS with live preview can be just as comfortable for regular editors.'),
],
side=('Planning your content?', 'We set up Webflow CMS, Strapi and Sanity, and help you choose before you build.', '../strapi-cms', 'Our Strapi CMS service'),
next=('Choosing a CMS?', 'Content structure decides how easy your site is to grow.', [
 ('webflow-vs-astro-vs-nextjs-for-marketing-sites', 'Webflow, Astro or Next.js for your marketing site'),
 ('../strapi-cms', 'Strapi CMS development'),
]),
),

# 9 --------------------------------------------------------------------------
dict(
slug='saas-website-pages-checklist',
crumb='SaaS website pages checklist',
category='SaaS',
title='The pages every SaaS website needs before launch',
seo_title='SaaS website pages checklist: what to build first | Miniflow',
desc='The pages a SaaS website needs at launch and as it grows: homepage, product, pricing, use cases, integrations, comparisons, proof, legal and support pages.',
lead='A practical list of SaaS website pages, split into what you need at launch and what to add as you grow.',
tldr=[
 ('Launch lean:', 'homepage, product, pricing, about, contact and legal pages cover most early needs.'),
 ('Grow with intent:', 'add use case, integration and comparison pages as you learn what buyers search for.'),
 ('Proof is a page type:', 'case studies and a customers page do work a homepage can’t.'),
 ('Plan the CMS early:', 'repeatable pages like integrations and case studies belong in collections.'),
],
intro=[
 'SaaS sites tend to grow page by page without a plan. This list helps you decide what to build now and what can wait, so the site supports sales from day one.',
 'For examples of each, browse our <a href="../saas-page-types">library of SaaS page types</a>.',
],
sections=[
 ('launch', 'At launch', 'Pages you need at launch', [
  '<ul><li><strong>Homepage:</strong> what the product does, who it’s for and the next step.</li><li><strong>Product or features:</strong> the main jobs the product does, with screenshots.</li><li><strong>Pricing:</strong> plans, what’s included and answers to common questions.</li><li><strong>About:</strong> who is behind it and why.</li><li><strong>Contact or demo:</strong> a short form and a clear promise of what happens next.</li><li><strong>Legal:</strong> privacy policy, terms and cookie policy.</li></ul>',
 ]),
 ('grow', 'As you grow', 'Pages to add as you grow', [
  '<ul><li><strong>Use case and industry pages:</strong> one per audience you sell to.</li><li><strong>Integrations:</strong> a directory, with a page for each key tool.</li><li><strong>Comparisons:</strong> honest pages comparing you to the alternatives buyers consider.</li><li><strong>Case studies and customers:</strong> results told in your customers’ words.</li><li><strong>Security and trust:</strong> certifications, data handling and status.</li><li><strong>Changelog and docs:</strong> proof the product is active and well supported.</li></ul>',
 ]),
 ('cms', 'Plan the CMS', 'Which pages belong in the CMS', [
  '<p>Anything you will add regularly should be a CMS collection: posts, case studies, integrations, use cases, jobs and changelog entries. Build one strong template and your team can publish new pages without design work.</p>',
 ]),
 ('order', 'Build order', 'A sensible build order', [
  '<ol><li>Launch set, done well.</li><li>Case studies, as soon as you have two good stories.</li><li>Integration and comparison pages, based on sales questions.</li><li>Use case pages for your main audiences.</li></ol>',
 ]),
],
faq=[
 ('How many pages should a SaaS website have at launch?', 'Usually between eight and fifteen: the core pages plus legal pages. It is better to launch a small set done well than a large site with thin pages.'),
 ('Should we show pricing on our website?', 'Showing at least a starting price usually helps by setting expectations and filtering out poor-fit leads. Enterprise plans can still say “Contact us”.'),
 ('Do comparison pages work?', 'Yes, when they are fair. Buyers search for comparisons, and an honest page that admits where a competitor is stronger builds trust.'),
],
side=('Planning a SaaS site?', 'We design and build SaaS websites on Webflow, Astro and Next.js, with a CMS your team can run.', '../saas-page-types', 'Browse SaaS page types'),
next=('Building your SaaS site?', 'See examples of every page type before you design.', [
 ('../saas-page-types', 'SaaS page types, with examples'),
 ('../saas-glossary', 'SaaS glossary'),
]),
),

# 10 -------------------------------------------------------------------------
dict(
slug='website-redesign-or-rebuild',
crumb='Redesign, rebuild or refresh',
category='Planning',
title='Redesign, rebuild or refresh? How to decide what your website needs',
seo_title='Website redesign vs rebuild vs refresh | Miniflow',
desc='How to decide whether your website needs a refresh, a redesign or a full rebuild, based on your brand, platform, content, speed and what your team needs to do.',
lead='Not every tired website needs starting again. Here is how to tell what yours needs, and what each option involves.',
tldr=[
 ('Refresh:', 'new copy, images and small design updates on the same site and platform.'),
 ('Redesign:', 'a new look and structure, often on the same platform.'),
 ('Rebuild:', 'a new platform or codebase, usually because the current one blocks your team.'),
 ('Let the problem decide:', 'unclear messaging needs words, not a new platform.'),
],
intro=[
 'A new brand, a funding round or a new marketing lead often brings the same request: we need a new website. Sometimes that’s true. Often a smaller change would get results sooner and for less.',
],
sections=[
 ('refresh', 'Refresh', 'When a refresh is enough', [
  '<p>Choose a refresh if the site works technically, your team can edit it and the problem is mainly messaging, outdated content or a few weak pages. Rewrite key pages, update visuals and fix the obvious conversion issues.</p>',
 ]),
 ('redesign', 'Redesign', 'When you need a redesign', [
  '<p>Choose a redesign if your brand has changed, the structure no longer matches what you sell or the design feels behind your competitors, but the platform still suits your team. A redesign usually covers new page layouts, a design system and updated content.</p>',
 ]),
 ('rebuild', 'Rebuild', 'When a rebuild is the right call', [
  '<ul><li>Every change needs a developer.</li><li>The site is slow and fixes don’t stick.</li><li>Plugins, security updates or hosting are a constant problem.</li><li>You need features the platform can’t support.</li></ul>',
  '<p>A rebuild is also a chance to move platform, for example from <a href="wordpress-to-webflow-migration-checklist">WordPress to Webflow</a>.</p>',
 ]),
 ('decide', 'How to decide', 'Five questions to decide', [
  '<ol><li>Can your team update the site without help?</li><li>Does the site pass Core Web Vitals on mobile?</li><li>Does the message match what you sell today?</li><li>Does the design reflect your current brand?</li><li>Is the platform blocking anything you need?</li></ol>',
  '<p>Mostly “yes” to 1, 2 and 5 means refresh or redesign. Mostly “no” to 1, 2 and 5 means rebuild.</p>',
 ]),
 ('protect', 'Protect your rankings', 'Protect what already works', [
  '<p>Whatever you choose, keep the pages that bring in traffic and leads. Map old URLs to new ones with redirects, keep meta data and track rankings for a few weeks after launch.</p>',
 ]),
],
faq=[
 ('How long does a website redesign take?', 'A refresh can take a few weeks; a redesign or rebuild of a typical marketing site usually takes six to twelve weeks, depending on page count, content and approvals.'),
 ('Will a redesign hurt our SEO?', 'It doesn’t have to. Keeping strong pages, setting up redirects and preserving meta data protects rankings. Most drops come from deleted pages and missing redirects.'),
 ('Can we redesign in stages?', 'Yes. Many teams start with the homepage and key landing pages, then move through the rest of the site, especially when using a shared design system.'),
],
side=('Not sure what your site needs?', 'We’ll review your site and tell you honestly whether to refresh, redesign or rebuild.', '../web-design', 'Our web design service'),
next=('Planning a new website?', 'Get the brief right and the rest goes faster.', [
 ('how-to-brief-a-webflow-agency', 'How to brief a Webflow agency'),
 ('../web-design', 'Web design'),
]),
),
]
