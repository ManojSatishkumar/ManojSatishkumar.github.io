#!/usr/bin/env python3
"""Second-pass immersive upgrade for older blog articles.
Converts h4 section headings into numbered pillar cards (cycled accent colors),
adds hover lift, and sprinkles reveal classes on pillars. Idempotent: skips
headings already wrapped in .pillar.
"""
import re, pathlib

BLOG = pathlib.Path("/Users/manoj.satishkumar/Projects/personal/ManojSatishkumar.github.io/blog")

ARTICLES = [
    "how-to-get-promoted-to-senior-software-engineer.html",
    "12-types-of-software-developers-in-office.html",
    "professional-relationships-in-IT-The-key.html",
    "5-mistakes-you-should-avoid-as-a-manager-in-IT.html",
    "5-reasons-you-should-avoid-a-job-change-in-IT.html",
    "5-ways-to-overcome-The-Low-Salary-Syndrome.html",
    "4-types-of-1-on-1-meetings.html",
    "50-signs-your-co-worke-is-quitting-the-job.html",
    "gain-business-trip-to-abroad-for-junior-engineers-in-India.html",
]

# Accent cycle for pillar cards
ACCENTS = ["", "pillar--violet", "pillar--amber", "pillar--rose", "pillar--emerald"]

# Extra CSS appended to the immersive design-system block
EXTRA_CSS = """
        /* Immersive pass 2: pillar cards, lede, pullquote, hover motion */
        .pillar { --pillar: var(--c-sky); position: relative; margin: 1.8em 0; padding: 1.5em 1.6em 1.4em; border-radius: 22px; border: 1px solid var(--color-border); background: var(--color-surface); box-shadow: var(--shadow-md); overflow: hidden; transition: transform 0.25s ease, box-shadow 0.25s ease; }
        .pillar:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }
        .pillar::before { content: ""; position: absolute; inset: 0 auto 0 0; width: 5px; background: var(--pillar); }
        .pillar--violet { --pillar: var(--c-violet); }
        .pillar--amber { --pillar: var(--c-amber); }
        .pillar--rose { --pillar: var(--c-rose); }
        .pillar--emerald { --pillar: var(--c-emerald); }
        .pillar-head { display: flex; align-items: center; gap: 0.9em; margin-bottom: 0.9em; }
        .pillar-num { font-family: var(--font-mono); font-size: 2.2rem; font-weight: 700; line-height: 1; color: var(--pillar); opacity: 0.9; }
        .article-prose .pillar-title { margin: 0; font-family: var(--font-sans); font-size: 1.25rem; font-weight: 800; line-height: 1.25; color: var(--ink-strong); }
        .article-prose .pillar p { margin-bottom: 0.9em; }
        .article-prose .pillar p:last-child { margin-bottom: 0; }
        .article-prose .pillar h4 { display: none; }
        .article-prose .lede { font-size: 1.3rem; line-height: 1.75; color: var(--ink-strong); }
        .article-prose .lede::first-letter { font-family: var(--font-serif); float: left; font-size: 4.6em; line-height: 0.8; font-weight: 700; margin: 0.06em 0.12em 0 0; background: linear-gradient(135deg, #0ea5e9, #8b5cf6); -webkit-background-clip: text; background-clip: text; color: transparent; }
        .pullquote { position: relative; margin: 2em 0; padding: 0.4em 0 0.4em 1.2em; border-left: 5px solid transparent; border-image: linear-gradient(180deg, #22d3ee, #8b5cf6, #ec4899) 1; }
        .article-prose .pullquote p { margin: 0; font-family: var(--font-serif); font-size: clamp(1.4rem, 3vw, 1.9rem); font-weight: 600; font-style: italic; line-height: 1.35; color: var(--ink-strong); }
        .share-strip a:hover { transform: translateY(-2px); }
        .article-prose ol li::marker { color: var(--c-violet); font-weight: 700; }
"""

H4_RE = re.compile(r"<h4>(.*?)</h4>", re.S)

def strip_title(t):
    t = re.sub(r"<[^>]+>", "", t).strip()
    return t

def num_for(title, idx):
    # extract leading number if present (#1, 1., Type #3, Mistake #2, Reason #5)
    m = re.search(r"#?\s*(\d+)", title)
    return m.group(1).zfill(2) if m else str(idx + 1).zfill(2)

def pillar_block(title_html, idx):
    title = strip_title(title_html)
    accent = ACCENTS[idx % len(ACCENTS)]
    num = num_for(title, idx)
    return (
        '<div class="pillar reveal ' + accent + '">\n'
        '<div class="pillar-head"><span class="pillar-num">' + num + '</span>'
        '<h3 class="pillar-title">' + title + '</h3></div>\n'
        '<div class="pillar-body">'
    )

def wrap_h4s(html):
    """Convert consecutive h4 + content runs into pillar cards."""
    # Split on h4 boundaries
    parts = H4_RE.split(html)
    # parts: [pre, title1, between1, title2, between2, ..., trailing]
    if len(parts) == 1:
        return html
    out = [parts[0]]
    for i in range(1, len(parts), 2):
        title = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""
        idx = (i - 1) // 2
        out.append(pillar_block(title, idx))
        out.append(body)
        out.append("</div>\n</div>\n")
    return "".join(out)

def upgrade(name):
    path = BLOG / name
    html = path.read_text(encoding="utf-8")
    if 'Immersive pass 2' in html:
        print("skip (already done):", name)
        return False

    html = wrap_h4s(html)

    # lede: first prose paragraph
    html = re.sub(r'(<div class="article-prose">\s*)<p>', r'\1<p class="lede reveal">', html, count=1)

    # inject extra CSS into the immersive design-system style block
    html = html.replace(
        "/* Scroll reveal: only hides content when JS has confirmed it can show it again */",
        EXTRA_CSS.strip() + "\n\n        /* Scroll reveal: only hides content when JS has confirmed it can show it again */",
        1,
    )

    path.write_text(html, encoding="utf-8")
    print("upgraded:", name)
    return True

n = 0
for name in ARTICLES:
    if upgrade(name):
        n += 1
print("done,", n, "files upgraded")