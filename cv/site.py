"""Write this repo's files of the public website (jvitorcosta.github.io): job data from main/ and
the resume, the privacy page, the sitemap and the redirects from the old project pages. The project
write-ups live in the site repo, as blog posts.

Only public-safe data goes in: name, email, job titles, dates and the public resume's bullets.
Never the phone number or anything from private/ beyond those profile fields.
"""

import hashlib
import html
import json
import shutil
from pathlib import Path

import markdown
import yaml

from cv.build import split_front_matter
from cv.profile import public_profile

SITE_URL = "https://jvitorcosta.github.io"
ASSETS = Path(__file__).parent / "site_assets"
# Old project page -> its blog post, so links shared before the move (or a rename) keep working.
REDIRECTS = {"car-cyberdeck": "car-cyberdeck", "cardeck": "car-cyberdeck", "solvedor": "solvedor",
             "resume-as-code": "resume-as-code"}
DESCRIPTION = "Vitor Pinheiro, AI/ML engineer in Brazil (UTC-4): ML and LLM systems for fintech. Open to remote roles."
# key, English name, Portuguese name: the same labels as the homepage (homepage/render.py).
PALETTES = (("night", "Mandarin", "Mandarim"), ("nu", "Purpura", "Púrpura"))
# Applies a remembered palette before the stylesheet paints, so it never flashes. Same rule as the
# homepage's EARLY_PALETTE and site.js, which does the rest once it loads.
EARLY_PALETTE = ('try{var p=localStorage.getItem("palette");'
                 f'if(/^({"|".join(k for k, *_ in PALETTES)})$/.test(p)){{'
                 'var h=document.documentElement;h.className="pal-"+p;'
                 'h.setAttribute("data-pal",p)}}catch(e){}')
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# Markdown for privacy.html: the privacy link on the consent screen of my personal Google OAuth app.
PRIVACY = """\
This page covers **gws-cli**, a small Google OAuth app I use only on my own computer, with my own
Google account. It is not offered to anyone else.

- **What it accesses:** files it creates itself in my Google Drive (backups of my own documents)
  and my own Google Sheets.
- **What it stores:** its sign-in token stays on my computer, encrypted. Nothing is sent anywhere
  except Google's own APIs.
- **What it shares:** nothing. No data is collected, sold or shared with anyone.

This website itself has no cookies, analytics or tracking.
"""


def _aria(en: str, pt: str) -> str:
    return f'aria-label="{en}" data-aria-en="{en}" data-aria-pt="{pt}"'


def _header(up: str) -> str:
    dots = "".join(f'<button type="button" data-palette="{key}" {_aria(en, pt)}></button>\n'
                   for key, en, pt in PALETTES)
    return (f'<header class="top">\n<a href="{up}index.html">&larr; Vitor</a>\n'
            f'<span class="palettes" role="group" {_aria("Colours", "Cores")}>\n{dots}</span>\n</header>')


def _asset_href(out: Path, name: str) -> str:
    """Link to the site's assets/<name>, versioned by its content when it is there to hash.
    Line endings are normalized first, the same as the homepage's content_version(), so a
    Windows (CRLF) checkout gives the same version as the LF one GitHub builds from."""
    asset = out / "assets" / name
    if not asset.is_file():
        return f"assets/{name}"
    data = asset.read_bytes().replace(b"\r\n", b"\n")
    return f"assets/{name}?v={hashlib.sha256(data).hexdigest()[:8]}"


def _page(title: str, description: str, path: str, body: str, css_href: str, js_href: str) -> str:
    """A page at the site root."""
    url = f"{SITE_URL}/{path}"
    return f"""<!doctype html>
<html lang="en" class="pal-nu">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE_URL}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<script>{EARLY_PALETTE}</script>
<link rel="stylesheet" href="{css_href}">
</head>
<body>
{_header("")}
<main>
{body}
</main>
<script src="{js_href}" defer></script>
</body>
</html>
"""


def _date(value) -> str:
    text = str(value)
    if len(text) >= 7 and text[4] == "-":
        return f"{MONTHS[int(text[5:7]) - 1]} {text[:4]}"
    return text


def _jobs(root: Path) -> list[dict]:
    jobs = []
    for f in (root / "main" / "experience").glob("*.md"):
        front, _ = split_front_matter(f.read_text(encoding="utf-8"))
        title = (front.get("titles") or [front.get("title", "")])[0]
        jobs.append({"company": front["company"], "title": title,
                     "start": str(front["start"]), "end": str(front["end"])})
    return sorted(jobs, key=lambda j: j["start"], reverse=True)


def _experience(root: Path) -> dict[str, list[dict]]:
    """The public resume's EXPERIENCE bullets by company, for the site's expandable roles.

    Reads resume/resume.md, so the site shows the same words as the PDF: a "### Company · Title" line
    starts a role, a bold line on its own ("**Data platform**") starts a group, a "- " line is a bullet.
    Roles without groups get one group with an empty heading. Dates and titles stay in jobs.json."""
    resume = root / "resume" / "resume.md"
    if not resume.exists():
        return {}
    text = resume.read_text(encoding="utf-8")
    _, body = split_front_matter(text)
    section = body.split("## EXPERIENCE", 1)[-1].split("\n## ", 1)[0]
    roles: dict[str, list[dict]] = {}
    group = None
    for line in section.splitlines():
        line = line.rstrip()
        if line.startswith("### "):
            company = line[4:].split(" · ", 1)[0].strip()
            roles[company] = []
            group = None
        elif not roles:
            continue
        elif line.startswith("**") and line.endswith("**") and line.count("**") == 2:
            group = {"heading": line[2:-2].strip(), "items": []}
            roles[company].append(group)
        elif line.startswith("- "):
            if group is None:
                group = {"heading": "", "items": []}
                roles[company].append(group)
            group["items"].append(line[2:].strip())
        elif line.startswith("  ") and group and group["items"]:
            group["items"][-1] += " " + line.strip()  # a wrapped bullet
    return {c: g for c, g in roles.items() if g}


def build_site(root: Path, profile: dict, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    (out / "projects").mkdir(exist_ok=True)
    written: list[Path] = []

    for old, new in REDIRECTS.items():
        target = f"{SITE_URL}/blog/{new}.html"
        path = out / "projects" / f"{old}.html"
        path.write_text(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta http-equiv="refresh" content="0; url=../blog/{new}.html">\n'
            f'<link rel="canonical" href="{target}">\n'
            f'<title>Moved</title>\n</head>\n<body><p>Moved to <a href="../blog/{new}.html">{new}</a>.</p></body>\n</html>\n',
            encoding="utf-8")
        written.append(path)

    data = out / "data"
    data.mkdir(exist_ok=True)
    jobs_json = data / "jobs.json"
    public_jobs = [{"title": j["title"], "company": j["company"], "start": _date(j["start"]), "end": _date(j["end"])}
                   for j in _jobs(root)]
    jobs_json.write_text(json.dumps(public_jobs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written.append(jobs_json)
    experience_json = data / "experience.json"
    experience_json.write_text(json.dumps(_experience(root), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written.append(experience_json)

    privacy = out / "privacy.html"
    email = html.escape(profile.get("email", ""))
    body = (f'<div class="box">\n<article>\n<h1>Privacy</h1>\n{markdown.markdown(PRIVACY)}\n'
            f'<p class="meta">Questions: <a href="mailto:{email}">{email}</a></p>\n</article>\n</div>')
    privacy.write_text(_page(f"Privacy | {profile['name']}", "Privacy policy for my personal Google OAuth app.",
                             "privacy.html", body, _asset_href(out, "site.css"),
                             _asset_href(out, "site.js")), encoding="utf-8")
    written.append(privacy)

    urls = [f"{SITE_URL}/", f"{SITE_URL}/privacy.html",
            f"{SITE_URL}/site-privacy.html"]  # site-privacy.html is the site repo's own page (Ask Vitor)
    sitemap = out / "sitemap.xml"
    sitemap.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                       + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    robots = out / "robots.txt"
    # sitemap-blog.xml is written by the site's own generator (jvitorcosta.github.io, the blog).
    robots.write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
                      f"Sitemap: {SITE_URL}/sitemap-blog.xml\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    for asset in ("favicon.svg", "og-image.png"):
        shutil.copy(ASSETS / asset, out / asset)
        written.append(out / asset)
    written += [sitemap, robots]
    return written


def load_public_profile(root: Path) -> dict:
    return public_profile(root)
