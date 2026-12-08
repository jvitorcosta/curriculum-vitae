from pathlib import Path

from cv.site import build_site

ROOT = Path(__file__).parents[1]
PROFILE = {"name": "Vitor Pinheiro", "email": "you@example.com", "phone": "+00 00 00000-0000",
           "location": "Manaus, Brazil (UTC-4, remote)",
           "links": {"linkedin": "linkedin.com/in/jvpro", "github": "github.com/jvitorcosta"}}


def test_old_project_pages_redirect_to_the_blog(tmp_path):
    build_site(ROOT, PROFILE, tmp_path)
    assert not (tmp_path / "index.html").exists()
    for old, new in [("car-cyberdeck", "car-cyberdeck"), ("cardeck", "car-cyberdeck"),
                     ("solvedor", "solvedor"), ("resume-as-code", "resume-as-code")]:
        page = (tmp_path / "projects" / f"{old}.html").read_text(encoding="utf-8")
        assert f'<meta http-equiv="refresh" content="0; url=../blog/{new}.html">' in page
        assert f'<link rel="canonical" href="https://jvitorcosta.github.io/blog/{new}.html">' in page
    assert not (tmp_path / "projects" / "images").exists()


def test_never_publishes_the_phone_number_or_a_resume_file(tmp_path):
    build_site(ROOT, PROFILE, tmp_path)
    for f in tmp_path.rglob("*.html"):
        assert PROFILE["phone"] not in f.read_text(encoding="utf-8")
    assert not list(tmp_path.rglob("*.pdf")) and not list(tmp_path.rglob("*.docx"))


def test_seo_files(tmp_path):
    build_site(ROOT, PROFILE, tmp_path)
    sitemap = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    assert "<loc>https://jvitorcosta.github.io/</loc>" in sitemap
    assert "projects/" not in sitemap  # the old pages only redirect
    robots = (tmp_path / "robots.txt").read_text(encoding="utf-8")
    assert "Sitemap: https://jvitorcosta.github.io/sitemap.xml" in robots
    assert "Sitemap: https://jvitorcosta.github.io/sitemap-blog.xml" in robots  # the blog's, written by the site repo
    assert (tmp_path / ".nojekyll").exists()
    assert (tmp_path / "favicon.svg").exists() and (tmp_path / "og-image.png").exists()


def test_description_is_search_friendly():
    from cv.site import DESCRIPTION
    assert len(DESCRIPTION) <= 160
    assert "UTC-4" in DESCRIPTION and "remote" in DESCRIPTION


def test_assets_are_versioned_and_ignore_line_endings(tmp_path):
    # This site is built on Windows (CRLF checkout), the homepage on GitHub (LF):
    # both must give the same ?v= for the same file, matching homepage.markup.content_version.
    import hashlib
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "site.css").write_bytes(b"a {}\r\nb {}\r\n")
    (tmp_path / "assets" / "site.js").write_text("var x;", encoding="utf-8")
    build_site(ROOT, PROFILE, tmp_path)
    page = (tmp_path / "privacy.html").read_text(encoding="utf-8")
    css, js = (hashlib.sha256(b).hexdigest()[:8] for b in (b"a {}\nb {}\n", b"var x;"))
    assert f'href="assets/site.css?v={css}"' in page and f'src="assets/site.js?v={js}"' in page


def test_exports_public_jobs_json(tmp_path):
    import json
    build_site(ROOT, PROFILE, tmp_path)
    raw = (tmp_path / "data" / "jobs.json").read_text(encoding="utf-8")
    assert raw.endswith("\n")
    jobs = json.loads(raw)
    assert jobs and all(set(j) == {"title", "company", "start", "end"} for j in jobs)
    assert "phone" not in raw and "email" not in raw and "00000-0000" not in raw
    assert all(len(j["start"].split()) == 2 for j in jobs)  # "Feb 2026"


def test_exports_experience_json_from_the_public_resume(tmp_path):
    import json
    build_site(ROOT, PROFILE, tmp_path)
    jobs = json.loads((tmp_path / "data" / "jobs.json").read_text(encoding="utf-8"))
    raw = (tmp_path / "data" / "experience.json").read_text(encoding="utf-8")
    assert raw.endswith("\n")
    experience = json.loads(raw)
    resume = (ROOT / "resume" / "resume.md").read_text(encoding="utf-8")
    # Every company on the site has its bullets, and every bullet is the resume's own text.
    assert {j["company"] for j in jobs} <= set(experience)
    for groups in experience.values():
        assert groups and all(set(g) == {"heading", "items"} and g["items"] for g in groups)
        assert all(item in resume for g in groups for item in g["items"])
    assert "phone" not in raw and "00000-0000" not in raw


def test_experience_groups_follow_the_bold_headings():
    from cv.site import _experience
    roles = _experience(ROOT)
    assert [g["heading"] for g in roles["Nubank"]][0] == "AI and LLM systems"
    assert [g["heading"] for g in roles["Qubika"]] == [""]  # no groups in the resume: one plain list


def test_privacy_page_for_the_google_oauth_app(tmp_path):
    # The consent screen of my personal Google OAuth app links to /privacy.html.
    build_site(ROOT, PROFILE, tmp_path)
    page = (tmp_path / "privacy.html").read_text(encoding="utf-8")
    assert "<h1>Privacy</h1>" in page and "gws-cli" in page
    assert '<link rel="canonical" href="https://jvitorcosta.github.io/privacy.html">' in page
    assert "https://jvitorcosta.github.io/privacy.html" in (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    assert "mailto:you@example.com" in page


def test_privacy_page_links_resolve_from_the_site_root(tmp_path):
    # It sits next to index.html, not in projects/, so no "../" links.
    build_site(ROOT, PROFILE, tmp_path)
    page = (tmp_path / "privacy.html").read_text(encoding="utf-8")
    assert 'href="assets/site.css"' in page and 'src="assets/site.js"' in page
    assert '<a href="index.html">&larr; Vitor</a>' in page
    assert "../" not in page


def test_og_image_page_escapes_the_intro_and_uses_the_site_avatar(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("og_image", ROOT / "tools" / "og_image.py")
    og = importlib.util.module_from_spec(spec); spec.loader.exec_module(og)
    page = og.og_html(tmp_path, "Engineer <from> Manaus")
    assert "Engineer &lt;from&gt; Manaus" in page
    assert f"{tmp_path.resolve().as_uri()}/assets/avatar.png" in page
    assert "<p>Software engineer<br>Manaus, Brazil.</p>" in og.og_html(tmp_path, "Software engineer · Manaus, Brazil.")
