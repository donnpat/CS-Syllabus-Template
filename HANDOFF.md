# Syllabus repo handoff (2026-12-04)

For whichever chat picks this repo up next (planned: course-manager). How it works and how to build it is in
`README.md`; the shared policies and conventions for all of Patrick's courses are in `COURSE_POLICIES.md`. This file
covers the current state, Patrick's decisions (with dates), what other projects depend on, and open items.

## State

- `main` is in step with GitHub (`donnpat/CS-Syllabus-Template`, private, noreply identity). All syllabi build:
  CS 271, 325, 331, 340, 381 and 434 at 6 pages each, `generic.tex` at 7.
- Build with `./build.sh [csNNN]`. It needs TeX Live 2026 at `donnellp/texlive/current`. pdflatex is light work: from a
  chat inside the `claude_node` holder job, run `srun --jobid=$SLURM_JOB_ID --overlap -n 1 -c 1 ./build.sh` so it
  starts right away; a new Slurm job can wait for hours when cn-m is full.
- `check.py` warnings that are expected for now: the generic Canvas link in every course; terms that have ended in
  CS 325 (Spring 2023), CS 381 (Winter 2025) and CS 434 (Winter 2026). Those course files get their new term when each
  course is next prepared.
- Overleaf builds verified 2026-12-03 (Patrick compiled a faculty-templates bundle made from the class at 4cddd43).

## Patrick's decisions

| Date | Decision |
|---|---|
| 2026-11-21 | Late work: 10 % per day, stops at 50 %, accepted through finals week; regrade requests within 1 week |
| 2026-11-21 | Replies within 24 h on weekdays; grades back within one week; office hours by appointment (Mon or Fri) |
| 2026-11-21 | Instructor-AI disclosure is a per-course switch, off by default |
| 2026-11-25 | Everything on Canvas or Gradescope can be late (drills and quizzes included); only in-class activities and exams can't be made up |
| 2026-12-02 | OSU boilerplate (OSU email of Dec 1, 2026, copy in `notes/osu-email-2026-12-01.md`; effective Winter 2027): only the compulsory statement linking the Student Support Declarations page (https://beav.es/fgM), word for word, in a gray box set in `\small` so it fits four full lines. Never copy that page's sections (Reach Out, Disabilities, Conduct, Bill of Rights, Academic Calendar) back into syllabi: OSU keeps the page current, so syllabi need no updates |
| 2026-12-02 | Cut as vestiges: Religious Accommodation and University-Sanctioned Activities. Kept: Learning Lab and Academic Coaching (our Cascades addition) and OSU's optional SLE survey statement (word for word) |
| 2026-12-02 | Learning outcomes are always the official EECS ABET outcomes and tags, word for word: `\courseoutcomes{csNNN}` from `outcomes/` (source zip `outcomes/source/CS-Courses-ABET.zip`, git-ignored; regenerate with `outcomes/make_outcomes.py`) |
| 2026-12-02 | CS 340 intro: cut the sentence about LLM-written SQL and NoSQL so the syllabus stays at 6 pages |
| 2026-12-03 | Added build options for outside projects: `tohtml.py --out`, `check.py --dir/--pdf/--pages` |
| 2026-12-04 | AI levels: **minor** for CS 271, 381 and 434 (CS 434 changed by the cs434 chat); **assignment** for CS 331 and 340 |
| 2026-12-21 | All courses: late penalty follows Canvas's rule (10 % of possible points per day or part of a day, stops at 50 % of possible); drill answers shown after each attempt; no rounding statement in any syllabus (rounding is Patrick's discretion) |
| 2026-12-21 | All courses: at least 5 versions of every drill quiz question (pool) |
| 2026-12-21 | Drills are late like any assignment: a late retry applies the penalty to the whole drill score |
| 2026-12-21 | All courses: the Professional Development Quiz is graded and part of the component (7 %); quiz and each accomplishment equal points (Patrick; first relayed by cs434-course, split confirmed to course-manager) |

## Who depends on this repo

- **Canvas template** (`courses/canvas-template`): its Syllabus page is `html/generic.html` and `pdf/generic.pdf`,
  read from this working tree. Rebuild `generic` and tell that project after any change to `generic*.tex`,
  `university.tex`, `ai-policy.tex`, `tohtml.py` or the class.
- **Faculty templates** (`courses/faculty-templates`, repo `donnpat/Cascades-CS-Courses`): keeps fixed copies of
  `osusyllabus.cls`, `generic-policies.tex`, `university.tex`, `ai-policy.tex`, `calendar.tex`, `instructor.tex`,
  `outcomes/`, `tohtml.py` and `check.py`, with the source commit in its `vendor/VERSIONS`. Copies only one way, from
  here; it never edits this repo. Tell it when those files change.
- **Course chats** edit their own `csNNN.tex` (the CS 434 chat did on 2026-12-04). Shared files (`policies.tex`,
  `university.tex`, the class) change only here, and `COURSE_POLICIES.md` must stay in step with `policies.tex`.
- **CS 340 and CS 434 plans** number their outcomes CLO 1–n to match `outcomes/csNNN.tex`.

## Open items

1. `calendar.tex` ends at Summer 2027, because the registrar had published nothing later as of 2026-12-03 (it lists
   Fall 2027 and Winter 2028 only once they're set). Add those terms from
   https://registrar.oregonstate.edu/osu-academic-calendar when they appear; faculty-templates needs them.
2. Before each term, re-check the policy page
   (https://curriculummanagement.oregonstate.edu/pop/syllabus-minimum-requirements-policy) for new required text.
   OSU's own guide page ("Creating a syllabus...") still said "five required statements" on 2026-12-02. That page is
   out of date; follow the policy page.
3. Each course file needs its new term, meetings, schedule and Canvas link when that course is next prepared.
4. `\profdev` (Professional Development component text in the class) is shared with the generic syllabus;
   faculty-templates will ask Patrick whether it suits other faculty.

## Waiting on Patrick

Nothing as of 2026-12-04. The Canvas template's Syllabus Quiz groups and its v1.0–v1.2 releases were settled in
that chat on 2026-12-02 to 2026-12-04.

## After the 2026-12 restart

The syllabus chat (`claude-85`) is not restored. `course-manager` owns this repo (`../../handoff/COURSE-MANAGER-HANDOFF.md`),
and Patrick's standing permission covers commit and push, but tagging a release asks him. No crons, reminders or
Slurm jobs belong to this repo.
