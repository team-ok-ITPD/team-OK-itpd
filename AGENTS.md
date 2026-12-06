# Agent Instructions

Read the applicable rule through [the course SKILL.md](https://github.com/inno-itpd/itpd/blob/main/SKILL.md) before changing a course deliverable.

## Repository Layout

- `app/v2/debug_gym/` is the Django product: `accounts`, `admin_panel`, `professor`, `student` and `core` (Docker runtime, verification, VS Code sessions), with `templates/`, `static/`, `run.py` and its own `docs/`.
- `app/v2/ide/` is the VS Code image (`debug-gym-v2-ide`) and its `vscode-extension/`.
- `docs/` holds maintained requirements, architecture, plans and terminology.
- `reports/week-NN/` holds that week's evidence and AI disclosure.
- `scripts/` holds documentation and evidence helpers, such as the QR-02 containment check.
- `.github/` holds CI and issue forms. `site/` is generated and ignored.

## Configuration

- [docs/configuration-plan.md](docs/configuration-plan.md) is the maintained
  inventory of repository configuration; read it when a change affects builds,
  checks, environments, releases or agent context.

## Checks

- In `app/v2/debug_gym/`, install `requirements.txt` and run `python manage.py check`, `python manage.py makemigrations --check --dry-run` and `python manage.py test`; Product checks CI repeats them.
- Run `node --test professor/frontend-tests/*.test.cjs` there, and `node --test test/*.test.js` in `app/v2/ide/vscode-extension/`.
- For runtime or image changes, build `docker build -t debug-gym-v2-ide app/v2/ide` and run `DEBUG_GYM_DOCKER_TESTS=1 python manage.py test core.test_runtime_docker`; the CI container job does the same and starts the site.
- Install `requirements-docs.txt` and run `python -m mkdocs build --strict`; Documentation site CI repeats it.
- Run `npx --yes markdownlint-cli2@0.20.0 "**/*.md"`; Markdown check CI repeats it.
- Check Links CI uses Lychee over the repository; external checks need network.
- Run `git diff --check`. Green tests alone do not establish browser UI, SSH, Customer acceptance or quality-target compliance.

## Conventions

- Follow `CONTRIBUTING.md`: Conventional Commits, a `<task-number>-<slug>` branch, one task closed per PR and review by someone other than the author.
- Python uses four spaces and snake_case; frontend code is plain HTML/CSS/JavaScript. Preserve LF in shell scripts.
- Keep identifiers and anchors stable; distinguish required behavior from observed evidence.
- Preserve Customer criteria unless a genuine decision authorizes a change. Never invent approval or a completed test.
- Do not overwrite or reset a user's `db.sqlite3`, workspaces folder or `.agent-encryption-key` without the user's instruction; use a scratch copy for tests.
- Disclose AI assistance in the current week's report.

## Files An Agent Must Not Edit

- `.env` and local credentials: the owner configures them; use `.env.example` for non-secret examples.
- `.git/` and `site/`: Git and the documentation builder own these outputs; change source and regenerate instead.
- `reports/week-01/`, `reports/week-02/`, `reports/week-03/`: preserve historical evidence; a team-authorized factual correction retains its date and never invents earlier approval or verification.
- `docs/decisions.md`: a member recording a real Customer decision verifies its source; agents must not invent verdicts or rewrite old decisions.
- Released changelog sections and release tags: the release owner handles corrections; ordinary changes go in `[Unreleased]`.
