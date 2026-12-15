# PlayMatch — Sports Matchmaking Platform

A complete sports matchmaking platform: discover players near you, see a
compatibility score for each one, join or create matches, build teams, chat
in match groups, find venues, rate players, and manage the platform as an
admin. Built as a clean Flask + SQLite project in the same style as
AlgoMind AI — application factory, blueprints, a services layer, CSRF and
session handling, and a pytest suite.

## Problem statement

Sports enthusiasts struggle to find players of a similar skill level, in
their city, free at the same time. Group chats and notice boards do not
match people, and most match-finding apps are either closed platforms or
static listings. PlayMatch matches players on sport, skill, city and
preferred time, then gives them the tools to actually play: match
organisation with organiser approval, teams, group chat, venues and
ratings — all backed by a real database.

## Features

| Area | What it does |
| --- | --- |
| Authentication | Sign up, log in, log out, forgot-password reset; PBKDF2 password hashing; session auth; blocked accounts cannot log in |
| Player profiles | Name, age, city, location, sports, skill (Beginner / Intermediate / Advanced), preferred time, bio, photo URL, match history |
| Player discovery | Search by name; filter by sport, city and skill; compatibility score with reasons |
| Matchmaking | Score 0–100: shared sports 50, same skill 20, same city 20, same time 10; recommended players on the dashboard |
| Match management | Create, edit and cancel matches; join requests approved or declined by the organiser; max players and skill requirements enforced |
| Teams | Create teams, invite players, join teams, remove members (captain only) |
| Communication | Match group chat and direct messages, refreshed automatically; notifications for invitations, join requests and messages |
| Venue discovery | Venue directory with sport, city, price and rating; directions open in Google Maps |
| Ratings and reviews | Rate players 1–5, write reviews, average rating on each profile; report a player |
| Dashboard | Upcoming matches, recommended players, invitations, statistics |
| Admin panel | Platform totals, block / unblock / remove users, cancel matches, review the report queue |
| Themes | Dark and light theme, saved in the browser |

## Technology stack

Python 3.10+, Flask, Flask-SQLAlchemy, SQLite, Jinja templates, vanilla
JavaScript, pytest. No frontend framework and no paid services are needed
to run it.

## Architecture

```
Browser (Jinja templates + JS)
   |  HTML forms and JSON over REST, with a CSRF token
Flask routes (blueprints)   validate the request, shape the response
   |
Services                    auth, matching, match, team, chat, validation
   |
SQLite (Flask-SQLAlchemy)   users, profiles, matches, teams, messages...
```

Two design decisions are worth explaining:

1. **The server owns the rules.** Join requests, approvals, team membership
   and ratings are checked on the server, so the browser cannot fake them.
2. **Compatibility is a pure function.** `services/matching_service.py`
   scores two profiles without touching the database, which makes it easy
   to test and to reuse for recommendations.

## Folder structure

```
playmatch/
  app.py                 application factory, CSRF, error handling
  config.py              settings from environment variables
  database/              db.py, models.py, seed.py
  services/              auth_service, matching_service, match_service,
                         team_service, chat_service, validation
  routes/                main, auth, player, match, team, chat, venue, admin
  templates/             one page per feature, plus shared macros
  static/                css, js, images
  tests/                 pytest suite
```

## Installation

Windows (PowerShell):

```powershell
cd playmatch
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

If PowerShell blocks activation, run
`Set-ExecutionPolicy -Scope Process RemoteSigned` first.

macOS or Linux:

```bash
cd playmatch
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | generated | Signs the session cookie |
| `SESSION_COOKIE_SECURE` | `0` | Set to `1` behind HTTPS |
| `DATABASE_URL` | `instance/playmatch.db` | Optional SQLAlchemy URL |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | empty | Google sign-in (not live without a real OAuth client) |
| `GOOGLE_MAPS_API_KEY` | empty | Maps (venues link out to Google Maps today) |
| `CLOUDINARY_URL` | empty | Profile pictures (photo URL field works today) |
| `FCM_SERVER_KEY` | empty | Push notifications (in-app notifications work today) |

Restart the app after editing `.env`.

## Running the application

```bash
python app.py
```

Open <http://127.0.0.1:5000>. The database is created on first start and
seeded with 12 players, 9 matches, 4 teams and 10 venues. This is Flask's
development server; use a production server such as Waitress or Gunicorn
if you deploy it.

Seeded login (admin): **aarav@example.com / Password123**

## API documentation

Success: `{"ok": true, "data": ...}`. Failure:
`{"ok": false, "error": "..."}`. Every `POST` needs the `X-CSRF-Token`
header (from the `csrf-token` meta tag) or a `csrf_token` form field,
together with the session cookie.

| Method and path | Body or query | Returns |
| --- | --- | --- |
| `POST /api/auth/register` | `{email, password, name, city}` | new user, 201 |
| `POST /api/auth/login` | `{email, password}` | user |
| `GET /api/auth/me` | | current user or null |
| `GET /api/players` | `?sport=&city=&skill=&q=` | players with score and reasons |
| `GET /api/players/<id>` | | player with score |
| `GET /api/matches` | `?sport=&city=` | open matches |
| `POST /api/matches` | `{title, sport, city, date, time, max_players, skill_required, ...}` | match, 201 |
| `POST /api/matches/<id>/join` | | participant, status `pending` |
| `GET /api/teams` | | teams with member counts |
| `GET /api/chat/match/<id>` | | messages |
| `POST /api/chat/match/<id>` | `{content}` | message, 201 |
| `GET /api/chat/user/<id>` | | direct messages |
| `POST /api/chat/user/<id>` | `{content}` | message, 201 |
| `GET /api/venues` | `?city=&sport=` | venues |
| `GET /api/notifications` | | notifications and unread count |
| `GET /api/admin/stats` | admin only | users, matches, open reports, blocked |

Status codes: 200, 201, 302 login redirect for pages, 400 invalid input,
401 not logged in, 403 CSRF / not admin, 404, 405, 413 too large, 500.

## Compatibility scoring

| Factor | Points |
| --- | --- |
| Shared sports (proportional to the share) | up to 50 |
| Same skill level | 20 |
| Same city | 20 |
| Same preferred playing time | 10 |

## Testing

```bash
python -m pytest
```

The tests use an in-memory database, so they need no network or key.
They cover registration and login (including duplicate email, wrong
password and CSRF), the matching formula, the landing page, login
redirects, player discovery, match creation and joining (including
double-join rejection), chat messages, venues and the admin gate.
They do not test the JavaScript.

## Security

Passwords are hashed with PBKDF2-HMAC-SHA256, state-changing requests
need a CSRF token, a Content Security Policy blocks inline scripts,
sessions are HTTP-only cookies, inputs are validated on the server, and
`.env` and the database are in `.gitignore`.

## Honest gaps

- Google sign-in, Google Maps, Cloudinary and Firebase Cloud Messaging
  are wired at the config level but are **not live** — they need real
  credentials in `.env`. Venues link out to Google Maps, profile photos
  accept a URL, and notifications work in-app.
- Chat refreshes by polling every 3 seconds, not over a WebSocket.
- Forgot-password resets directly in the app because no mail provider
  is wired; it never reveals whether an email has an account.
- There is no database migration tooling yet (Alembic); the schema is
  created from the models on first start.

## Pushing to GitHub

```powershell
cd playmatch
git init
git add .
git commit -m "Add PlayMatch — Flask sports matchmaking platform"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

Later updates:

```powershell
git add .
git commit -m "Update PlayMatch"
git push
```

## Future improvements

- Google OAuth sign-in and a real Maps embed
- WebSocket chat instead of polling
- Alembic migrations and browser tests
- Email verification and password-reset emails
