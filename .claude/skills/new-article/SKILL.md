---
name: new-article
description: >
  Create a new blog article for the ManojSatishkumar.github.io personal site
  (manojsatishkumar.com) in the established beautiful, colorful article style.
  Use when the user says "write a new blog article", "add a blog post about X",
  "/new-article", or asks for a new entry in the /blog folder of the personal
  portfolio site. Produces a 3000+ word article with the same 3-column layout,
  bespoke hero SVG, SEO metadata, and listing registration as recent articles.
version: "0.1.0"
author: Manoj Satishkumar
keywords:
  - blog
  - article
  - writing
  - new-article
---

# /new-article — Personal blog article generator

Create a new blog article in `/Users/manoj.satishkumar/Projects/personal/ManojSatishkumar.github.io/blog/`.

## Default quality bar (apply unless the user overrides)

- **Extremely beautiful, professional, pleasing, attention-grabbing, intuitive,
  colorful and enjoyable** reading experience. Use innovation to make it the best
  it can possibly be.
- **3000+ words** of prose. Verify with the word-count check below.
- **Easy/fun to read**: short paragraphs, punchlines, pull quotes, visual
  components, varied rhythm. Never a wall of text.
- **Same 3-column layout as other latest articles** (author sidebar + article +
  sticky "More articles" rail).

## Step 1 — Read the reference article (always)

Before writing anything, read the most recent article to absorb the current
design system. Do not trust memory; read the file:

```
/Users/manoj.satishkumar/Projects/personal/ManojSatishkumar.github.io/blog/coding-is-not-dead-ai-assisted-coding.html
```

It contains the full inline design system: CSS variables, fonts (Poppins /
Fraunces / JetBrains Mono), gradient utilities (`g-sky`, `g-violet`, `g-amber`,
`g-rose`, `g-emerald`, `g-slate`), and component patterns. Reuse these classes
exactly — they are what makes the articles look consistent and premium.

Also skim `blog/reading-code-is-the-new-superpower.html` (newest article) for
the latest component vocabulary (ladder, diff-card, weeks grid, etc.).

## Step 2 — Derive the article identity

From the user's topic, decide:

1. **slug** — kebab-case filename, e.g. `my-topic.html` → URL
   `https://manojsatishkumar.com/blog/<slug>.html`
2. **title** — catchy main title + subtitle after a period or em dash.
3. **category** — one of: `AI Coding`, `Career`, `Interview`, `Workplace`,
   `Tech Talk`, `Journey`, `Field Notes` (match existing cards in
   `blog/index.html`).
4. **hero concept** — one bespoke SVG hero image (see Step 4). 1200×630.
5. **section outline** — 10–14 numbered sections + a conclusion. Each section
   gets a `section-kicker` (`NN &middot; label`) and an `id` anchor. Include a
   TLDR box and a table of contents (`toc`) near the top.
6. **palette accents** — pick which gradient accents carry which sections; keep
   the sky→violet→pink brand gradient as the through-line.

## Step 3 — Write the article page

Copy the overall skeleton from the reference article. Required structure:

```html
<head>
  <!-- full SEO block: title, description, keywords, canonical, og:*, twitter:*,
       JSON-LD BlogPosting (headline, image, author, publisher, datePublished) -->
  <!-- Google Fonts: Poppins + Fraunces + JetBrains Mono -->
  <!-- Font Awesome 6.4.2, /lib/bootstrap/css/bootstrap.min.css -->
  <!-- /css/dark-mode.css, /css/articles-rail.css, /js/articles-rail.js (defer) -->
  <!-- <script> IntersectionObserver → html.js-reveal </script> -->
</head>
<body>
  <div class="reading-progress" id="reading-progress"></div>
  <div id="desktop-nav-bar"></div>
  <div class="nav-spacer"></div>
  <div class="blog-layout has-rail">
    <aside class="author-sidebar" id="author-sidebar"></aside>
    <main class="article-container">
      <article class="article-content">
        <img src="/images/blogs/<hero>.svg" class="article-hero" alt="...">
        <div class="article-body">
          <header class="article-header"> category / title (with .title-hl
            gradient span) / .standfirst / .article-meta (author, min read, date)
          </header>
          <div class="article-prose"> ... sections ... </div>
          <div class="share-strip"> twitter / linkedin / facebook / whatsapp </div>
        </div>
      </article>
    </main>
  </div>
  <div id="footer"></div>
  <button class="back-to-top" ...>
  <!-- scripts: jquery, bootstrap bundle, /js/main.js -->
  <!-- inline script: load nav/footer/sidebar partials, reading progress,
       back-to-top, [data-copy] prompt copy, IntersectionObserver reveal -->
</body>
```

### Content vocabulary (use generously, tastefully)

The reference articles use a rich component library defined inline in the page.
Reuse and invent freely:

- `lede` (drop-cap opening), `punchline`, `statement`, `pullquote`, `manifesto`
- `debate` bubbles, `evolve` before/after, `flows` comparison, `candidates` VS
- `tldr`, `toc`, `section-kicker`, `pillar` cards, `concept-chips`
- `fundamentals` tiles, `checklist`, `chip-board`, `tips` grid, `steps` timeline
- `weeks`/`loop`/`ladder` grids, `diff-card`, `prompt` with copy button,
  `failure-chips`, `quality` chips, `future-traits`, `audience`, `final-q` + CTA row
- `reveal` class on components for scroll-in animation

Rules of thumb:
- One striking visual component every 2–4 sections; never two identical grids
  back to back — vary shape, color, and rhythm.
- Dark `manifesto`/`pullquote` moments break up light prose.
- Every article ends with: audience-specific advice → manifesto → `final-q`
  with LinkedIn share + mailto CTA.
- Keep all internal links absolute (`https://manojsatishkumar.com/...`).

## Step 4 — Hero image

Create a bespoke 1200×630 SVG at `images/blogs/<slug>.svg` matching the site's
dark cosmic style: `#0b1224`→`#1e1b4b` background, radial glows, the brand
gradient (#0ea5e9 → #8b5cf6 → #ec4899), faint monospace code-rain background,
and a concept that visualizes the article's core metaphor. Keep text in the SVG
minimal and legible. View it in a browser to check for overlaps before moving on.

## Step 5 — Register the article

Add an `.article-card` entry for the new article **at the top** of the
`articles-grid` section in BOTH:

1. `blog/index.html`
2. `components/blog-articles-grid.html`

Card markup pattern (match existing cards exactly):

```html
<a href="/blog/<slug>.html" class="article-card" data-category="<category>">
  <div class="article-card-image">
    <img src="/images/blogs/<slug>.svg" alt="...">
    <span class="article-card-category">...</span>
  </div>
  <div class="article-card-body">
    <h3 class="article-card-title">...</h3>
    <p class="article-card-excerpt">...</p>
    <div class="article-card-meta">
      <span class="article-card-meta-item"><i class="fas fa-clock"></i> NN min</span>
      <span class="read-more-link">Read <i class="fas fa-arrow-right"></i></span>
    </div>
  </div>
</a>
```

If `blog/index.html` maintains JSON-LD `ListItem`/`ItemList` breadcrumbs for
articles, follow whatever pattern is already there (check before assuming).

## Step 6 — Verify

1. **Word count ≥ 3000** (prose only, excluding pre/code blocks):
   ```bash
   python3 -c "
   import re, html
   t = open('<article path>').read()
   m = re.search(r'<div class=\"article-prose\">(.*?)<div class=\"share-strip\">', t, re.S)
   body = re.sub(r'<pre.*?</pre>', '', m.group(1), flags=re.S)
   print(len(html.unescape(re.sub(r'<[^>]+>', ' ', body)).split()))"
   ```
2. Serve locally and screenshot-check: `python3 -m http.server 8123` from the
   repo root, open `http://localhost:8123/blog/<slug>.html`, verify hero,
   layout (3 columns on wide screens), dark mode, and the rail. Kill the server
   when done.
3. Check for broken icon classes (`fas fa-*` must exist in FA 6.4.2 — prefer
   common ones already used by existing articles).

## Step 7 — Offer to commit

Ask the user whether to commit. If yes, stage the four touched paths
(new article, hero SVG, `blog/index.html`, `components/blog-articles-grid.html`)
and commit with a descriptive message following the repo's style
(e.g. "Add blog article: <Title>" + a short body describing the article).
Do not push unless the user asks (they use `push.sh`).