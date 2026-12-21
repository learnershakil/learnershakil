#!/usr/bin/env python3
"""Generate assets/city.svg from live GitHub data.
Most recently updated public repos glow yellow; building height grows with stars.
Run daily by .github/workflows/city.yml — no manual updates needed.
"""
import json, math, os, urllib.request

USER = "learnershakil"
INK, PANEL, CREAM, MUT = "#0d1512", "#14211b", "#f3ead8", "#9db3a6"
EM, AMBER = "#2fa36b", "#f2b705"
MONO = "'JetBrains Mono',Consolas,monospace"
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"

def fetch():
    url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated&type=owner"
    req = urllib.request.Request(url, headers={"User-Agent": "city-generator",
        **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.getenv("GITHUB_TOKEN") else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def main():
    try:
        repos = fetch()
    except Exception:
        local = os.path.join(os.path.dirname(__file__), "..", "..", "repos.json")
        d = json.load(open(local))
        repos = json.loads(d["result"]["content"][0]["text"])["items"]
        for r in repos:
            r.setdefault("stargazers_count", 0)
    total = len(repos)
    repos = [r for r in repos if not r.get("fork")]
    repos.sort(key=lambda r: r["updated_at"], reverse=True)
    recent = repos[:6]
    shown = repos[:44]
    city = ""
    n = len(shown)
    for i, r in enumerate(shown):
        x = 56 + i * (1088 / max(n, 1))
        w = max(14, 1088 / max(n, 1) - 7)
        h = 46 + int(150 * math.log1p(r.get("stargazers_count", 0)) / math.log1p(20)) + (60 if i < 6 else 0)
        h = min(h, 300)
        y = 408
        col = AMBER if i < 6 else [EM, "#256b47", "#1d4d33"][i % 3]
        op = 1.0 if i < 6 else 0.85
        delay = i * 0.16
        city += (f'<rect x="{x:.0f}" y="{y-h}" width="{w:.0f}" height="{h}" fill="{col}" opacity="{op}">'
                 f'<animate attributeName="height" values="{h};{h+26};{h}" keyTimes="0;0.5;1" dur="4.8s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{y-h};{y-h-26};{y-h}" keyTimes="0;0.5;1" dur="4.8s" begin="{delay:.2f}s" repeatCount="indefinite"/></rect>')
        city += f'<polygon points="{x:.0f},{y-h} {x+w/2:.0f},{y-h-10} {x+w:.0f},{y-h}" fill="{CREAM}" opacity=".3"/>'
        if i < 6:
            city += (f'<circle cx="{x+w/2:.0f}" cy="{y-h-24}" r="5" fill="{AMBER}">'
                     f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" begin="-{i*0.25}s" repeatCount="indefinite"/></circle>')
    labels = " · ".join(r["name"] for r in recent)
    # Auto-fit the RECENT line inside the card (x=48 to x=1152) so longer
    # repo names can never overflow the border: shrink the mono font first,
    # then ellipsize only as a last resort.
    recent_line = f"RECENT: {labels}"
    recent_size = 15.0
    while recent_size > 10 and len(recent_line) * recent_size * 0.60 > 1104:
        recent_size -= 0.5
    if len(recent_line) * recent_size * 0.60 > 1104:
        keep = int(1104 / (recent_size * 0.60)) - 1
        recent_line = recent_line[:keep].rstrip(" ·") + "…"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="480" viewBox="0 0 1200 480" role="img" aria-label="Contribution city — yellow buildings are the most recently updated repos">
<rect width="1200" height="480" rx="22" fill="{INK}"/>
<rect x="1.5" y="1.5" width="1197" height="477" rx="21" fill="none" stroke="{EM}" stroke-opacity=".45" stroke-width="2"/>
<text x="48" y="62" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{MUT}">CONTRIBUTION CITY · LIVE</text>
<text x="48" y="118" font-family="{SANS}" font-size="50" font-weight="800" fill="{CREAM}">{total} public repos.</text>
<text x="48" y="156" font-family="{SANS}" font-size="20" fill="{MUT}">Yellow = most recently updated · height = stars · refreshes daily</text>
{city}
<text x="48" y="448" font-family="{MONO}" font-size="{recent_size:g}" fill="{AMBER}">{recent_line}</text>
</svg>'''
    out = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "city.svg")
    open(out, "w").write(svg + "\n")
    print("city.svg:", len(repos), "repos, recent:", labels)

if __name__ == "__main__":
    main()
