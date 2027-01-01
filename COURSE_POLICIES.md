# Course policies and conventions (all of Patrick Donnelly's courses)

The decisions that apply to every course, for anyone (person or agent) building or changing a course or one of its
parts. Course-specific choices live in each course's `PLAN.md`; when a course plan and this file disagree, ask
before changing either.

**Student-facing policy has one source:** `policies.tex` (in this folder), printed into every syllabus. Change a
policy there, never in a course file, then rebuild all syllabi (`./build.sh`). The summaries below must match it;
if you change `policies.tex`, update this file in the same commit.

Last updated 2026-12-31. Decisions are dated where we know when they were made.

---

## 1. Where things live

All course work is in `claude/courses/` (reorganized 2026-11-24):

| Path | What it is |
|---|---|
| `courses/<CSnnn>/` | One folder per course. Its `PLAN.md` (or `HANDOFF.md`) is that course's source of truth |
| `courses/syllabus/` | This repo (GitHub `donnpat/CS-Syllabus-Template`, private): `osusyllabus.cls`, shared `policies.tex`, `ai-policy.tex`, `university.tex`, `instructor.tex`, `calendar.tex`, one `csNNN.tex` per course |
| `courses/canvas/` | The Canvas Course Kit (`donnpat/Canvas-Course-Kit`, private): one Canvas look for every course, page builders, `.imscc` packager, Canvas API client |
| `claude/lab/templates/slides/` | The slide style (`Soundbendor/Soundbendor-Lab-Template`, public): `sty/osu.sty` |

Every course folder uses the same layout (decided 2026-11-24):

| Folder | Holds |
|---|---|
| `canvas/` | The course's Canvas content and build scripts. `canvas/exports/` holds old `.imscc` exports (never committed) |
| `drill/` | **The weekly Canvas quizzes** (see §3). The name is deliberate: with unlimited attempts they are practice |
| `gradescope/` | The autograder harness and packager, and `gradescope/homework/` |
| components | The course's own parts, e.g. `lecture/`, `project/`, `activity/`, `exam/`, `worksheet/`, `lab/` |

Exams are a separate private repo per course, kept inside the course folder as `exam/` and listed in the course
repo's `.gitignore` (CS 331: `donnpat/CS-331-Exams`; CS 340: `donnpat/CS-340-Exams`).

## 2. Deadlines, late work and grades

From `policies.tex` (the rounding rule is printed under the grading scale, in `osusyllabus.cls`):

- **Final percentages are rounded to the nearest whole number** before the grading scale is applied (decided
  2026-12-23; halves round up, so 89.50 becomes 90, decided 2026-12-24).
- Course exceptions go in `csNNN.tex` with `\renewcommand`: `\lateexceptions`, `\drillquiznote`, `\collaborationnotes`.
- Everything is due at **11:59 pm Pacific** on the date in the Canvas calendar. Weekly work (homework, drill,
  project steps) is due **Sunday**.
- **Late work loses 10 % of the possible points per day or part of a day** (Canvas's rule, decided 2026-12-21). The
  penalty stops lowering a score at 50 % of the possible points; a score already below that isn't lowered (80/100 two
  days late records 60). Canvas or Gradescope applies it automatically. Late work is **accepted for 5 days after the due date, then closed** (decided 2026-12-23; day 5 is where the
  penalty reaches its 50 % stop). Set Canvas "until" dates and Gradescope late due dates to due + 5 days.
- **Everything submitted on Canvas or Gradescope can be late** under that policy, including drills and other
  Canvas quizzes (decided 2026-11-25: Patrick is moving toward more flexible policies).
- **Only two things can't be made up:** in-class activities (graded for taking part; each course states the deadline: CS 340's are due 11:59 pm on
  the class day, finishing in class is the aim, decided 2026-12-24) and
  exams (taken at their scheduled time; emergencies get a makeup plan).
- Emergencies, illness and accommodations: students contact the instructor and a plan is worked out.
- **Regrade requests within one week** of the grade being posted, by Discord DM, saying which part and why.
- Incompletes only in emergencies, and only with at least 80 % of the work done.
- No "C or better on the final" rule (decided for CS 340, 2026-11-21).

Communication: questions in the course's channel on the campus CS Discord; personal matters by Discord DM.
Replies within 24 hours on weekdays; grades and feedback back within one week. Office hours by appointment,
usually Monday or Friday (`instructor.tex`).

Integrity: OSU Code of Student Conduct; "collaborate, but no hands"; code reviews (a student who can't explain
their work may get no credit); no public repositories of course work; Gradescope code similarity.

**AI use** follows OSU's CTL levels, set per course with `\syllabusset{ai = ...}` (decided 2026-11-21): **minor**
(AI as a tutor, never writing submitted work) for CS 271, 381 and 434 (CS 434 changed 2026-12-04); **assignment**
(each assignment says what is allowed) for CS 331 and 340. Instructor-AI disclosure switches are off by default.

**Professional Development** (every course, decided 2026-12-21): the Professional Development Quiz is graded and counts
inside the component's weight (7 % in the CS courses). The quiz and each accomplishment are worth the same points
(equal parts).
One event cannot count for both Inquiry & Collaboration and Leadership & Mentorship. For the résumé accomplishment
only, AI résumé tools (VMock, Rezi) are allowed whatever the course's AI level (both decided 2026-12-23), with no disclosure or citation needed (2026-12-24). The quiz key "Late Submissions" is **True** (late accomplishments follow the late policy).
Code: `courses/CS434/canvas/deploy_shared.py`.

## 3. Drill (weekly Canvas quizzes)

Decided 2026-11-23 (global): **unlimited attempts before the due date, highest score kept.** Decided 2026-11-25:
drill can be submitted late, like all Canvas work.

- Call them **drill** everywhere: in folders and plans (`drill/`) and in what students see (syllabus, Canvas).
- **Exception, CS 381 only:** CS 381 has both drills (as above) and **assessment quizzes** (its Module Quizzes),
  also Canvas quizzes but limited to **3 attempts**. Both can be submitted late. Every other course uses drills
  only. CS 381's folders: `drill/` (practice quizzes: the old "Homework"), `quiz/` (assessment quizzes: the
  Module Quizzes, now 3 attempts), `activity/` (in class). The old Socrative "Class Drills" are retired; the new
  in-class format (worksheets like CS 331, or another interactive activity) isn't chosen yet, and `activity` is the
  placeholder name until it is.
- Canvas kit: `pages.quiz()` takes `kind` ("drill", the default, or "quiz") so a page says which one it is.
- **In-class work is an activity, never a drill**: folder `activity/`, "In-Class Activities" in the syllabus,
  graded for taking part, not made up later.
- Every attempt draws new versions: build each quiz from **question groups that pick 1 of N variants**
  (CS 340: 10 slots × 5 variants, 20 minutes).
  **At least 5 versions per question slot, in every course** (decided 2026-12-21).
- **A late retry makes the whole drill late** (Canvas penalizes the kept score; decided 2026-12-21: drills follow the
  late policy like any assignment). Warn students; no close date or score-restoring script.
- Settings: `allowed_attempts = -1`, `scoring_policy = keep_highest`; **correct answers shown after each attempt, before the due
  date too** (decided 2026-12-21: drills are practice; `show_correct_answers = true`, no `show_correct_answers_at`). In QTI exports, `cc_maxattempts = unlimited`.
- Items are applied (a scenario, a table, a query), not definitions to recall or vendor trivia.
- Compute every key you can (run the SQL, the algorithm), and check the bank before exporting.

## 4. Homework: fully autograded

Decided 2026-11-21: **every homework is 100 % autograded on Gradescope.**

- No natural-language answers and no hand-graded reflections. Questions about the student's own results go in a
  `debrief.txt` of multiple-choice or numeric answers, scored after the due date.
- Visible tests the student can run (`check.py`), plus hidden tests on **different data** after the due date.
- The student zip never contains answers: hashed expected results only; hidden data and grader-only tools go only
  in `autograder.zip`.
- Before shipping, check that **the solution scores 100, the blank starter scores 0** (no vacuous passes), and a
  simulated Gradescope run (`run_autograder` in a scratch folder) matches.
- Projects: weekly milestones are machine-checkable artifacts graded for meeting the requirements; quality
  belongs in the project's final grade.

## 5. Exams

Follow `courses/CS331/exam/docs/EXAM_DESIGN_BEST_PRACTICES.md` (owned by the CS 331 chat: read it, don't edit
it). The rules Patrick set:

- Five versions per exam (A, B, C, practice, makeup); **no question reused** across any version or exam.
- Each question starts on its own page; 100 points by part; extra credit shown as "–"; even page count with the
  name block on the back page; red answer markings in the solutions; a one-page grading key.
- True/False rows test general knowledge, no trick edge cases, even topic coverage, about half true.
- No ragged instruction paragraphs; no ties in anything that must be ordered or searched.
- Generate questions from data and **compute every key** (run it); a `check_all.py` regenerates and verifies.
- Practice and makeup versions may run a little harder. Record finish times after each administration.
- CS 340 (2026-11-21): one letter-size note sheet, both sides, on both exams.

## 6. Class meetings, activities and worksheets

- CS 340 (2026-11-21): every class day is a short lecture, then an activity; activities are graded for taking part.
- Worksheets (CS 331, 2026-11-21): **at most 5 questions per part**, and plan for students taking **1.5× the
  planned time**.
- Peer review of presentations (CS 340 Week 10): each student is randomly assigned other teams (never their own),
  and the review is graded for completeness and specificity, never for what it says.

## 7. Slides

- The Soundbendor beamer style (`sty/osu.sty`), with `blockskip=12pt` for space between blocks.
- More images: **openly licensed only** (Wikimedia Commons, open textbooks), cited with the hidden-number citation
  style and listed on an Image Credits slide.
- Commit the compiled PDFs (`lecture/pdf/`) so decks can be previewed on GitHub.
- Run every example you show and copy its real output; check the build log for overfull boxes and look at the pages.
- TeX Live 2022 or newer (the syllabus uses TeX Live 2026 at `donnellp/texlive/current`).

## 8. Canvas

- **One look for every course**, from the Canvas Course Kit (approved 2026-11-20). Weekly module "Week N: Topic"
  with pages "Week N - Overview", "Week N - Learning Materials", "Week N - Review"; **no module gating**;
  Gradescope through its Canvas integration.
- Build pages as `.imscc` packages from code; **import into a sandbox first** (CS 340: "CS 340 Master",
  Canvas id 2097934). Change a real offering only with Patrick's explicit OK.
- **Never write to the department's shared courses** ("CS NNN Template", "CS 0 Template", anything `ORG_*`). The
  Professional Development module is department-shared: restyle only Patrick's own copies.
- The API token is in `~/.config/canvas/token` (chmod 600). Never print, paste or commit it.
- Due dates in a package's `<due_at>` are read as **UTC** (a local 23:59 shows as 3:59 pm): convert from Pacific.
- Media: verify every xkcd (its `info.0.json` and transcript) and video link before using it; write real alt text;
  skip anything crude.

### Course menu: Syllabus and Media Gallery hidden (every course, decided 2027-01-01)

Hide the **Syllabus** item in the Canvas course menu (Settings, Navigation). Students get the syllabus from
**Syllabus (PDF)** in the Resources module. **Exception: an Ecampus
offering** (online, asynchronous), which requires the Canvas Syllabus page: keep the menu item and fill in the page.
Only CS 381 may become one in the near future.

- Canvas turns a hidden menu page off for students, so a link to the Canvas Syllabus page stops working for them.
  Point every "Syllabus" link and button at the syllabus PDF file instead, and check one in Student View.
- Hide **Media Gallery** too (Patrick to cs340-course, 2027-01-01). Videos embedded in pages still play.
- The student menu is then Home, Modules, Announcements, Grades, plus the course's tools (for example Gradescope).
- The setting survives imports. Re-hide it if a course copy shows it again.

### Resources module (every course, decided 2026-12-31)

The first module is named **Resources**. It has two text headers, with every item indented one level under its
header, in this order and with exactly these names:

| Header | Items, in order |
|---|---|
| **Course Overview** | Start Here · Syllabus (PDF) · Syllabus Quiz · How to Succeed in This Course · Student Hours by Appointment · Code of Conduct |
| **External Resources** | Discord · Hacker Refactor · Student Support (links to https://beav.es/fgM) · Academic Tutoring · Beej's Guide to Git |

- **The Syllabus Quiz lives here, not in a weekly module.** Its due date and grading are unchanged.
- Names are the same in every course: no added words ("Hacker Refactor", not "Hacker Refactor (CS club)";
  "Discord", not "Discord: CS Community"; "Student Support", not "Student Support Declarations").
- A course adds nothing else to this module without asking Patrick.
- **How to Succeed in This Course** (decided 2026-12-31) is a frank, honest talk about getting the most out of the
  course. Its themes are personal accountability and limited, responsible, directed use of AI. The text is shared and
  lives in the kit (`pages.how_to_succeed`), so every course says the same thing in the same voice. A course supplies
  only: (a) its list of graded parts and how each lets a student practice, get feedback and improve (drills with
  unlimited attempts, resubmission before the deadline, milestones, practice exams, a note sheet: only what is true
  for that course), (b) the cost of one class session, (c) its own "Prepare for Class" paragraph if it has pre-class
  lectures, and (d) one sentence linking to its AI policy. Change the shared wording in the kit, never in a course.

### Weekly video (every course, decided 2026-12-21; replaces "TedEd Video")

Each course gives the section its own name and may vary the layout (CS 340 "Watch & Wonder", the kit default;
CS 434 "Beyond the Notebook"). The purpose, goals and guidance are shared:

- **Purpose:** optional, ungraded enrichment that connects the week's topic to a wider question. The course can be
  completed without watching, and no graded work depends on it.
- **One featured video per week, as a watch link, not an embedded player** (decided 2026-12-23), chosen for fit to the next student task, terminology, time cost and no concepts
  students haven't met. Leave it out when practice matters more (for example an exam week).
- **Any reputable source**, not only TED-Ed. Second and third choices go under *Go Deeper* as text links (creator,
  length, one question).
- **One question** tied to the week, visible beside the link and answerable without watching, plus a short reason
  to watch and a label saying it's optional.
- Aim for 3-8 minutes. For a longer video, set a start (and stop) at a concept boundary and say so in the text (the link opens at
  the start; the stop is stated).
- The link text names the video, with its channel under it.
- Before release, check that it loads, has accurate captions and its real length, and preview it.
  Give a short text equivalent of any essential diagram or code. Patrick approves the picks.
- **No "coming soon" placeholders** in a course students see: no video, no section.
- Code: kit `week["video_title"]`, `video={id,title,why,channel,start,end}`; `CS340/canvas/content/videos.py`,
  `CS434/canvas/content/videos.py`.

### Announcements (every course, decided 2026-12-31)

Every course posts scheduled announcements, built from code with the kit and held by Canvas until their time.

| Announcement | Posts (Pacific) | Holds |
|---|---|---|
| **Welcome to CS NNN** | 6:00 am on the Sunday before the term starts | A welcome, a short overview of the course, a link to the syllabus, meeting times and location, and an enthusiastic line that we look forward to seeing them |
| **Week N** (Weeks 1-10) | 6:00 am on the Monday of that week | See below |
| **CS NNN - Course Evaluations (SLE)** | **8:00 am** on the Wednesday of **Week 9** (corrected 2026-12-31) | A reminder to take the Student Learning Experience survey, linked to https://beav.es/Student-Learning-Survey: it is short, please do it now, every student's feedback is wanted, Patrick reads all of it and uses it to improve the course, instructors cannot see the reports until after final grades are due, thanks in advance. One deadline line: the Course Evaluation (SLE) assignment, closes Sunday of Week 10 at 11:59 pm |
| **Finals Week** | 6:00 am on the Monday of finals week | Exam time and place (or "to be determined" until official), what to bring, the last deadlines |
| **Course Wrap-Up** | 6:00 am on the Monday after finals week | Thanks for the term, what students can do next with what they learned, thanks for the course evaluation. Warm and short. No questions line |

Each **Week N** announcement has, in this order:

1. **A title** that names the course, the week and the topic ("CS 340 - Week 7: Relational Algebra").
2. **A welcome sentence** that links to the week's Canvas module.
3. **A paragraph on what we will learn** this week, in plain words, written for this week (not copied from the Overview page).
4. **Before Class:** any pre-work, such as optional textbook chapters or pre-class lectures (CS 434). No pre-work: no section.
5. **Upcoming Deadlines:** every graded item due this week, each linked to its Canvas assignment or quiz, with the
   **day of the week and time** ("Sunday at 11:59 pm"), never a calendar date, so the text survives a new term. A large
   item due next week (an exam, a project milestone) may be listed as "next Sunday".

Rules:

- **Replies are off.** The announcement ends by pointing questions to the course's Discord channel. **Exception:** the Course Wrap-Up has no
  questions line (decided 2026-12-31: grades are already due to the registrar by then, so requests can't be handled).
- Make them pretty, useful and helpful: the kit look, short paragraphs, real links. One screen on a laptop is the aim.
- No dates in the text, no instructor's private details, and nothing a student needs that is only in the announcement
  (the Overview page and the Canvas calendar stay the source for tasks and due dates).
- Old offerings' announcements (in `canvas/exports/` or `old-*/`) are a source of ideas, not of text to copy.
- The deadline list is generated from the same data as the week's Task List, so the two cannot disagree.
- In a package, `delayed_post_at` is UTC: 6:00 am Pacific is 14:00 UTC in standard time (8:00 am is 16:00) and 13:00 UTC in daylight time
  (weeks after the March change). Course Copy's "Shift dates" moves the times to a new term.
- Post them through the Canvas API after the weekly packages are in (a package can only link to its own objects, and an
  announcement links to modules, assignments and quizzes from every week). The script refuses any course but the sandbox.
- Sandbox first. Announcements in a live course notify students, so they go live only with Patrick's OK.
- Code: kit `pages.weekly_announcement(course, a)` (keys: kicker, title, welcome, summary, prework, info, deadlines,
  signoff) and `Package.announcement(title, html, delayed_post_at)` (replies off by default).

### Course evaluation assignment (every course, decided 2027-01-01)

Every course has one small Canvas assignment that reminds students to complete the Student Learning Experience (SLE)
survey. It exists so the survey shows on the Canvas calendar and to-do list.

- **Name:** "Course Evaluation (SLE)". **0 points, nothing to submit** (submission type "No Submission"). It must be
  0 points and ungraded: an instructor cannot reward taking part, or even see who did.
- **Opens** Wednesday of Week 9 (8:00 am, with the SLE announcement). **Due and closes** 11:59 pm Sunday of Week 10,
  the night before finals week. No late window.
- **Where:** in the Week 9 module, and in the Task Lists of Weeks 9 and 10 marked optional. The SLE announcement and the
  Week 9 and Week 10 announcements each list it under Upcoming Deadlines ("closes Sunday of Week 10 at 11:59 pm").
- **Text:** shared, from the kit (`pages.sle_assignment`): the link https://beav.es/Student-Learning-Survey, that it
  is short, that every student's feedback is wanted and used, that instructors cannot see reports until after final
  grades are due, and that nothing is submitted on Canvas and it does not affect the grade.
- Keep it out of the grade: 0 points in any assignment group. Never enter a score for it.

## 9. Data and examples

- Fictional, Central-Oregon flavored scenarios (Bend, OSU-Cascades, the outdoors, music); give each exam version
  its own new domain.
- **Round, even counts** in datasets; when a filter drops items, generate more to keep the planned count.
- Reproducible: fixed seeds, a generator script, and a hidden variant (another seed) for autograding.
- No real people's data; emails on `example.com`/`example.org`, phones in the 555-01xx range.

## 10. Working rules for agents

- Read this file, then the course's `PLAN.md` (or `HANDOFF.md`), before changing anything.
- **No heavy compute on the submit node**: builds, LaTeX, WeasyPrint and anything long go through Slurm
  (`srun`/`sbatch -p soundbendor -A soundbendor`, with job script files, since `sbatch --wrap` is broken).
- Commit and push (Patrick, 2026-12-04): a course chat may commit and push its own course repo and exam repo without
  asking, and `course-manager` the template repos. Tagging a template release, and anything faculty or students see
  (live Canvas, Gradescope), still asks Patrick. Course repos are private under `donnpat`; use the GitHub noreply
  identity.
- Stay in your lane: a course chat edits its own course folder and its own exam repo; shared repos (this one, the
  Canvas kit, the slide style) take small, general changes, recorded here or in their README.
- Student-facing wording: plain, short sentences; say exactly what is due, when, and how it is graded.

## Open questions

None right now.

