---
name: redesign
description: >
  Redesign an existing blog article in this repo's /blog folder. Use when the
  user types "/redesign <article path>" or asks to visually redesign, restyle,
  or re-skin one specific article. Keeps the URL, title, meta tags, meaning and
  links intact; changes only presentation.
---

# /redesign — redesign one blog article

Input: an article path, e.g. `/redesign blog/zoom-interview-tips.html`.

## Step 1 — Get the article path

- Use the path given. If missing, ask the user for it.
- Check the file exists. If not, list `/blog/*.html` and ask which one.
- Never redesign more than one article per invocation.

## Step 2 — Study the repo conventions (first time only)

Read once, before touching anything:

1. `CLAUDE.md` (repo root).
2. Three of the newest articles, e.g. `blog/reading-code-is-the-new-superpower.html`,
   `blog/coding-is-not-dead-ai-assisted-coding.html`, `blog/ai-era-software-engineering-interviews.html`.
3. Note the conventions: `.blog-layout.has-rail` three-column grid (author sidebar
   `#author-sidebar` + article + rail from `/css/articles-rail.css`), header loaded
   into `#desktop-nav-bar`, footer into `#footer`, scripts at the bottom
   (jquery, bootstrap bundle, `/js/main.js`), fonts (Poppins + Fraunces +
   JetBrains Mono via Google Fonts), full SEO meta block + JSON-LD, dark mode via
   `/css/dark-mode.css` and `/js/theme.js`.

## Step 3 — Inventory the article (do this before editing)

Read the whole article file. Write down, in a scratch list (session notes or
/tmp): every section heading, every fact/claim, every link (href), every image,
the title, meta tags, and the article URL. This list is the contract — nothing on
it may be lost or changed in meaning.

## Step 4 — Pick a visual theme for THIS article

Choose a theme that suits the topic, not one fixed look for all articles:

- Match the palette to the mood (e.g. interview prep → confident blues/violets;
  workplace humour → warm ambers; health/productivity → emeralds).
- Use at most TWO font families total (display/serif + sans; keep the site's
  Poppins unless the topic argues otherwise).
- Choose 2–3 interactive elements that EXPLAIN the content, e.g. a before/after
  toggle, an accordion checklist, a tabbed comparison, a hover-reveal diagram,
  a reading-progress bar, scroll-reveal cards. No interaction for decoration's sake.

## Step 5 — Share the design plan, then build

Post a five-bullet plan to the user (theme, fonts, layout accents, the interactive
elements, what changes vs stays). Then BUILD IMMEDIATELY — do not wait for approval.

## Step 6 — Redesign the article

- You CAN rewrite/enhance the existing sentences to make the article significantly better. Improve wording, clarity, flow and punch — but never change the meaning, and never invent facts.
- If the article is less than 3000 words, improve and expand it to a 3000-word minimum. Add substance (explanations, examples framed from the existing content, deeper treatment of each section) — never filler.
- Restructure the body markup for impact: hero header, standfirst, numbered/coloured
  section cards, pull quotes, callouts, comparison grids — reuse and extend the
  component patterns from the newest articles (see Step 2).
- Keep all CSS/JS inline in the article file; no frameworks, no build step.
- Preserve: URL/filename, `<title>`, all meta tags + JSON-LD, canonical link,
  share strip links, `#mock-interview-ad` include if present, footer/nav/sidebar
  loads, `reading-progress` + `back-to-top` scripts.
- Three-column layout on desktop (`.blog-layout.has-rail`), stacking to one
  column on mobile — copy the responsive media queries from a recent article.
- Accessibility: keyboard-focusable interactive elements, visible focus styles,
  readable contrast (aim WCAG AA), respect `prefers-reduced-motion` for all
  animations and reveals.

## Step 7 — Verify

1. Diff-check against the Step 3 inventory: same sections, facts, links, images.
2. Serve locally (`python3 -m http.server 8123` from repo root) and open the page.
3. Test at desktop width (≥1240px shows the rail) and mobile width (≤480px).
4. Test every interactive element with keyboard AND mouse; toggle dark mode.
5. Check the browser console for errors — fix any.
6. Kill the server when done. Do NOT commit; leave changes for user review
   unless the user explicitly asked to commit.

## Step 8 — Report

Tell the user: what changed (theme, fonts, components, interactions), what was
verified (desktop/mobile, dark mode, console, interactions), and anything that
could NOT be verified and why.

## Hard rules

- Never use em dashes in the sentences. Use commas, colons, parentheses, or split into two sentences instead.
- Keep the URL, title, meta tags, meaning and links. Never invent statistics or quotes.
- Plain HTML, CSS and JavaScript only. No frameworks, no build step.
- Change only the given article file (plus its own inline assets). Never touch
  other articles, components, or css/ unless the user explicitly asks.
- Keep the three-column layout on desktop, stacking on mobile.
- Keyboard friendly, readable contrast, reduced motion respected.