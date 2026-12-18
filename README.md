# BrightStart

An AI-powered, gamified K-12 learning intervention (reading, comprehension, math)
for students, teachers, and parents. CSIS 474 Capstone, Fall 2026.

Built with **Django + HTMX**.

## Repo layout

```
brightstart/                  ← repo root: project docs
├── README.md
├── docs/
│   └── gui/                  ← Sprint 3 GUI: storyboards, design notes
└── brightstart/              ← the Django project (all code lives here)
    ├── manage.py
    ├── requirements.txt
    ├── .env.example          ← copy to .env (never commit .env)
    ├── config/               ← settings.py, urls.py, wsgi.py
    ├── accounts/             ← User (custom), School, ParentStudent, StudentInterest
    ├── learning/             ← screens + Subject, Lesson, Quiz, Question, QuizAttempt…
    ├── reports/              ← ProgressReport
    ├── tutor/                ← TutorSession, TutorMessage, TutorOutcome, AITutor service
    ├── templates/
    │   ├── base.html         ← shared <head>, HTMX, CSRF
    │   ├── includes/         ← headers, footer, reusable bits
    │   ├── learning/         ← one template per screen
    │   └── partials/         ← HTMX fragments returned by hx-post views
    └── static/css/brightstart.css   ← "Bright Trail" design system
```

## Run it locally

```bash
cd brightstart                      # the inner Django folder
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # then set DJANGO_SECRET_KEY (command is in the file)
python manage.py migrate
python manage.py createsuperuser    # optional: log in at /admin/ to add data
python manage.py runserver
```

> **Upgrading an older checkout?** BrightStart now uses its own user model
> (`accounts.User`). Delete your old `db.sqlite3` before running `migrate`.

Open http://127.0.0.1:8000/ for the screen index, which links every storyboard screen.

## Run the tests

```bash
python manage.py test
```

## Screens

| URL | Screen | Use case |
|-----|--------|----------|
| `/login/` | Log in | UC-02 |
| `/subjects/` | Choose a subject | UC-01 |
| `/quiz/` | Miss a question → "Not quite!" | UC-10 |
| `/tutor/` | AI tutor, one hint at a time | UC-10, UC-11 |
| `/quiz/retry/` | Try again → "Correct!" | UC-10 |
| `/teacher/review/` | Review a student | UC-03 |
| `/teacher/report/` | Generate a report | UC-04 |
| `/parent/report/` | Parent reads the report | UC-03, UC-04 |

The screens currently show the Sprint 3 prototype content. The HTMX endpoints in
`learning/views.py` return fixed fragments and are marked `TODO` where real logic goes.
