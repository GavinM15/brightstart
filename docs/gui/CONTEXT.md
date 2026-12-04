# BrightStart GUI Prototype — Context & Handoff

_Last updated: 2026-11-05_

## What this is

CSIS 474 capstone, **Sprint 3, Deliverable 3: Design a Graphical User-interface** (50 pts).
Requirement: using storyboards as the transition procedure, build client-side
interface prototypes (look & feel only, no back end) that address all major
features, using HCI best practices.

**Product:** BrightStart — an AI-powered, gamified K-12 learning intervention
(reading / comprehension / math) with **student, teacher, and parent** actors.
(The Web Admin use cases are cPanel-only and are NOT part of this web GUI.)

## Decisions already made

- **Transition procedure:** Storyboards (`../storyboard1.png`, `../storyboard2.png`).
- **Scope:** storyboards-only — exactly the 8 panels. Not building the extra
  gamified-home / My Interests / account screens unless we decide to later.
- **Tech:** static HTML/CSS + **HTMX** now, structured to port to **Django + HTMX**
  in Sprint 4 (pages → templates, `partials/` → view fragments returned on hx-post).
- **Design identity — "The Bright Trail":** a quest/trail world; the star mascot
  is the AI tutor companion. One brand, two registers (warm/tactile for students,
  quiet/flat/professional for teacher+parent). Palette: deep pine, sunrise gold,
  quest berry, soft sky — deliberately NOT generic cream+teal. Type: **Lexend**
  everywhere (a reading-proficiency typeface) + **Baloo 2** display on student
  screens only. Signature components: trail/waypoint progress + confidence
  check-in ("Not sure yet / Getting it / I've got this").
- Design goal: distinctive, non-templated (avoids AI-slop defaults). Invoked the
  `frontend-design` skill to get there.

## What's built (all done, in `prototype/`)

Run it:
```bash
cd "/home/gavin/Documents/Fall 2026/CSIS 474/GUI/prototype"
python3 -m http.server 8000
# open http://localhost:8000/   (index.html = screen launcher)
```
Serve it (not file://) so HTMX can fetch the partials.

### Pages (8 storyboard panels)
Storyboard 1 — student gets help on a missed question:
- `login.html` (UC-02) — illustrated trail hero + sign-in, error state via HTMX
- `subjects.html` (UC-01) — choose a subject + activities with waypoints
- `quiz.html` (UC-10) — question, trail, confidence check-in, "Not quite!" offer
- `tutor.html` (UC-10/11) — AI tutor chat, one hint at a time, star-companion avatar
- `quiz-retry.html` (UC-10) — try again → "Correct!"

Storyboard 2 — teacher reviews progress and shares a report:
- `teacher-review.html` (UC-03) — skill gaps, learning barrier, score-trend chart
- `teacher-report.html` (UC-04) — report builder form + live preview, save/email
- `parent-report.html` (UC-03/04) — plain-language report + Download PDF

### Supporting files
- `index.html` — screen index / launcher (maps every panel to its use case)
- `static/css/brightstart.css` — the whole "Bright Trail" design system (tokens at top)
- `partials/` — 5 HTMX fragments: `login-error`, `quiz-notquite`, `quiz-correct`,
  `tutor-reply`, `report-saved`
- `README.md` — run steps, HTMX interaction table, Django mapping, design/HCI notes

### HTMX interactions wired
- Login → Log in → shows general error (`login-error.html`)
- Quiz → Check my answer → "Not quite!" (`quiz-notquite.html`)
- Retry → Check my answer → "Correct!" (`quiz-correct.html`)
- Tutor → Send / Another Way → next hint appended (`tutor-reply.html`)
- Report → Save / Email Parent → confirmation (`report-saved.html`)
(Uses `hx-get` against static fragments since there's no server yet; these become
`hx-post` views in Django.)

## Verified

Rendered all screens headlessly in Chromium and reviewed them. Caught & fixed a
bug (report score bars were empty — fill spans were inline; added `display:block`).
Screenshots are in the scratch dir (temporary, not in the project).

## Possible next steps (not started)

- Optional extra screens for fuller feature coverage: gamified student home/mission
  hub, the "My Interests" questionnaire, account page.
- Tighten inline fraction rendering (`½ + ¼` slash is a little wide).
- Sprint 4: scaffold the Django project and port pages/partials.
- (Earlier) Canva reference-image generation hit a quota cap at 4/8 images; the
  coded prototype superseded that and is the real deliverable.

## Key source docs (in parent folder `../`)

- `FirstSemesterCapstone.docx` — all sprint deliverable requirements
- `Develop AI-powered, gamified learning Intervention for K-12.docx` — project vision
- `Sprint 1 Business Requirements.docx` — functional/nonfunctional reqs + use cases
- `Brightstart System Diagram.{docx,pdf}` — architecture (presentation/app/data layers)
- `Use Case Stories and Descriptions.odt`, `UseCaseStoriesAndDescriptions` — UC text
