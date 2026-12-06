# Debug GYM

[![Product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/workflows/product.yml/badge.svg)](https://github.com/team-ok-ITPD/team-OK-itpd/actions/workflows/product.yml)
[![Documentation site](https://github.com/team-ok-ITPD/team-OK-itpd/actions/workflows/pages.yml/badge.svg)](https://team-ok-itpd.github.io/team-OK-itpd/)

**Debugging practice inside a real course.** Debug GYM works like Moodle and
LeetCode together, but for finding and fixing bugs: professors assign buggy
programs to their groups, students fix them in VS Code in the browser, and the
server checks every fix with tests that students cannot change.

Built by Team 02 for the ITPD course at Innopolis University.

![A student's fix passes the server check in browser VS Code](docs/images/student-vscode.png)

## Contents

- [Why Debug GYM](#why-debug-gym)
- [Features](#features)
- [Quick start](#quick-start)
- [Demo data](#demo-data)
- [Configuration](#configuration)
- [Running it for real users](#running-it-for-real-users)
- [How it works](#how-it-works)
- [Running the tests](#running-the-tests)
- [Repository map](#repository-map)
- [Documentation and reports](#documentation-and-reports)
- [Known limits](#known-limits)
- [Team, contributing and license](#team-contributing-and-license)

## Why Debug GYM

Most programming courses teach students to write code, but not to find and fix
defects in code that already exists. Debug GYM gives a course one place for
that practice: real bugs, real tests, a real debugger, deadlines and results the
professor can export.

The project began as a debugging engine for anyone. After Customer feedback in
Week 5 it became a course tool, and from Week 7 group assignments became its
core. The [decision record](docs/decisions.md) has the full history.

## Features

Debug GYM has three roles. Each one signs in at the same page and lands on its
own dashboard.

### Administrators

- Create teacher, student and administrator accounts, or import students from a
  CSV file.
- Create teaching groups with a course name and one teacher, and manage which
  students belong to each group.
- Optionally send invitation and access-link emails (Gmail SMTP supported).

### Professors

- See their groups and students.
- Build an exercise catalog: private exercises, public ones, and a shared
  library where other professors' exercises are copied before being assigned.
- Create exercises three ways:
  - **upload** a project ZIP, with a separate ZIP of hidden tests;
  - **author** the project in browser VS Code and press **Save project**;
  - **generate** one with AI from a short topic, using their own API key or the
    platform's key (OpenAI or OpenRouter). Before the exercise is saved, its
    tests run in Docker, and at least one hidden test must fail on the buggy
    code.
- Keep **visible sample tests** (students see them) apart from **hidden tests**
  (they run only on the server).
- Assign an exercise to a group with an optional deadline, close it early, see
  each student's result, **grade** each counted submission with feedback, and
  **export the results and grades as CSV**.
- Get an optional AI review after the deadline that flags suspicious
  submissions. Its findings are advice only.

![Professor results after closing an assignment](docs/images/professor-results.png)

### Students

- A dashboard with their groups, pending assignments and recent grades.
- **Browser VS Code** for each exercise, with the Python debugger and two
  buttons: **Test** runs the sample tests, **Submit** sends the fix for the
  server check. Students who prefer their own VS Code can get a code to
  connect it instead.
- Resubmit until the deadline; see test results, grades and feedback.
- Practice on public bugs (never graded), keep copies in **My workspace**, and
  write private bugs of their own.

![Student dashboard](docs/images/student-dashboard.png)

### Safe checking

Every submission runs in a fresh, locked-down Docker container: no network,
read-only files, limited memory, CPU and processes, and a 35-second limit. A
queue runs two checks at a time and turns requests away after a short wait, so
one endless loop cannot block a whole group. Python and JavaScript exercises
are checked automatically.

## Quick start

This runs Debug GYM on your own computer with demo data in about five minutes.

You need:

- **Python 3.10 or newer** (`python3 --version`, or `py --version` on Windows);
- **Docker** running (Docker Desktop on Windows and macOS), for VS Code and the
  server checks;
- **Git**, a modern browser and free port 8000.

1. Get the code:

   ```bash
   git clone https://github.com/team-ok-ITPD/team-OK-itpd.git
   cd team-OK-itpd
   ```

2. Build the VS Code image once (and again after the extension changes):

   ```bash
   docker build -t debug-gym-v2-ide app/v2/ide
   ```

3. Start the site with demo data:

   ```bash
   cd app/v2/debug_gym
   python3 run.py --demo
   ```

   On Windows use `py run.py --demo`. The launcher creates a `.venv` folder,
   installs the dependencies, prepares the database, adds the demo data,
   starts the server and opens `http://127.0.0.1:8000/`.

4. On the sign-in page, press **Sign in as Admin**, **Sign in as Professor** or
   **Sign in as Student**. These quick buttons appear only in development mode.

Press `Ctrl+C` in the terminal to stop. Other launcher options: `--port 8001`,
`--no-browser` and `--test` (runs the test suite). The
[setup guide](docs/setup.md) covers more detail.

## Demo data

`run.py --demo` adds the demo data the first time and keeps it afterwards. You
can also manage it yourself from `app/v2/debug_gym/`, inside the activated
`.venv`:

```bash
python manage.py seed_demo             # add the demo data once
python manage.py seed_demo --reset     # delete it and add it again
python manage.py seed_demo --delete    # delete it only
python manage.py seed_demo --no-verify # skip running tests in Docker
```

Every demo account ends in `@demo.debuggym.test` and uses the password
`demo-pass-123`, for local use only. `--reset` and `--delete` touch only demo
data. The demo includes:

- an administrator, two professors and eight students;
- four groups, one of them archived;
- open, submitted, graded, missed and withdrawn assignments;
- a bug with hidden tests, a public bug copied into a student's workspace, and
  an AI review with one flagged submission.

Test counts come from really running each bug's tests in the
`debug-gym-v2-ide` image. Without Docker the command still works but records no
test counts.

## Configuration

Settings come from environment variables. The defaults suit a local run.

> The settings do **not** read a `.env` file by themselves. Either export the
> variables in the shell or service that starts Django, or point
> `DJANGO_ENV_FILE` at a private file outside the repository. Never commit a
> key or password.

| Variable | Default | What it does |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | development placeholder | Signing key. Set a long random value anywhere but your own machine. |
| `DJANGO_DEBUG` | `1` | Development mode. Use `0` for real users; demo sign-in is then off. |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,host.docker.internal` | Host names the site answers to. |
| `DEBUG_GYM_SITE_URL` | `http://localhost:8002` | Public address of the site, used in links from VS Code. |
| `DEBUG_GYM_IDE_SERVER_URL` | `http://host.docker.internal:8002` | How VS Code containers reach the site. In development the running port is used. |
| `DEBUG_GYM_IDE_IMAGE` | `debug-gym-v2-ide` | Image for professor VS Code and server checks. |
| `DEBUG_GYM_STUDENT_IDE_IMAGE` | `debug-gym-v2-ide` | Image for student VS Code. |
| `DEBUG_GYM_WORKSPACES_DIR` | `workspaces` next to `manage.py` | Where VS Code project folders are kept. |
| `DEBUG_GYM_AGENT_PROVIDER` | `platform` | Platform AI provider: `platform`, `openai` or `openrouter`. |
| `DEBUG_GYM_AGENT_KEY` | empty | Platform AI key. Professors can also save their own key in **Settings**. |
| `DEBUG_GYM_AGENT_URL` | OpenAI chat completions | AI endpoint, for example OpenRouter's. |
| `DEBUG_GYM_AGENT_MODEL` | `gpt-4.1-mini` | AI model name. |
| `DJANGO_ENV_FILE` | not set | Path to a private environment file, such as email settings. |

Email settings are listed in
[app/v2/debug_gym/.env.example](app/v2/debug_gym/.env.example) and explained in
[Gmail deployment](docs/admin-workflows.md#gmail-deployment). Personal AI keys
are stored encrypted with a key file, `.agent-encryption-key`, that is created
next to `manage.py` and ignored by Git.

## Running it for real users

The quick start is a development setup. Before real students use it:

- set `DJANGO_DEBUG=0`, a real `DJANGO_SECRET_KEY` and your `DJANGO_ALLOWED_HOSTS`;
- run Docker on the server and build the `debug-gym-v2-ide` image there;
- set `DEBUG_GYM_SITE_URL` and `DEBUG_GYM_IDE_SERVER_URL` to the server's
  addresses;
- run the review worker next to the web server, from `app/v2/debug_gym/`:
  `python manage.py review_due_assignments` (it checks every 30 seconds);
- keep `db.sqlite3`, the workspaces folder and `.agent-encryption-key` backed
  up together.

See [deployment](docs/deployment.md) for the full steps.

## How it works

- **Website:** one Django 5.2 application with a SQLite database in
  `app/v2/debug_gym`. Apps: `accounts`, `admin_panel`, `professor`, `student`,
  and `core` for shared models and services.
- **VS Code:** each student or professor session starts its own code-server
  container from `app/v2/ide`. The Debug GYM extension in that image adds the
  Test, Submit and Save project buttons and talks to the website.
- **Checks:** each submission runs once more in a separate, locked-down
  container with both the sample and hidden tests, and only that result counts.

More detail is in [architecture](docs/architecture/README.md) and
[ADR-004](docs/architecture/adr/ADR-004.md) on isolated checking.

## Running the tests

From `app/v2/debug_gym/`, with the dependencies installed:

```bash
python manage.py test                                   # Django tests
node --test professor/frontend-tests/*.test.cjs         # catalog page tests
(cd ../ide/vscode-extension && node --test test/*.test.js)  # extension tests
```

The real Docker checks are skipped unless you ask for them, after building the
image:

```bash
DEBUG_GYM_DOCKER_TESTS=1 python manage.py test core.test_runtime_docker
```

[Product checks](.github/workflows/product.yml) runs all of these on every pull
request, and also builds the image and starts VS Code and the website.

## Repository map

```text
.
├── app/v2/debug_gym/   # the Django website (run.py, manage.py, apps, docs)
├── app/v2/ide/         # the VS Code image and the Debug GYM extension
├── docs/               # requirements, architecture, decisions, guides
├── reports/            # weekly course reports and evidence (weeks 1–10)
├── scripts/            # documentation and QR-02 evidence helpers
└── .github/            # CI workflows, issue forms, Dependabot
```

## Documentation and reports

- [Documentation site](https://team-ok-itpd.github.io/team-OK-itpd/) and its
  [index](docs/index.md)
- [Product vision](docs/product-vision.md) and
  [roles and access](docs/roles-and-access.md)
- [Teaching workflow](docs/teaching-workflow.md) and
  [administrator workflows](docs/admin-workflows.md)
- [Functional requirements](docs/functional-requirements/README.md) and
  [quality requirements](docs/quality-requirements/README.md)
- [Decisions](docs/decisions.md), [risks](docs/risks.md),
  [project plan](docs/project-plan.md) and [glossary](docs/glossary.md)
- [Changelog](CHANGELOG.md)

Weekly reports:
[1](reports/week-01/README.md) ·
[2](reports/week-02/README.md) ·
[3](reports/week-03/README.md) ·
[4](reports/week-04/README.md) ·
[5](reports/week-05/README.md) ·
[6](reports/week-06/README.md) ·
[7](reports/week-07/README.md) ·
[8](reports/week-08/README.md) ·
[9](reports/week-09/README.md) ·
[10](reports/week-10/README.md)

## Known limits

- **Grading:** Debug GYM stores the grade a professor enters; it does not
  calculate grades from test results.
- **One server:** SQLite and Docker on the same machine. There is no setup yet
  for several servers.
- **No telemetry:** v2 does not collect usage analytics or send monitoring data.
- **Quality targets:** the isolation and observability targets (QR-02, QR-06)
  and the usability target (QR-07) are not yet verified on a deployed system;
  see the [testing plan](docs/project-plan.md#quality-requirement-testing-plan).
  A local [QR-02 containment check](reports/week-10/qr02-containment.md) found
  no escape from the check container. With one runaway submission, other
  students still got results within about 6 s, but runaways stop after 35–37 s
  (the target is 30 s) and two at once make other students get "busy".
- **Languages:** automatic checks support Python and JavaScript only.

## Team, contributing and license

Team 02: [@adelazzi](https://github.com/adelazzi),
[@UTKANOS-RIBA](https://github.com/UTKANOS-RIBA),
[@Danashi11](https://github.com/Danashi11) and
[@qwxiae](https://github.com/qwxiae).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Debug GYM
is released under the [MIT License](LICENSE).
