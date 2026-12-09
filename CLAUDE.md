# curriculum-vitae

Vitor Pinheiro's career record and resume generator, kept as code. Markdown is the source; PDF/DOCX are what gets sent. Claude does the tailoring and writing in conversation; the `cv` CLI does the mechanical parts.

## Layout

This repo is public. Everything personal lives in `private/`, a separate private git repo nested in this folder and git-ignored here. A fresh clone has no `private/` and still builds: it falls back to `profile.example.yaml` and `claims-banned.example.toml`.

- `main/`: the full record Claude tailors from. `experience/<company>.md` (each accomplishment's Facts and approved Variants, with tags), `projects/`, `summaries.md`, `skills.md`, `education.md`, `certificates.md`, `languages.md`. Internal notes about these facts live in `private/notes/`, never here.
- `resume/`: the general resume (`resume.md` plus the built PDF/DOCX, no phone number). The PDF is public on the website: the site repo hosts a copy at its root (`Vitor_Pinheiro_Resume.pdf`). Rebuild with `uv run python tools/build_public_resume.py`, then copy the PDF there too (ask Vitor first: it publishes).
- The website: project write-ups are blog posts in the site repo (`blog/posts/`), not here. Work projects stay off the site. The site lives at https://jvitorcosta.github.io (repo `jvitorcosta/jvitorcosta.github.io`); this repo writes only `data/jobs.json`, `data/experience.json` (the resume's EXPERIENCE bullets by company, from `resume/resume.md`), the privacy page, sitemap, robots and the redirects from the old project pages (`cv/site.py`). To update: `uv run python tools/build_site.py --copy-to <clone of jvitorcosta.github.io>`, then commit and push there (ask Vitor first: it publishes).
- `examples/sample-application/`: a made-up application showing `cv build` end to end.
- `tools/leak_scan.py`: run before every public commit; it reports file:line for anything private in a file a commit could include (PDF and DOCX text too). Names that are public anyway go in `private/leak-scan-allow.txt`.

## Tailoring rules

- Every claim must trace to `main/`. Rewording, reordering and re-emphasis are fine. New metrics, tools, responsibilities, titles or dates are not.
- Markdown shape that renders well: each role as `### Company · Title` with a `Location · Start – End` line under it, then bullets. Lines that must stay separate (skill tiers, certificates) need a blank line between them or must be bullets, because single line breaks merge into one paragraph. A full resume from `main/` fits in 2 pages.
- **Over the 2-page limit** (`cv build` warns, the public build fails): score each candidate line, cut the lowest total first. Relevance to the posting (0-2), uniqueness in the document (0-2: does another line already say it), and whether the cover letter leans on it (0-2). A line the cover letter cites stays. Age is not a score: never cut a bullet just for being old. Cutting only removes or shortens lines; claims still trace to `main/` and nothing new is added.
- Keep standard section headings (SUMMARY, SKILLS, EXPERIENCE, PROJECTS, EDUCATION, CERTIFICATES, LANGUAGES), one column, no tables. Exports must stay ATS-readable.
- Language: English by default. For a Portuguese posting, translate from `main/`, set `lang: pt` in the front matter (headings switch automatically), and keep the same facts.

## Voice (cover letters and answers)

Plain and human, not "AI style": avoid colon- and dash-heavy constructions, polished punchlines and triplets. Use plain words over jargon. A casual aside is fine. Short paragraphs.

## Say "I" for your own work

Interviewers and recruiters have told Vitor more than once to say "I built" instead of "we built" or "my team did". This applies everywhere: resume bullets, `main/` variants, cover letters, interview answers and stories, and recruiter or LinkedIn replies.

- **Own work gets "I"** (or, in resume bullets, an action verb with "I" implied: "Built", "Designed", "Ran"). Lead with what he did, then the result it fed.
- **Team work stays "we" or "the team"**, and his part in it is said separately: "The team rebuilt the forecast; I ran the EDA and statistical tests and co-implemented the ensemble." Don't flip a team result into "I" to sound stronger.
- **Only where the record says so.** "I" needs `main/` (or a private note marked `[vitor]`) recording the work as his. If his own part is unknown or marked "to confirm", keep "we" or neutral wording and list the item for Vitor to confirm. Never add scope, metrics or ownership to make a sentence first person.
- **Weak verbs.** Avoid "helped", "assisted", "participated in", "was responsible for" when a precise verb for his own action exists. Keep them (or "co-") when they are the honest description of a shared piece of work.
- "Our users", "our business unit" and "the team's templates" are fine: they describe context, not who did the work.

Why, with sources:
- In a behavioral answer, the Action step should "move from 'We' to 'I' to show how you individually contributed to the group" ([University of Oregon College of Design, Employment Interviews](https://design.uoregon.edu/student-services/career-advising/interviewing)). Big-tech interview guides list a steady "we" as a common mistake, because the interviewer can't tell what the candidate did (a big-tech source is cited in `private/answers/interview-framework.md`).
- Purdue's career services recommend the bullet formula power verb + task + purpose/method/result, and avoiding "assisted with", "helped with" and "responsible for" as weak representations of accomplishments ([Purdue Business Career Services, Power Verbs](https://business.purdue.edu/careers/resources/power-verbs-and-skills.php)).
- Resume bullets skip pronouns (I, me, my, we, our, us) and start with the action verb, so the first person is implied ([University of Phoenix, Bullet Statements Guide](https://www.phoenix.edu/content/dam/edu/blog/doc/career-resources/resumes/career-services-bullet-statements-guide.pdf)).
- In STAR answers the Action step is where the interviewer grades the candidate, so it should describe what he did, not what the group did.

## Never store

Anything personal (phone, legal name, applications and their outcomes, salary, answers, internal notes) stays in `private/`, never in this repo. And never anywhere, not even in `private/`: CPF, RG, passport or other government ID numbers, bank details, passwords, photos of documents. When a form asks for these, Vitor fills them in himself and the folder notes "provided".

## Commits

Authored as `Vitor Pinheiro` with the GitHub noreply address (repo-local git config). Never add a `Co-Authored-By: Claude` trailer. Push to `jvitorcosta/curriculum-vitae` only when Vitor asks. Before any commit, run `uv run python tools/leak_scan.py`: nothing from `private/` and no applied-to company name may end up in a tracked file.

## Private workflow

The application workflow, answer bank, name rules and status sync live in the private repo, when present:

@private/CLAUDE.md
