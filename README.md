# Vitor Pinheiro · AI/ML Software Engineer

**[📄 Resume (PDF)](resume/Vitor_Pinheiro_Resume.pdf)** · [Word version](resume/Vitor_Pinheiro_Resume.docx) · [Read it here](resume/resume.md) · [LinkedIn](https://www.linkedin.com/in/jvpro/) · [GitHub](https://github.com/jvitorcosta)

I'm an AI/ML engineer from Manaus, Brazil, with 5 years building production ML and LLM systems, mostly in fintech: lending at Nubank, fraud detection for Coastal Community Bank through Qubika, and demand forecasting for Comgás at EloGroup.

### A few things I've built

- **Fraud model for Coastal Community Bank (Qubika).** A LightGBM model that cut transaction-monitoring alerts by 99.2% and raised analyst-facing precision from 1.29% to 76.4% on a 24-month backtest, plus a SHAP + LLM layer that explains every alert in plain language.
- **Support agent at Nubank.** A LangGraph assistant over our framework's code, docs and Slack history that resolves 80% of support tickets on its own (10 → 2 a week).
- **Gas demand forecasting (EloGroup).** Time-series work behind an ensemble forecast that helped Comgás avoid roughly R$200M in contractual fines in three months.
- **[Car Cyberdeck](https://github.com/jvitorcosta/car-cyberdeck).** A side project: ESP32 firmware and a Garmin watch app for my car, with live engine gauges over Bluetooth OBD-II, LED lights I control from the watch, and my Spotify music shown as a Pokémon battle.

The full record, with every project and the numbers behind it, is in [`main/`](main/).

---

## How this repo works

This is my resume kept as code, in public on purpose: an example of a developer managing their own career record the way they'd manage any other project. Markdown is the source; PDF and DOCX are what gets sent.

- `main/` is the full record of experience, projects and skills, each accomplishment with its facts and the approved ways to phrase it. Every tailored resume is drawn from it, so each claim traces back to one place.
- `resume/` is the general resume above, built with `uv run python tools/build_public_resume.py`.
- `cv/site.py` feeds [my site](https://jvitorcosta.github.io) with my job history; the project write-ups are its blog posts.
- `cv/` is a small Python CLI (uv, pandoc, Typst) that scaffolds applications, tracks their status and exports ATS-friendly PDF/DOCX.
- `examples/sample-application/` is a made-up application ("Example Labs") showing what one looks like end to end.
- `tools/leak_scan.py` runs before every commit and reports `file:line` for anything private that slipped into a file about to be committed, PDF and DOCX included.

The personal half (contact details, the applications themselves, the tracker, answers to application forms, internal notes) lives in `private/`, a separate private repo nested in this folder and ignored here. Without it, everything falls back to `profile.example.yaml` and `claims-banned.example.toml`, so a fresh clone still tests and builds the sample application. The other commands that use personal data stop with an error when `private/` is missing, so they never answer from example values by accident; `mkdir private` to try them.

Tailoring is done with Claude Code following the rules in [`CLAUDE.md`](CLAUDE.md): reword and reorder freely, but never add a metric, tool or date that isn't in `main/`.

### Try it

```bash
git clone https://github.com/jvitorcosta/curriculum-vitae && cd curriculum-vitae
uv run pytest -q
uv run cv build examples/sample-application
```

### Commands

Run with `uv run cv <command>` from the repo root.

| Command | What it does |
|---|---|
| `cv new "<company>" "<role>" [--date YYYY-MM-DD] [--channel linkedin] [--url URL]` | Create `private/applications/<date>-<company>-<role>/` |
| `cv status <folder> <status> [--date] [--note]` | Record a status change (draft, applied, screening, interview, offer, rejected, withdrawn, ghosted) |
| `cv build <folder>` | Export resume and cover letter to `out/` as PDF and DOCX |
| `cv tracker` | Regenerate `private/tracker.md` |
| `cv pay clt\|pj\|usd <amount> [--benefits N] [--export]` | Convert an offer to monthly net and check it against your floor (`--benefits` for CLT, `--export` for PJ) |
| `cv pay target <net>` | Gross needed per contract for a monthly net (PJ is solved at the domestic Simples rate) |
| `cv seen "<Company>" ["<Role>"]` | Check for a recent application to the same company; exit 3 = blocked, 1 = error (including unreadable `meta.yaml`) |
| `cv scan <file\|-> [--out PATH]` | Advisory check of a saved posting (HTML or text) for hidden HTML, invisible and Unicode tag characters (decoded), instruction-shaped lines aimed at an AI, mixed-script words and hidden-only URLs. Findings as JSON, verdict on stderr, never blocks; `--out` writes the cleaned text outside the repo |
| `cv funnel [--by channel\|score\|company_type\|archetype\|contract] [--since YYYY-MM-DD]` | Reply rates by bucket, with small-sample warnings and the median days to first screening/interview |
| `cv ask --type T --contract clt\|pj\|contractor [signals] [--benefits N] [--json]` | An explained salary ask: the band for the company type, a company and a role score, the position in the band, the floor check and the monthly net. Signals: `--size`, `--rating`, `--reach`, `--maturity`, `--years`, `--level`, `--org`, `--demand` (repeatable); leave out what you don't know (`--years 0` means no years asked) |
| `cv ask --card <evaluation.md> [--contract C] [--json]` | The same, reading `company_type`, `contract` and the optional signals from the card's front matter; `--contract` replaces the card's contract (for a posting that leaves it open) |
| `cv ask correct <lead_id> <figure> (--card <path> \| signal flags)` | Record the figure you would really ask, next to what `cv ask` proposed, in `private/salary/ask-corrections.tsv` |
| `cv ask calibrate` | With 10 or more corrections, suggest `w_company`, `w_role` and `nudge` that lower the mean absolute error, and print the error before and after. It never edits the config |

`cv pay` setup: copy `pay.example.toml` to `private/salary/pay.toml` and fill in your own figures. Without it, the example values are used and a warning is printed.

`cv ask` setup: copy `ask.example.toml` to `private/salary/ask.toml` and tune the bands, signal maps and weights. With at least 3 market rows for the same company type and contract in `private/salary/observations.tsv` (last 365 days, not your own asks), their 25th–75th percentile replaces the config band.

Exports need [pandoc](https://pandoc.org) and [Typst](https://typst.app):
`winget install --id JohnMacFarlane.Pandoc -e` and `winget install --id Typst.Typst -e`.
The Word styles come from `templates/reference.docx` (regenerate with `tools/make_reference_docx.py`).
