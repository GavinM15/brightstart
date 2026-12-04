# BrightStart — GUI (Sprint 3)

Client-side interface for **BrightStart**, an AI-powered, gamified K-12
learning intervention platform. It covers the look, feel, and screen flow —
no back-end logic — built from the two project storyboards and wired with
**HTMX** so the screen-to-screen flows are clickable.

The file layout deliberately mirrors a **Django + HTMX** project so the Sprint 4
build is mostly a copy-into-place.

## Run it

Any static file server works. HTMX fetches HTML fragments from `partials/`, so
open it through a server (not `file://`):

```bash
cd BrightStart-GUI
python3 -m http.server 8000
# then visit http://localhost:8000/
```

Start at **`index.html`** (the screen index) or jump straight to
`login.html` and click through.

## Screens (from the storyboards)

Storyboard 1 — *Student gets help on a missed question*

| File | Panel | Use case |
|------|-------|----------|
| `login.html` | Log in | UC-02 |
| `subjects.html` | Choose a subject | UC-01 |
| `quiz.html` | Miss a question → "Not quite!" | UC-10 |
| `tutor.html` | Get help from the AI tutor | UC-10, UC-11 |
| `quiz-retry.html` | Try again → "Correct!" | UC-10 |

Storyboard 2 — *Teacher reviews progress and shares a report*

| File | Panel | Use case |
|------|-------|----------|
| `teacher-review.html` | Review a student | UC-03 |
| `teacher-report.html` | Generate a report | UC-04 |
| `parent-report.html` | Parent reads the report | UC-03, UC-04 |

## HTMX interactions (real fragment swaps)

| Trigger | Fragment served | Result |
|---------|-----------------|--------|
| Login → **Log In** | `partials/login-error.html` | Shows the general "doesn't match" error |
| Quiz → **Submit answer** | `partials/quiz-notquite.html` | "Not quite!" help offer |
| Retry → **Submit answer** | `partials/quiz-correct.html` | "Correct!" + Next Question |
| Tutor → **Send** / **Another Way** | `partials/tutor-reply.html` | Appends the next hint, one at a time |
| Report → **Save / Email Parent** | `partials/report-saved.html` | Save/email confirmation |

Because there's no server yet, the front end uses `hx-get` to pull static
fragment files. In Django these become `hx-post` endpoints that return the same
partial templates.

## How this maps to Django later

```
BrightStart-GUI/                ->  Django app
  static/css/brightstart.css    ->  static/css/brightstart.css   (unchanged)
  <page>.html                   ->  templates/<page>.html  (extend a base.html)
  partials/<frag>.html          ->  templates/partials/<frag>.html
                                     returned by small views on hx-post
```

The repeated header/nav blocks become one `base.html` with `{% block %}`s; each
page `{% extends %}` it. The `partials/` fragments are returned directly by views
for HTMX swaps.

## Design system & HCI notes — "The Bright Trail"

The identity is a **quest/trail through a bright learning world**: you move
along a path, waypoints unlock, and a **star companion (the AI tutor)** travels
with you. The design is grounded in BrightStart's actual subject matter — a
game-world adventure for struggling K-12 learners — rather than a generic
ed-tech template.

- **One brand, two registers.** Students get a warm, tactile storybook-adventure
  (sign-post surfaces with a flat offset shadow, the trail/waypoint device, the
  confidence check-in). Teachers and parents get a quiet, flat, legible register.
  The register split *is* the identity; the shared palette, star mark, and body
  type keep it one product.
- **Palette** (CSS custom properties at the top of `brightstart.css`): deep navy
  `--ink`, a confident `--blue` primary, sunrise gold `--sun` (CTAs, ink text on
  top), quest berry `--berry` (sparing), soft sky `--sky` student ground, cool
  off-white `--adult-bg` for teacher/parent. Green is reserved for success
  ("Correct!", mastered skills). Deliberately **not** the generic cream + one
  teal accent.
- **Type:** **Lexend** for all body/UI — a typeface engineered to improve reading
  proficiency, which is exactly this product's job. **Baloo 2** for display on
  student screens only (warm, rounded, adventure voice); adult screens stay
  Lexend-only.
- **Signature components:** the **trail/waypoint** progress device (used only
  where the content is a real sequence — the 8-question quiz, the activity list),
  and the **confidence check-in** ("Not sure yet / Getting it / I've got this")
  taken straight from the project brief.
- **HCI best practices applied:** skip-to-content link, always-visible keyboard
  focus rings, large (50px) touch targets, labelled form fields, `aria-live`
  regions for injected feedback, `role="radiogroup"` on the confidence picker,
  semantic landmarks, descriptive `aria-label` on the SVG hero and trend chart,
  `prefers-reduced-motion` honored, and a forgiving "Not quite → want help?"
  recovery flow instead of a punishing "wrong" state.
