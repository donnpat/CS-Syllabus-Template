# CS Syllabus Template

**Picking up this repo?** Start with [HANDOFF.md](HANDOFF.md): current state, Patrick's decisions with dates, who depends on this repo, open items.

**Policies and conventions shared by all courses** (for anyone building course materials): [COURSE_POLICIES.md](COURSE_POLICIES.md). Student-facing policy text lives in `policies.tex`; keep the two in step.

One LaTeX class for every CS course syllabus taught by Patrick Donnelly at OSU-Cascades. Every
syllabus gets the same look and the same policies. Each course file holds only that course's facts
and prose.

| File | What it holds | Edit when |
|---|---|---|
| `osusyllabus.cls` | Layout: header card, outcome box, grading, schedule, AI icons | Changing the design |
| `instructor.tex` | Name, office, office hours, email, campus | Your details change |
| `policies.tex` | Communication (incl. regrade requests), expectations, deadlines & late work, Canvas quizzes, incompletes, integrity | A policy changes, for every course |
| `ai-policy.tex` | The AI usage policy, five levels (CTL template wording + CS defaults) | Changing AI wording; preview all levels in `pdf/ai-levels.pdf` |
| `university.tex` | The OSU compulsory statement (links the Student Support Declarations page), Learning Lab, and the optional SLE survey statement | OSU updates its wording (check each term) |
| `calendar.tex` | OSU term dates (first day of classes, holidays) | Once per new term, from the registrar's calendar |
| `tohtml.py` | Builds the HTML version of each syllabus from the same sources | Changing the HTML look |
| `check.py` | Build-time checks for stale or missing course facts | Adding a check |
| `cs271.tex` … `cs434.tex` | One file per course | Each term |
| `template.tex` | Blank starter with every feature, `[REQ]` marks OSU-required items | Starting a new course |

## Generic syllabus (for any instructor, 2026-11-30)

`generic.tex` is a course-neutral syllabus for the OSU-Cascades CS Canvas template: every course fact and policy
is a `\fillin{...}` mark ("[INSTRUCTOR: ...]", dark amber in the PDF, yellow in the HTML). It uses
`generic-policies.tex` (`\syllabusset{policies = generic-policies}`) instead of Patrick's `policies.tex`, keeps
`university.tex` verbatim, and prints all five CTL AI levels (`ai = all`) for the instructor to choose one. Its HTML
is the template's Canvas Syllabus page. `./build.sh generic`.

**Official course outcomes:** `outcomes/<course>.tex` (65 CS and ENGR courses) and `outcomes/courses.json` (also
catalog description, credits, prerequisites) come from the EECS ABET core syllabi (`outcomes/make_outcomes.py`,
from Patrick's export of 2026-11-30, kept untracked in `outcomes/source/CS-Courses-ABET.zip`). In any syllabus, `\courseoutcomes{cs340}` fills the outcomes box with
them, ABET tags included; `tohtml.py` reads the same file.

## Build

```bash
./build.sh            # all courses -> pdf/ and html/, then checks
./build.sh cs434      # one course
```

The script uses TeX Live 2026, installed on the research share at
`/nfs/guille/eecs_research/soundbendor/donnellp/texlive/current` (the HPC's own TeX Live is 2018/2022;
`../../texlive/install-texlive.sbatch` reinstalls it through Slurm). It refuses anything older than
2024. On Overleaf, upload the folder and compile any `csNNN.tex` with pdfLaTeX (verified 2026-12-03: Patrick compiled a faculty-templates bundle built from the class at 4cddd43, with no errors or warnings). Each build needs two
passes, because the grading table is filled in from the component descriptions.

**HTML.** `tohtml.py` (run by `build.sh`) writes `html/csNNN.html` from the same course file and
shared files. It uses real headings, lists, and tables with header cells, so screen readers can
navigate it, and only inline styles, so it survives Canvas: open the file, copy everything between the
`CANVAS START` and `CANVAS END` comments, and paste it into the Canvas page's HTML editor. The HTML is
the accessible version of the syllabus. The PDF is not tagged: LaTeX's tagging support (tested with
TeX Live 2026) does not yet handle `titlesec` and nested `tcolorbox` content, which this class uses.

**Building elsewhere** (e.g. a generated course file outside this repo): `python3 tohtml.py --out DIR /abs/path/course.tex`
writes the HTML to DIR, and `python3 check.py --dir SRC [--pdf PDFDIR] [--pages N]` checks the .tex files in SRC
(`--pages 0` skips the page count). Shared files are still read from this folder.

**Checks.** After building, `check.py` warns about: the generic Canvas link still in `\coursesite`, a
term missing from `calendar.tex` or already over, empty required fields, an old revision date, and a
PDF that isn't 6 pages.

## Order of a syllabus

What students need most comes first. University boilerplate comes last.

1. **Header card:** course, term, meeting time, room, prerequisites, website, instructor, office hours, email, Discord. The course's key phrase (`\tagline`) sits under the title.
2. **Course Description:** catalog text (`\catalogdescription`), an optional rationale, and optional big questions (`bigquestions`).
3. **Learning Outcomes:** a gray box with numbered LO1, LO2, … (`outcomes`). `\abet{1, 6}` (or `\abet[3]{1, 2}` to add a Bloom level) puts the outcome's ABET CAC student outcomes in a right-hand ABET column (and Bloom column), aligned with the outcome's first line, and adds a one-line key under the box. Since 2026-12-02 every course uses `\courseoutcomes{csNNN}`: the official EECS ABET core-syllabus outcomes and tags, verbatim (`outcomes/`). Hand-written `\abet` tags are only for courses not in `outcomes/`.
4. **Course Materials:** books badged Required, Recommended, or Optional, then laptops/accounts/software badged Technology, in that order (`materials`, `\required`, `\recommended`, `\optional`, `\technology`).
5. **Grading:** `\gradingsummary` builds the weights table automatically, with a total and a warning if it isn't 100 %, next to the grading scale.
6. **Course Schedule:** `schedule` (a tabularray colspec). `\examrow` highlights exam weeks. When the course's `\term` is in `calendar.tex`, the Week column shows each week's Monday (week 0 shows the first day of fall classes), weeks with a university holiday get a dagger, and a line under the table lists the holidays. Week 11 is finals week.
Course Materials (4) and sections 7–9 each start on a new page; 4–6 (materials, grading, schedule) are meant to share one page.

7. **Course Structure** (`\majorsection`, starts a new page): class structure, then one `component` environment per graded item. Each one also adds its row to the grading table. `\profdev{7}` is the shared Professional Development component. `\activelearning` prints the shared description of how class meetings work (discussion, demonstration, collaboration).
8. **Course Policies:** `\coursepolicies` (shared).
9. **Student Support & University Policies:** `\universitystatements` (shared).

## Course switches

```latex
\syllabusset{
  ai = minor,                      % none | minor | assignment | encouraged | custom (CTL levels)
  ai may = {...}, ai may not = {...},  % fill-ins for ai = minor
  ai instructor materials = false, % disclose that you use AI to prepare course materials
  ai instructor feedback = false,  % disclose first-pass AI feedback/scoring (OSU-approved tools only)
}
\aidetails{Optional course-specific AI expectations.}
```

Current AI levels: **minor** (AI as a tutor, never writing submitted work) for CS 271, 381, and 434
(CS 434 since 2026-12-04); **assignment** (each assignment states what is allowed, with an AI log) for
CS 331 and 340, upper-division courses where some AI use fits the work.

Other options: `\documentclass[accent=hightide]{osusyllabus}` sets any OSU color as the accent.
Any field in `instructor.tex` can be overridden in a course file, e.g. `\officehours{...}`.

## OSU compliance (checked 2026-12-02)

Sources:
- [Syllabus Minimum Requirements Policy](https://curriculummanagement.oregonstate.edu/pop/syllabus-minimum-requirements-policy). OSU's email of December 1, 2026 (received 2026-12-02; copy in `notes/osu-email-2026-12-01.md`) replaced the five required statements (Academic Calendar, Students with Disabilities, Student Conduct, Bill of Rights, Reach Out for Success) with one statement linking the centrally maintained [Student Support Declarations](https://beav.es/fgM) page, effective Winter 2027. Don't copy that page's sections into syllabi.
- [AI usage requirement](https://academicaffairs.oregonstate.edu/senior-vice-provost/new-ai-usage-syllabus-requirement-policy), effective Fall 2026.
- [CTL AI syllabus statement template](https://ctl.oregonstate.edu/resources/ai-teaching-and-learning/guidance-ai-use-teaching-and-learning).

| Required element | Where |
|---|---|
| Course name, number, credits, meeting times | `\coursetitle`, `\coursenumber`, `\credits`, `\meetings` |
| Prerequisites (or "None") | `\prerequisites` (defaults to None) |
| Catalog description | `\catalogdescription` |
| Weekly schedule | `schedule` |
| Measurable learning outcomes | `outcomes` |
| Assessment breakdown and grading scale | `component` + `\gradingsummary` |
| Learning resources marked required/optional | `materials` |
| AI usage policy | `ai-policy.tex` (CTL wording, icon + description; level set per course) |
| Compulsory university-wide statement (verbatim) | `university.tex` |

These courses are in person, not WIC, not Core Education, and not Ecampus, so none of the extra
statements for those course types apply.

## Canvas and Gradescope settings that match the policies

- **Canvas late policy** (Gradebook → settings → Late Policies): automatically apply deduction to late
  submissions, **10 %** per **day**, lowest possible grade **50 %**.
- **Gradescope** (each assignment → Late submissions): allow late submissions until the last day of
  finals week, with the same 10 % per day penalty capped at 50 %.
- **Canvas quizzes:** unlimited attempts, keep highest score; weekly quizzes due Sunday 11:59 pm.
