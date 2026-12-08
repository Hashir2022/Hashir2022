#!/usr/bin/env python3
"""Generates assets/profile.svg (one single-image GitHub profile README).

Live data (repos, stars, followers, languages, contributions) comes from the
GitHub API. Everything else is static text kept in the CONFIG section below.
Uses only the Python standard library.
"""
import json, os, sys, urllib.request, datetime, collections
from xml.sax.saxutils import escape as esc

# ----------------------------- CONFIG ---------------------------------
USER = os.environ.get("GH_USER", "Hashir2022")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT", "assets/profile.svg")

NAME = "Engr. Hashir Ahmed Buriro"
ROLE = "Software Engineer  |  PEC Registered Engineer"
TAGLINE = "building practical AI-powered applications"
INFO = [
    ("EDUCATION", ["BE Software Engineering", "KIET University, 2025"]),
    ("LOCATION", ["Karachi, Pakistan"]),
    ("REGISTRATION", ["PEC Registered Engineer"]),
    ("FOCUS AREAS", ["Generative AI / Agentic AI", "Machine Learning", "Data Analytics / Automation"]),
]
PROJECTS = [
    ("SynthFocus", "AI-powered startup validation platform"),
    ("Supply Chain Management System with AI Chatbot", "Final year project"),
    ("Student Performance Prediction", "Machine learning"),
    ("Sales Performance BI Dashboard", "Business intelligence with Power BI"),
    ("School Management System", "Networking project"),
]
STACK = [
    ("LANGUAGES", ["Python", "PHP", "JavaScript", "C#"]),
    ("AI / ML", ["Scikit-learn", "Pandas", "NumPy"]),
    ("DATA ANALYTICS", ["Power BI", "Tableau", "SQL", "Matplotlib"]),
    ("WEB", ["HTML", "CSS", "JavaScript", "Django", "FastAPI"]),
    ("DATABASE", ["MySQL"]),
    ("TESTING", ["Manual Testing", "Selenium", "Playwright"]),
    ("TOOLS", ["Git", "GitHub", "Jupyter Notebook", "XAMPP"]),
]
LANG_COLORS = ["#58a6ff", "#bc8cff", "#3fb950", "#f0883e", "#ff7b72", "#d2a8ff", "#79c0ff", "#8b949e"]
# ----------------------------------------------------------------------

def api(url, data=None):
    req = urllib.request.Request(url, data=data)
    req.add_header("User-Agent", "profile-svg-generator")
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch():
    d = {"repos": None, "stars": None, "followers": None, "langs": [], "weeks": [], "total": None, "period": ""}
    try:
        u = api(f"https://api.github.com/users/{USER}")
        d["repos"], d["followers"] = u["public_repos"], u["followers"]
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
        d["stars"] = sum(r["stargazers_count"] for r in repos)
        c = collections.Counter(r["language"] for r in repos if r["language"] and not r["fork"])
        d["langs"] = c.most_common(6)
    except Exception as e:
        print("REST failed:", e, file=sys.stderr)
    # contributions: GraphQL (needs token), else public events fallback
    try:
        if not TOKEN:
            raise RuntimeError("no token")
        q = {"query": "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}", "variables": {"u": USER}}
        r = api("https://api.github.com/graphql", json.dumps(q).encode())
        cal = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        d["weeks"] = [sum(x["contributionCount"] for x in w["contributionDays"]) for w in cal["weeks"]]
        d["total"], d["period"] = cal["totalContributions"], "contributions in the last year"
    except Exception as e:
        try:
            ev = api(f"https://api.github.com/users/{USER}/events/public?per_page=100")
            today = datetime.date.today()
            buckets = [0] * 13
            for x in ev:
                age = (today - datetime.datetime.strptime(x["created_at"][:10], "%Y-%m-%d").date()).days // 7
                if 0 <= age < 13:
                    buckets[12 - age] += 1
            d["weeks"], d["total"], d["period"] = buckets, sum(buckets), "public events, last 13 weeks"
        except Exception as e2:
            print("events failed:", e2, file=sys.stderr)
    return d

def chips(x, y, items, maxw=440):
    out, cx, cy = [], x, y
    for t in items:
        w = int(len(t) * 7.3 + 24)
        if cx + w > x + maxw:
            cx, cy = x, cy + 32
        out.append(f'<rect class="chip" x="{cx}" y="{cy}" width="{w}" height="26" rx="13"/>'
                   f'<text class="chipt" x="{cx + w/2:.1f}" y="{cy+17}" text-anchor="middle">{esc(t)}</text>')
        cx += w + 8
    return "".join(out)

def build(d):
    W, H = 1000, 1090
    p = []
    A = p.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(NAME)} - {esc(ROLE)}">')
    A(f'<title>{esc(NAME)} - GitHub profile</title>')
    A('''<defs>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#58a6ff"/><stop offset="1" stop-color="#bc8cff"/></linearGradient>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#010409"/></linearGradient>
<linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#1f6feb"/><stop offset="1" stop-color="#bc8cff"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#21262d" stroke-width="1" opacity="0.5"/></pattern>
</defs>
<style>
text{font-family:'Segoe UI',-apple-system,'Helvetica Neue',Arial,sans-serif}
.mono{font-family:'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace}
.label{font-size:11px;letter-spacing:2px;fill:#7d8590;font-weight:600}
.value{font-size:15px;fill:#e6edf3;font-weight:500}
.dim{fill:#8b949e}
.h{font-size:12px;letter-spacing:3px;fill:#58a6ff;font-weight:700}
.chip{fill:#161b22;stroke:#30363d;stroke-width:1}
.chipt{font-size:13px;fill:#c9d1d9}
.tile{fill:#0d1117;stroke:#30363d;stroke-width:1}
.big{font-size:26px;font-weight:700;fill:#f0f6fc}
.pulse{animation:pulse 2.4s ease-in-out infinite}
.blink{animation:blink 1.1s steps(1) infinite}
.scan{animation:scan 8s linear infinite}
.grow{transform-box:fill-box;transform-origin:bottom;animation:grow 1.2s ease-out both}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes blink{0%,50%{opacity:1}50.01%,100%{opacity:0}}
@keyframes scan{0%{transform:translateY(0);opacity:0}10%{opacity:.5}90%{opacity:.5}100%{transform:translateY(1020px);opacity:0}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
</style>''')
    A(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#bg)" stroke="url(#accent)" stroke-width="1.5"/>')
    A(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#grid)"/>')
    A('<rect class="scan" x="20" y="30" width="960" height="2" fill="#58a6ff"/>')
    # window bar
    A('<circle cx="34" cy="34" r="6" fill="#ff5f56"/><circle cx="56" cy="34" r="6" fill="#ffbd2e"/><circle cx="78" cy="34" r="6" fill="#27c93f"/>')
    A(f'<text class="mono" x="104" y="39" font-size="13" fill="#7d8590">{esc(USER.lower())}@karachi:~/profile</text>')
    A('<circle class="pulse" cx="948" cy="34" r="5" fill="#3fb950"/><text class="mono" x="934" y="39" font-size="12" fill="#7d8590" text-anchor="end">open to opportunities</text>')
    # ID card
    A('<circle cx="130" cy="150" r="64" fill="#0d1117" stroke="url(#accent)" stroke-width="3"/><circle cx="130" cy="150" r="54" fill="#161b22"/>')
    A('<text x="130" y="163" font-size="40" font-weight="700" fill="url(#accent)" text-anchor="middle">HB</text>')
    A(f'<text x="236" y="125" font-size="38" font-weight="700" fill="#f0f6fc">{esc(NAME)}</text>')
    A(f'<text x="236" y="158" font-size="19" fill="#58a6ff" font-weight="600">{esc(ROLE)}</text>')
    A(f'<text class="mono" x="236" y="192" font-size="15" fill="#8b949e">&gt; {esc(TAGLINE)}<tspan class="blink" fill="#58a6ff">_</tspan></text>')
    A('<line x1="40" y1="236" x2="960" y2="236" stroke="#21262d"/>')
    xs = [48, 300, 520, 720]
    for (lab, lines), x in zip(INFO, xs):
        A(f'<text class="label" x="{x}" y="268">{lab}</text>')
        for i, ln in enumerate(lines):
            A(f'<text class="value{" dim" if i and lab=="EDUCATION" else ""}" x="{x}" y="{292+i*22}">{esc(ln)}</text>')
    A('<line x1="40" y1="370" x2="960" y2="370" stroke="#21262d"/>')
    # projects
    A('<text class="h" x="48" y="402">FEATURED PROJECTS</text>')
    for i, (n, ds) in enumerate(PROJECTS):
        y = 430 + i * 62
        A(f'<rect x="48" y="{y}" width="3" height="42" rx="1.5" fill="url(#accent)"/>')
        A(f'<text x="64" y="{y+18}" font-size="15" font-weight="600" fill="#e6edf3">{esc(n)}</text>')
        A(f'<text x="64" y="{y+38}" font-size="13" fill="#8b949e">{esc(ds)}</text>')
    # stack
    A('<text class="h" x="520" y="402">TECHNICAL SKILLS</text>')
    for i, (lab, items) in enumerate(STACK):
        y = 418 + i * 46
        A(f'<text class="label" x="520" y="{y+8}">{lab}</text>')
        A(chips(520, y + 14, items))
    A('<line x1="40" y1="750" x2="960" y2="750" stroke="#21262d"/>')
    # stats
    A('<text class="h" x="48" y="782">GITHUB ACTIVITY</text>')
    tiles = [("Repositories", d["repos"]), ("Stars earned", d["stars"]), ("Followers", d["followers"]), ("Contributions", d["total"])]
    for i, (lab, val) in enumerate(tiles):
        x, y = 48 + (i % 2) * 226, 800 + (i // 2) * 76
        A(f'<rect class="tile" x="{x}" y="{y}" width="210" height="64" rx="10"/>')
        A(f'<text class="big" x="{x+16}" y="{y+34}">{"-" if val is None else val}</text>')
        A(f'<text class="label" x="{x+16}" y="{y+52}">{lab.upper()}</text>')
    # languages
    A('<text class="label" x="48" y="974">MOST USED LANGUAGES (BY REPOSITORY)</text>')
    langs = d["langs"]
    if langs:
        tot = sum(n for _, n in langs)
        x = 48
        for i, (l, n) in enumerate(langs):
            w = max(4, 436 * n / tot)
            A(f'<rect x="{x:.1f}" y="986" width="{w:.1f}" height="10" rx="3" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
            x += w
        lx, ly = 48, 1022
        for i, (l, n) in enumerate(langs):
            A(f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/><text x="{lx+16}" y="{ly}" font-size="12" fill="#c9d1d9">{esc(l)} {100*n/tot:.0f}%</text>')
            lx += 16 + len(l) * 7 + 44
            if lx > 440 and i < len(langs) - 1:
                lx, ly = 48, ly + 20
    # contribution graph
    A('<text class="label" x="520" y="788">CONTRIBUTION GRAPH</text>')
    wk = d["weeks"]
    gx, gy, gw, gh = 520, 806, 440, 190
    A(f'<rect class="tile" x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="10"/>')
    if wk and max(wk) > 0:
        n, mx = len(wk), max(wk)
        slot = (gw - 32) / n
        bw = max(2, slot - 2)
        for i, v in enumerate(wk):
            h = max(2, (gh - 60) * v / mx) if v else 2
            A(f'<rect class="grow" style="animation-delay:{i*0.02:.2f}s" x="{gx+16+i*slot:.1f}" y="{gy+gh-30-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{"url(#bar)" if v else "#21262d"}"/>')
        A(f'<text class="mono" x="{gx+16}" y="{gy+gh-10}" font-size="11" fill="#7d8590">{esc(d["period"])}</text>')
        A(f'<text class="mono" x="{gx+gw-16}" y="{gy+gh-10}" font-size="11" fill="#7d8590" text-anchor="end">peak {mx}</text>')
    else:
        A(f'<text class="mono" x="{gx+gw/2}" y="{gy+gh/2}" font-size="12" fill="#7d8590" text-anchor="middle">no recent activity data</text>')
    A(f'<text class="mono" x="{W-48}" y="{H-20}" font-size="12" fill="#484f58" text-anchor="end">github.com/{esc(USER)}  |  updated {datetime.date.today().isoformat()}</text>')
    A('</svg>')
    return "\n".join(p)

if __name__ == "__main__":
    data = fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(data))
    print("wrote", OUT, {k: v for k, v in data.items() if k != "weeks"})
