import json, os, urllib.request
from datetime import date
from html import escape

USER = "OgheneDev"

def api(path):
    h = {"User-Agent": USER, "Accept": "application/vnd.github+json"}
    if os.getenv("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/" + path, headers=h), timeout=30) as r:
        return json.load(r)

def stats():
    u = api(f"users/{USER}")
    stars, page = 0, 1
    while True:
        repos = api(f"users/{USER}/repos?per_page=100&page={page}")
        stars += sum(r["stargazers_count"] for r in repos)
        if len(repos) < 100: break
        page += 1
    commits = api(f"search/commits?q=author:{USER}&per_page=1")["total_count"]
    return u["public_repos"], stars, commits, u["followers"]

def art():
    if os.path.exists("photo.png"):
        from PIL import Image, ImageOps
        img = ImageOps.autocontrast(ImageOps.fit(Image.open("photo.png").convert("L"), (400, 500)))
        img = img.resize((40, 25))
        ramp = " .:-=+*#%@"
        return ["".join(ramp[img.getpixel((x, y)) * 9 // 255] for x in range(40)) for y in range(25)]
    # Monogram until photo.png is added
    E = ["#######","##     ","##     ","###### ","##     ","##     ","#######"]
    O = [" ##### ","##   ##","##   ##","##   ##","##   ##","##   ##"," ##### "]
    rows = ["".join(c * 2 for c in e + "  " + o) for e, o in zip(E, O)]
    return [""] * 5 + [r.center(40) for r in rows for _ in range(2)]

def uptime(born=date(2004, 9, 19)):
    t = date.today()
    months = (t.year - born.year) * 12 + t.month - born.month - (t.day < born.day)
    y, m = divmod(born.month - 1 + months, 12)
    days = (t - date(born.year + y, m + 1, born.day)).days
    return f"{months // 12} years, {months % 12} months, {days} days"

def build():
    repos, stars, commits, followers = (0, 0, 0, 0) if os.getenv("OFFLINE") else stats()
    rows = [
        "emmanuel@oghene",
        ("OS", "Windows 11, Android 17"),
        ("IDE", "VS Code"),
        ("Uptime", uptime()),
        ("Role", "Fullstack Developer"),
        ("Location", "Lagos, Nigeria"),
        ("Status", "Open to remote work"),
        None,
        ("Languages.Code", "TypeScript, JavaScript"),
        ("Languages.Real", "English"),
        ("Backend", "Node.js, NestJS, Express"),
        ("Frontend", "Next.js, React, Tailwind"),
        ("Data", "PostgreSQL, MongoDB, Redis"),
        ("Tools", "Git, Sentry, Stripe"),
        None,
        ("Hobbies.Chill", "Old movies, music"),
        ("Hobbies.Building", "Things that help me IRL"),
        "- Contact",
        ("Email", "contact@emmanueloghene.com"),
        ("Web", "emmanueloghene.com"),
        ("LinkedIn", "emmanuel-oghene-0242182ab"),
        "- GitHub Stats",
        ("Public repos", "--" if os.getenv("OFFLINE") else f"{repos:,}"),
        ("Stars", "--" if os.getenv("OFFLINE") else f"{stars:,}"),
        ("Commits", "--" if os.getenv("OFFLINE") else f"{commits:,}"),
        ("Followers", "--" if os.getenv("OFFLINE") else f"{followers:,}"),
    ]
    W = 56
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="670" font-family="Consolas,Menlo,monospace" font-size="15" fill="#c9d1d9">',
           '<rect width="1000" height="670" rx="12" fill="#161b22"/>']
    def text(x, y, s):
        out.append(f'<text x="{x}" y="{y}" xml:space="preserve">{s}</text>')
    for i, line in enumerate(art()):
        text(20, 100 + i * 19, escape(line))
    for i, row in enumerate(rows):
        y = 35 + i * 23
        if row is None:
            text(410, y, ".")
        elif isinstance(row, str):
            text(410, y, escape(row + " " + "—" * (W - len(row) - 1)))
        else:
            k, v = row
            dots = "." * max(2, W - len(k) - len(v) - 5)
            text(410, y, f'. <tspan fill="#ffa657">{k}</tspan>: {dots} <tspan fill="#a5d6ff">{escape(v)}</tspan>')
    out.append("</svg>")
    open("card.svg", "w").write("\n".join(out))

build()
