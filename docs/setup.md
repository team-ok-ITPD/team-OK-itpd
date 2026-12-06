# Setup and run

This page sets up Debug GYM on your own computer for development or a demo. To
run it for real users on the university VM, follow
[deployment](deployment.md) after this page.

Debug GYM is one Django application in `app/v2/debug_gym/`. VS Code in the
browser and the server-side test checks run in Docker containers built from
`app/v2/ide/`.

## Prerequisites

- Git.
- Python 3.10 or newer (Django 5.2 requires it). Check `python3 --version`; on
  Windows use `py --version`.
- Docker running: Docker Desktop with the Linux engine on Windows and macOS, or
  Docker Engine on Linux. Check `docker version`. Without Docker the website
  still runs, but VS Code and automatic test checks do not.
- A modern browser, free port 8000 and an internet connection for the first
  install and image build.

Nothing is installed globally. The launcher keeps Django in a `.venv` folder
next to `run.py`, which Git ignores.

## Install and run

1. Clone the repository:

   ```sh
   git clone https://github.com/team-ok-ITPD/team-OK-itpd.git
   cd team-OK-itpd
   ```

2. Build the VS Code image. Rebuild it whenever `app/v2/ide/` changes, for
   example after the Debug GYM extension is updated:

   ```sh
   docker build -t debug-gym-v2-ide app/v2/ide
   ```

   On networks with a small MTU, such as some VPNs, add `--network host` if
   downloads stall.

3. Start the site with demo data:

   ```sh
   cd app/v2/debug_gym
   python3 run.py --demo
   ```

   On Windows use `py run.py --demo`.

The launcher creates `.venv`, installs `requirements.txt` (again only when that
file changes), applies the database migrations, adds the demo data, starts the
server and opens `http://127.0.0.1:8000/`. Press `Ctrl+C` to stop it.

| Option | Meaning |
| --- | --- |
| `--demo` | Add the demo data the first time; later runs keep it. Refused unless `DJANGO_DEBUG=1`. |
| `--port 8001` | Use another port when 8000 is busy. |
| `--no-browser` | Do not open the browser. |
| `--test` | Run the Django test suite instead of the server. |

Without `--demo` the launcher starts with an empty database and tells you when
no account exists yet.

## Demo data

The demo data comes from `manage.py seed_demo`. On the sign-in page, the
**Sign in as Admin**, **Sign in as Professor** and **Sign in as Student**
buttons sign in as Amina Admin, Karim Benali and Ali Mansour. The buttons
appear only while `DJANGO_DEBUG=1`.

Every demo account ends in `@demo.debuggym.test` and uses the password
`demo-pass-123`. Use these accounts only on your own machine.

From `app/v2/debug_gym/`, inside the activated environment:

```sh
python manage.py seed_demo             # add the demo data once
python manage.py seed_demo --reset     # delete it and add it again
python manage.py seed_demo --delete    # delete it only
python manage.py seed_demo --no-verify # skip running tests in Docker
```

`--reset` and `--delete` change only data that belongs to demo accounts. The
demo has an administrator, two professors, eight students, four groups (one
archived), assignments in every status, a bug with hidden tests and an agent
review with one flagged submission. Its test counts come from running each
bug's tests in the `debug-gym-v2-ide` image.

## Your own administrator

To start without demo data, create an administrator in the activated
environment:

```sh
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS or Linux
source .venv/bin/activate

python manage.py createsuperuser
```

Then sign in, open the **Administration** pages and create teachers, students
and groups. [Administrator workflows](admin-workflows.md) describes accounts,
the student CSV import and the optional access emails.

## Configuration

Settings come from environment variables; the defaults suit a local run. The
settings do not read a `.env` file by themselves. Export the variables in the
shell or service that starts Django, or set `DJANGO_ENV_FILE` to the absolute
path of a private file outside the repository. Values already in the
environment take precedence. Never commit a key or password.

| Variable | Default | Meaning |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | development placeholder | Signing key. Set a long random value anywhere but your own machine. |
| `DJANGO_DEBUG` | `1` | Development mode. `0` for real users; demo sign-in is then off. |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,host.docker.internal` | Comma-separated host names the site answers to. |
| `DJANGO_DEMO_LOGIN` | on while debugging | Shows the demo sign-in buttons. Never enable it on a public server. |
| `DJANGO_ENV_FILE` | not set | Absolute path of a private environment file to load. |
| `DEBUG_GYM_SITE_URL` | `http://localhost:8002` | Public address of the site, used in links from VS Code. |
| `DEBUG_GYM_IDE_SERVER_URL` | `http://host.docker.internal:8002` | How VS Code containers reach the site. In development the running port is used unless this is set. |
| `DEBUG_GYM_IDE_IMAGE` | `debug-gym-v2-ide` | Image for professor VS Code and server-side test checks. |
| `DEBUG_GYM_STUDENT_IDE_IMAGE` | `debug-gym-v2-ide` | Image for student VS Code. |
| `DEBUG_GYM_WORKSPACES_DIR` | `workspaces` next to `manage.py` | Root of all VS Code project folders. Existing learner files are never reset. |
| `DEBUG_GYM_AGENT_PROVIDER` | `platform` | Shared AI provider: `platform`, `openai` or `openrouter`. |
| `DEBUG_GYM_AGENT_KEY` | empty | Shared AI key. Professors can save their own key in **Settings**, which takes precedence. |
| `DEBUG_GYM_AGENT_URL` | OpenAI chat completions | AI endpoint. |
| `DEBUG_GYM_AGENT_MODEL` | `gpt-4.1-mini` | AI model. |
| `DEBUG_GYM_GENERATION_RULES_FILE` | `professor/generation-rules.md` | Rules sent with every exercise-generation request. |

Email settings are in
[`app/v2/debug_gym/.env.example`](../app/v2/debug_gym/.env.example) and
[Gmail deployment](admin-workflows.md#gmail-deployment). Personal AI keys are
encrypted with `.agent-encryption-key`, created next to `manage.py` and ignored
by Git; keep it with the database, because without it saved keys cannot be
read.

The database is `db.sqlite3` in `app/v2/debug_gym/`. Git ignores it.

## Grades

After an assignment's deadline or closure, the professor opens it, presses
**Grade** next to a student's counted submission and saves a grade and optional
feedback. The grade appears in the results table and in the CSV export, and
the student sees the grade and feedback on their results page. An administrator
can also correct a grade in the Django admin at `/django-admin/`.

## Local VS Code (prototype)

Students can also solve an exercise in desktop VS Code:

1. Build the extension and install it with **Extensions: Install from VSIX...**:

   ```sh
   python app/v2/ide/vscode-extension/package_vsix.py debug-gym.vsix
   ```

2. Set `debugGym.serverUrl` in VS Code user settings to the site address, such
   as `http://127.0.0.1:8000`.
3. On the exercise page choose **Get a code for local VS Code**. The code works
   once and expires after 10 minutes.
4. In VS Code, open the **Debug Gym** view, choose **Pull Exercise with Code**
   and enter the code. The extension creates the exercise folder and one Python
   environment with `pytest==8.4.2`. The code runs on the student's computer, so
   use this only for exercises you trust.
5. Use **Test** and **Submit**. The server's own check decides the result.

## Stop and reset

Stop the server with `Ctrl+C`. Your data stays in `db.sqlite3`.

- To start again from an empty database, stop the server, delete `db.sqlite3`
  and run the launcher again. This removes every local account and submission.
- To rebuild the environment, delete `.venv` and run the launcher again.
- VS Code containers are named `debug-gym-v2-ide-<id>` (students) and
  `debug-gym-ide-v2-…-author` (professors). They are replaced automatically
  when the image or the exercise changes; remove one with `docker rm -f <name>`
  only after saving its work.

## Checks

From `app/v2/debug_gym/`, inside the activated environment:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
node --test professor/frontend-tests/*.test.cjs
(cd ../ide/vscode-extension && node --test test/*.test.js)
```

The real Docker checks run only when asked, after building the image:

```sh
DEBUG_GYM_DOCKER_TESTS=1 python manage.py test core.test_runtime_docker
```

From the repository root, check the documentation:

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
npx --yes markdownlint-cli2@0.20.0 "**/*.md"
```

The **Product checks**, **Documentation site**, **Markdown check**, **Check
Links** and **Actionlint** workflows repeat these on every pull request.
Follow [CONTRIBUTING.md](../CONTRIBUTING.md) before opening one, and the v2
[style guide](../app/v2/debug_gym/docs/style-guide.md) for pages and styles.

## Build and preview the documentation

```sh
python -m mkdocs serve
```

Open the local address printed by MkDocs. The site is mounted under
`/team-OK-itpd/`. `site/` is generated output and must not be committed. The
**Documentation site** workflow deploys only from `main`.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `python` is not found on Windows | Use `py run.py`, or install Python from python.org and tick **Add python.exe to PATH**. |
| Python is too old | Install Python 3.10 or newer; the launcher stops with the version it found. |
| pip cannot install the dependencies | Check your network and run the launcher again; the install is recorded only after it succeeds. |
| Port 8000 is already in use | Stop the other program or run with `--port 8001`. |
| VS Code says the image is not built | Run `docker build -t debug-gym-v2-ide app/v2/ide` from the repository root. |
| VS Code or Submit says Docker is not running | Start Docker and retry; check with `docker version`. |
| The image build stalls on downloads | Retry with `docker build --network host -t debug-gym-v2-ide app/v2/ide`. |
| Submissions show "busy, try again" | Two checks are already running and others are waiting; retry after a few seconds. |
| `no such table` or a migration error | Run `python manage.py migrate` in the activated environment. |
| `--demo` refuses to run | `DJANGO_DEBUG` is set to something other than `1`. Unset it for local use. |
| The demo buttons are missing | The demo data is missing or debugging is off; run `python manage.py seed_demo` with `DJANGO_DEBUG=1`. |
| Broken environment after a Python upgrade | Delete `.venv` and run the launcher again. |

## Verification record

On 2026-12-06 a fresh clone of the `handoff` branch on Linux (Python 3.14.4,
Docker 29.1.3) built the image with the command above, and
`python3 run.py --demo` installed the dependencies, added the demo data and
served a sign-in page with all three demo buttons. A second `--demo` run kept
the data. An empty database without `--demo` printed the no-account hint. This
is a team check, not Customer acceptance. Record later checks here with the
date, operating system, Python version and what was confirmed.

Earlier records in this file's history describe the legacy prepared-exercise
catalog, which was removed before the handoff; they remain in Git history and
the `v0.4.0` release.
