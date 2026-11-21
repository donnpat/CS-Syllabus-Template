# CS Syllabus Template

One LaTeX class for every CS course syllabus taught by Patrick Donnelly at OSU-Cascades. Every
syllabus gets the same look and the same policies. Each course file holds only that course's facts
and prose.

| File | What it holds | Edit when |
|---|---|---|
| `osusyllabus.cls` | Layout: header card, outcome box, grading, schedule, AI icons | Changing the design |
| `instructor.tex` | Name, office, office hours, email, campus | Your details change |
| `policies.tex` | Communication, expectations, deadlines & late work, incompletes, integrity | A policy changes, for every course |
| `ai-policy.tex` | The AI usage policy, five levels (CTL template wording + CS defaults) | Changing AI wording; preview all levels in `pdf/ai-levels.pdf` |
| `university.tex` | The OSU compulsory statement and the student support statements | OSU updates its wording (check each term) |
| `cs271.tex` … `cs434.tex` | One file per course | Each term |
| `template.tex` | Blank starter with every feature, `[REQ]` marks OSU-required items | Starting a new course |

## Build

```bash
./build.sh            # all courses -> pdf/
./build.sh cs434      # one course
```

The script uses TeX Live 2022 on the OSU HPC, since the system TeX Live 2018 is too old. On Overleaf,
upload the folder and compile any `csNNN.tex` with pdfLaTeX. Each build needs two passes, because
the grading table is filled in from the component descriptions.

## Order of a syllabus

What students need most comes first. University boilerplate comes last.

1. **Header card:** course, term, meeting time, room, prerequisites, website, instructor, office hours, email, Discord. The course's key phrase (`\tagline`) sits under the title.
2. **Course Description:** catalog text (`\catalogdescription`), an optional rationale, and optional big questions (`bigquestions`).
3. **Learning Outcomes:** a gray box with numbered LO1, LO2, … (`outcomes`). `\abet{1, 6}` (or `\abet[3]{1, 2}` to add a Bloom level) puts the outcome's ABET CAC student outcomes in a right-hand ABET column (and Bloom column), aligned with the outcome's first line, and adds a one-line key under the box. The current tags are a **draft** mapping (2026-11-20), to be checked against the School of EECS's official course map.
4. **Course Materials:** books badged Required, Recommended, or Optional, then laptops/accounts/software badged Technology, in that order (`materials`, `\required`, `\recommended`, `\optional`, `\technology`).
5. **Grading:** `\gradingsummary` builds the weights table automatically, with a total and a warning if it isn't 100 %, next to the grading scale.
6. **Course Schedule:** `schedule` (a tabularray colspec). `\examrow` highlights exam weeks.
Course Materials (4) and sections 7–9 each start on a new page; 4–6 (materials, grading, schedule) are meant to share one page.

7. **Course Structure** (`\majorsection`, starts a new page): class structure, then one `component` environment per graded item. Each one also adds its row to the grading table. `\profdev{7}` is the shared Professional Development component. `\activelearning` prints the shared description of how class meetings work (discussion, demonstration, collaboration).
8. **Course Policies:** `\coursepolicies` (shared).
9. **Student Support & University Policies:** `\universitystatements` (shared).

## Course switches

```latex
\syllabusset{
  ai = none,                       % none | minor | assignment | encouraged | custom (CTL levels)
  ai may = {...}, ai may not = {...},  % fill-ins for ai = minor
  ai instructor materials = false, % disclose that you use AI to prepare course materials
  ai instructor feedback = false,  % disclose first-pass AI feedback/scoring (OSU-approved tools only)
}
\aidetails{Optional course-specific AI expectations.}
```

Other options: `\documentclass[accent=hightide]{osusyllabus}` sets any OSU color as the accent.
Any field in `instructor.tex` can be overridden in a course file, e.g. `\officehours{...}`.

## OSU compliance (checked 2026-11-20)

Sources:
- [Syllabus Minimum Requirements Policy](https://curriculummanagement.oregonstate.edu/pop/syllabus-minimum-requirements-policy). On 11/12/2026 the Faculty Senate replaced the five required statements with one statement linking the [Student Support Declarations](https://beav.es/fgM) page.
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
