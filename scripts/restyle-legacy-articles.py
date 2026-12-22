#!/usr/bin/env python3
"""One-shot restyle of older blog articles to the immersive design system.
Applies: font upgrade, design-system CSS, reveal JS, h4 gradient bars,
highlight-box/conclusion upgrades, brand reading-progress, title gradient
highlight + standfirst + calendar meta. Idempotent-ish; run once.
"""
import re, sys, pathlib

BLOG = pathlib.Path("/Users/manoj.satishkumar/Projects/personal/ManojSatishkumar.github.io/blog")

ARTICLES = {
    "software-engineer-versus-architect.html": ("Software Engineer vs <span class=\"title-hl\">Architect</span>", "What an Architect does differently &mdash; five differences that separate the roles."),
    "how-to-get-promoted-to-senior-software-engineer.html": ("8 Tips to Get Promoted to a <span class=\"title-hl\">Senior Software Engineer</span>", "Actionable strategies to accelerate your path to senior engineer."),
    "12-types-of-software-developers-in-office.html": ("12 Types of Software Developers <span class=\"title-hl\">in Office</span>", "A fun and insightful look at the different developer personalities you'll meet."),
    "professional-relationships-in-IT-The-key.html": ("Professional Relationships in IT &mdash; <span class=\"title-hl\">The Key</span>", "Why building strong professional relationships is crucial for your IT career."),
    "5-mistakes-you-should-avoid-as-a-manager-in-IT.html": ("5 Mistakes You Should Avoid as a <span class=\"title-hl\">Manager</span> in IT", "Common pitfalls that new and experienced managers make &mdash; and how to avoid them."),
    "5-reasons-you-should-avoid-a-job-change-in-IT.html": ("5 Reasons You Should <span class=\"title-hl\">Avoid a Job Change</span> in IT", "When and why staying put might be the smarter career move."),
    "5-ways-to-overcome-The-Low-Salary-Syndrome.html": ("5 Ways to Overcome The <span class=\"title-hl\">Low Salary Syndrome</span>", "Strategies to break free from comparing your salary and build a growth mindset."),
    "save-time-save-health-focus-and-do-it.html": ("Save Time. Save Health. <span class=\"title-hl\">Focus and Do It.</span>", "Productivity without the burnout: protecting your time and your health while still shipping."),
    "treating-technology-as-colleagues.html": ("Treating Technology as <span class=\"title-hl\">Colleagues</span>", "A new perspective on how we interact with tools and technologies."),
    "50-signs-your-co-worke-is-quitting-the-job.html": ("50 Signs Your Co-worker is <span class=\"title-hl\">Quitting the Job</span>", "Recognize the telltale signs when a colleague is about to move on."),
    "4-types-of-1-on-1-meetings.html": ("4 Types of 1-on-1 Meetings <span class=\"title-hl\">in Office</span>", "Understanding different types of 1-on-1 meetings and why they matter."),
    "should-frontend-devs-learn-UX.html": ("Should Frontend Developers <span class=\"title-hl\">Learn UX Design?</span>", "Exploring the intersection between frontend development and UX design."),
    "gain-business-trip-to-abroad-for-junior-engineers-in-India.html": ("Gain a Business Trip Abroad &mdash; For <span class=\"title-hl\">Junior Engineers</span> in India", "Tips for junior engineers to earn international business travel opportunities."),
}

DESIGN_CSS = """
    <style>
        /* ================= Immersive design system (matches latest articles) ================= */
        :root {
            --font-serif: 'Fraunces', Georgia, 'Times New Roman', serif;
            --font-mono: 'JetBrains Mono', 'SF Mono', Menlo, Consolas, monospace;
            --ink-strong: #0f172a;
            --c-sky: #0284c7;
            --c-violet: #7c3aed;
            --c-amber: #b45309;
            --c-rose: #e11d48;
            --c-emerald: #059669;
            --grad-brand: linear-gradient(90deg, #0ea5e9 0%, #8b5cf6 55%, #ec4899 100%);
        }

        html[data-theme="dark"] {
            --ink-strong: #f1f5f9;
            --c-sky: #38bdf8;
            --c-violet: #a78bfa;
            --c-amber: #fbbf24;
            --c-rose: #fb7185;
            --c-emerald: #34d399;
            --grad-brand: linear-gradient(90deg, #38bdf8 0%, #a78bfa 55%, #f472b6 100%);
        }

        .title-hl { background: var(--grad-brand); -webkit-background-clip: text; background-clip: text; color: transparent; }
        .standfirst { font-family: var(--font-serif); font-style: italic; font-weight: 500; font-size: 1.15rem; line-height: 1.6; color: var(--color-text-muted); margin: 0 0 18px; max-width: 46em; }

        .article-prose h4 { position: relative; padding-left: 0.9em; letter-spacing: -0.01em; }
        .article-prose h4::before { content: ""; position: absolute; left: 0; top: 0.28em; bottom: 0.28em; width: 4px; border-radius: 4px; background: var(--grad-brand); }

        .article-prose .highlight-box { border-left: 5px solid transparent; border-image: linear-gradient(180deg, #22d3ee, #8b5cf6, #ec4899) 1; background: linear-gradient(135deg, rgba(14, 165, 233, 0.06), rgba(139, 92, 246, 0.06)); font-family: var(--font-serif); font-style: italic; font-size: 1.12em; border-radius: 0 var(--radius-md) var(--radius-md) 0; }

        .article-prose .conclusion { position: relative; overflow: hidden; border: none; background: radial-gradient(circle at 15% 15%, rgba(34, 211, 238, 0.25), transparent 40%), radial-gradient(circle at 90% 90%, rgba(236, 72, 153, 0.25), transparent 45%), linear-gradient(135deg, #0b1224, #1e1b4b 60%, #0b1224); color: #f8fafc; box-shadow: 0 28px 60px rgba(15, 23, 42, 0.3); }
        .article-prose .conclusion p { margin-bottom: 0.9em; }
        .article-prose .conclusion p:last-child { margin-bottom: 0; }
        .article-prose .conclusion strong { color: #67e8f9; }

        .reading-progress { background: linear-gradient(90deg, #22d3ee, #8b5cf6, #ec4899); }

        /* Scroll reveal: only hides content when JS has confirmed it can show it again */
        .js-reveal .reveal { opacity: 0; transform: translateY(18px); transition: opacity 0.6s ease, transform 0.6s ease; }
        .js-reveal .reveal.in-view { opacity: 1; transform: none; }
        @media (prefers-reduced-motion: reduce) { .js-reveal .reveal { opacity: 1; transform: none; transition: none; } }
    </style>
    <script>
        if ("IntersectionObserver" in window) document.documentElement.classList.add("js-reveal");
    </script>
"""

REVEAL_JS = """
        if ('IntersectionObserver' in window) {
            var revealObserver = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (!entry.isIntersecting) return;
                    entry.target.classList.add('in-view');
                    revealObserver.unobserve(entry.target);
                });
            }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
            document.querySelectorAll('.reveal').forEach(function (el) { revealObserver.observe(el); });
        }
"""

def restyle(name, new_title, standfirst):
    path = BLOG / name
    html = path.read_text(encoding="utf-8")
    orig = html

    # 1. Fonts
    html = html.replace(
        "family=Poppins:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400;1,500;1,600&display=swap",
        "family=Poppins:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400;1,500;1,600&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500;1,9..144,600&family=JetBrains+Mono:wght@400;600;700&display=swap",
        1,
    )

    # 2. Design-system CSS + reveal bootstrap (insert before theme.js include)
    if 'Immersive design system (matches latest articles)' not in html:
        html = html.replace('<script src="/js/theme.js"></script>', DESIGN_CSS.strip() + '\n    <script src="/js/theme.js"></script>', 1)

    # 3. Title replacement + standfirst + calendar meta
    m = re.search(r'<h1 class="article-title">.*?</h1>', html, re.S)
    if m:
        html = html.replace(m.group(0), '<h1 class="article-title">' + new_title + '</h1>', 1)
    # insert standfirst after the h1 close tag (first occurrence)
    html = re.sub(
        r'(<h1 class="article-title">.*?</h1>)',
        r'\1\n                        <p class="standfirst">' + standfirst + '</p>',
        html, count=1, flags=re.S,
    )
    # calendar meta item after the clock meta item (first occurrence)
    html = re.sub(
        r'(<div class="article-meta-item">\s*<i class="fas fa-clock"></i>\s*<span>[^<]*</span>\s*</div>)',
        r'\1\n                            <div class="article-meta-item"><i class="fas fa-calendar"></i><span>Jan 2024</span></div>',
        html, count=1,
    )

    # 4. Reveal JS appended before contextmenu handler
    if 'revealObserver' not in html:
        html = html.replace(
            "document.addEventListener('contextmenu', e => e.preventDefault());",
            "document.addEventListener('contextmenu', e => e.preventDefault());\n" + REVEAL_JS,
            1,
        )

    if html != orig:
        path.write_text(html, encoding="utf-8")
        return True
    return False

changed = 0
for name, (title, sf) in ARTICLES.items():
    if restyle(name, title, sf):
        changed += 1
        print("restyled:", name)
    else:
        print("UNCHANGED:", name)
print("done,", changed, "files changed")