# Deployment

This runbook deploys one reviewed commit of Debug GYM to staging and then
production on the university VM. The VM is reachable only from the university
network. Its real IPv4 address, credentials and environment values belong in
the private Moodle submission or on the VM, never in this repository.

Use [Setup and run](setup.md) for prerequisites, the image build, configuration
variables and checks. This runbook adds only the environment mapping and the
release procedure.

## Environments

| Environment | Location | Purpose | Configuration |
| --- | --- | --- | --- |
| Development | A contributor's machine | Implement and run checks | Shell variables or a private `DJANGO_ENV_FILE`; demo data allowed |
| Integration | GitHub Actions | Run the Django, extension and real Docker checks, build the VS Code image and start the site on pull requests and `main` | Workflow values and no deployment secrets |
| Staging | University VM, staging port | Rehearse the exact release candidate and run deployed tests | Its own systemd unit, environment file, checkout, database and workspaces folder |
| Production | University VM, production port | Serve the Customer | `debug-gym.service` with `/etc/debug-gym.env`, readable only by the service account |

Staging and production may share the VM and the Docker engine, but each has its
own checkout, `db.sqlite3`, `DEBUG_GYM_WORKSPACES_DIR`, `.agent-encryption-key`,
port and environment file. Neither reuses the other's secrets or data. No
staging unit for the v2 site is recorded in this repository yet; record its
unit name and port here when it is created.

## VM Access

1. In the university portal, recreate the team's VM when required and set the
   deployment account password through the portal.
2. Connect from a campus machine or another machine already on the university
   network: `ssh <deployment-user>@<university-vm-ipv4>`.
3. Confirm the checkout contains no environment file or private key tracked by
   Git (`git status --ignored` lists them as ignored, not as changes).
4. Keep the real addresses in the private Moodle submission. Use
   `<university-vm-ipv4>` in shared instructions and evidence.

## Configuration

Each environment needs, outside the checkout and readable only by the service
account:

- an environment file with at least `DJANGO_DEBUG=0`, its own long random
  `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DEBUG_GYM_SITE_URL` and
  `DEBUG_GYM_IDE_SERVER_URL` set to that environment's addresses, and
  `DEBUG_GYM_WORKSPACES_DIR` pointing at its own folder;
- optionally the shared AI settings (`DEBUG_GYM_AGENT_PROVIDER`,
  `DEBUG_GYM_AGENT_KEY`, `DEBUG_GYM_AGENT_URL`, `DEBUG_GYM_AGENT_MODEL`), with a
  different key per environment where possible;
- optionally the private mail file described in
  [Gmail deployment](admin-workflows.md#gmail-deployment).

All variables are explained in [Setup and run](setup.md#configuration). The
current production unit and its private mail drop-in are described in
[Gmail deployment](admin-workflows.md#gmail-deployment); read the exact start
command on the VM with `systemctl cat debug-gym.service` before changing it.

With `DJANGO_DEBUG=0` Django does not serve CSS and JavaScript itself. Run
`python manage.py collectstatic --noinput` after each update and serve the
`staticfiles` folder from the web server in front of the site, or the pages
load without styles.

The review worker, `python manage.py review_due_assignments`, must run beside
each site with the same environment file; it checks every 30 seconds for
assignments whose AI review is due. Run it as a second systemd unit next to the
site's unit.

Do not put passwords, tokens, API keys, the VM address or environment-file
contents in Git, command history, screenshots or CI logs.

## Telemetry Pipelines

The current product sends no analytics events and exposes no operating signal.
The [analytics plan](analytics.md) and the [observability plan](observability.md)
describe the pipelines built for the legacy prepared-exercise catalog, which was
removed before the handoff. No deployment of their OpenPanel or OpenObserve
backends, scopes or dashboards is recorded in this repository, so there are no
dashboards to hand over. Adding telemetry to the v2 site is open work.

## Manual Deployment

1. Choose the release commit from a green `main` run and record its full hash
   and tag.
2. On the VM, in the staging checkout, fetch and check out that exact commit.
3. Rebuild the VS Code image from that checkout:
   `docker build -t debug-gym-v2-ide app/v2/ide`.
4. In `app/v2/debug_gym/`, with the staging virtual environment, install
   `requirements.txt`, then run `python manage.py migrate --noinput` and
   `python manage.py collectstatic --noinput` with the staging environment
   file loaded.
5. Restart the staging site and worker units, then verify staging as below,
   using an environment variable such as `$STAGING_URL` rather than writing the
   address into evidence.
6. Back up production's `db.sqlite3`, workspaces folder and
   `.agent-encryption-key` together.
7. Repeat steps 2–5 in the production checkout with the same commit and the
   production environment file, and restart `debug-gym.service` and the
   production worker.
8. Do not rebuild from a different commit between staging and production.

The image tag is shared by both environments on one Docker engine, so build it
once from the release commit. The product CI has no deployment job because
GitHub-hosted runners cannot reach the university network. A team member
performs every deployment manually.

## Verification

After each environment starts, check the core teaching task from a campus
machine:

1. The sign-in page loads with styles.
2. A professor assigns an exercise to a test group.
3. A test student opens it in browser VS Code, runs **Test**, fixes the code
   and presses **Submit**; the server check reports every test passed.
4. The professor closes the assignment, the result appears in the results
   table, and a grade saved with **Grade** appears in the CSV export.
5. Record the release tag, commit, date and checks without the real address.

A release is deployable only when the complete task succeeds. A failed Customer
acceptance test alone does not trigger a rollback; record it as a limitation in
the handoff record and keep the release available until the planned shutdown.

## Rollback

1. Stop the failed site and worker without deleting the database, workspaces
   folder or key file.
2. Check out the previous release tag in that checkout, rebuild the image from
   it and reinstall its requirements.
3. If the failed release applied migrations, restore the database backup taken
   before it instead of migrating backwards.
4. Restart the units and repeat the verification above.
5. Record the failed commit, the observed failure and the restored release in
   the weekly report. Do not retry production until a corrected commit has
   passed staging.

After the handoff and any exam demonstration, shut down the VM as the course
requires.
