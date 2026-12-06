# Teaching Workflow

This page records the requested v2 professor workflow and its local review
status on 2026-12-03. The source is the project owner's instructions in the
development chat. Customer decision records retain their own sources.

## Current Iteration

| Capability | Local implementation |
| --- | --- |
| Groups and students | The professor sees only administrator-assigned groups and their members. A separate free-text course field is editable only by administrators. |
| Assigning an exercise | Another author's public exercise becomes an owned private copy including both test suites and configuration, with a source link. Active unreviewed owned assignments are updated; reassigning a closed/reviewed exercise archives the old round and starts a new one. Only active owned groups can receive assignments. |
| Deadline | Optional, entered in UTC and stored independently for each exercise/group assignment. Reassigning an active, unreviewed owned exercise updates that group's assignment. Legacy multi-group records are split with submission history retained. |
| Result availability | After the deadline or manual closure. Without a deadline, manual closure is required. |
| Result table | Student full name, email and best verified test counts. Missing counts show Awaiting verification. |
| CSV export | The same availability and access checks apply to the downloadable result table. |
| Grading | After results open, the owning professor grades each student's counted submission with optional feedback. The grade is stored as entered, never calculated, appears in the CSV export's Grade column and is shown to the student. Withdrawn assignments cannot be graded. |
| Exercise catalog | Live title search with independent availability (all/public/private) and owner (all/my/others) filters. Cards show owners and link to exercise details. Only the opened exercise page has Assign to a group, with an owned-group/optional-deadline dialog. Filtering remains scoped on the server. Owners can publish and unpublish; other authors' public exercises remain read-only. |
| Project import | ZIP only, limited to 5 MB compressed, 5 MB expanded and 100 text files, checked on the server. Title, language and project are required; description and difficulty are optional. The entry file is detected when unambiguous. |
| Creation from a group | Upload and generation use separate keyboard-accessible tabs. Saves a private exercise and its assignment together, then returns to that group. Validation errors keep the relevant tab open. |
| Environment configuration | An optional UTF-8 Dockerfile up to 50 KB is stored with the exercise. It must contain FROM. Dockerfile upload replaces Compose upload; legacy stored Compose text is retained separately. Uploaded Dockerfiles are not built or executed yet. |
| Generation | A prompt, Python or JavaScript, visible sample count (default 3) and hidden verification count (default 5). The configured MD rules are read for every request. Both counts are checked through actual container runs, and at least one hidden test must fail on the buggy program. No reference solution is generated or stored. |
| Test visibility | Public source/sample files and backend-only hidden test files are stored separately. ZIP import has separate project/sample and hidden-test uploads. Student pages, browser workspaces and local VS Code pairing receive only visible files. Submission runs both suites; counts are authoritative server results. |
| Personal API key | Professor settings stores an encrypted personal key and provider choice (OpenAI, OpenRouter or the platform provider). An empty personal key uses both the internal platform key and its configured provider. |
| Suspicion analysis | A worker reviews every submitted attempt once after the deadline, or after manual closure for an assignment without a deadline. Advisory findings appear beside the student and in CSV. |
| Browser VS Code | Reuses code-server and the Debug GYM extension from the original app. Professors save project snapshots; students submit source for server verification. |
| Verified results | Python uses pytest and JavaScript uses Node's test runner in fresh, network-isolated temporary containers. Open student pages poll their own result every three seconds. |

Closing requires explicit confirmation. Withdrawing an assignment removes
student access and retains submissions/results in the professor's archive;
it does not delete the exercise or change another group's assignment.

The November 27 migration splits existing multi-group assignments and preserves
attempts for each group's students. Completed review records are copied to avoid
repeating a provider request for historical work. Historical migration files keep
the removed field's definition so existing databases can be upgraded.

## Local Setup

Follow [Setup and run](setup.md): build `app/v2/ide` with tag
`debug-gym-v2-ide`, then start the site with `run.py` or install
`app/v2/debug_gym/requirements.txt`, run the migrations and run the Django
server.

Run this separate worker from `app/v2/debug_gym` alongside the web server.

```sh
python manage.py review_due_assignments
```

It checks due assignments every 30 seconds. `--once` performs one sweep.
A unique database record claims each assignment before its single provider
request. Missing credentials leave the assignment pending. Provider errors
record a failed attempt without an automatic repeat. An interrupted running
attempt requires operator inspection because the remote request may have
completed. Deadlines cannot be changed after a review is claimed.

Use `python manage.py seed_teaching_demo --teacher teacher@debuggym.local` to
add named demonstration data. Existing accounts and exercises are retained.
The command verifies demo submissions with Docker, then writes the new demo
logins to the ignored `app/v2/debug_gym/DEMO_ACCOUNTS.md`.

## Agent Configuration

| Environment variable | Purpose |
| --- | --- |
| `DEBUG_GYM_AGENT_KEY` | Internal fallback key, available to both web process and review worker. |
| `DEBUG_GYM_AGENT_PROVIDER` | Shared provider: `platform` (default, configured URL), `openai`, or `openrouter`. Personal credentials take precedence. |
| `DEBUG_GYM_AGENT_URL` | Server-controlled Chat Completions endpoint, defaulting to OpenAI. |
| `DEBUG_GYM_AGENT_MODEL` | Provider model name, defaulting to `gpt-4.1-mini`. |
| `DEBUG_GYM_GENERATION_RULES_FILE` | Generation rules MD; defaults to `app/v2/debug_gym/professor/generation-rules.md`. Missing/empty/oversized rules fail before any provider request. |
| `DEBUG_GYM_IDE_IMAGE` | Professor workspace and server-side test image, defaulting to `debug-gym-v2-ide`. |
| `DEBUG_GYM_STUDENT_IDE_IMAGE` | Student code-server image, defaulting to `debug-gym-v2-ide`. Rebuild it after extension changes. |
| `DEBUG_GYM_SITE_URL` | Browser-facing platform URL. |
| `DEBUG_GYM_IDE_SERVER_URL` | Platform address reachable from the VS Code container. |

Personal API keys use Fernet encryption. Preserve the ignored
`app/v2/debug_gym/.agent-encryption-key` alongside database backups. Without that
key file, stored personal keys need to be entered again. Provider failures are
reported without echoing tokens or the provider response body.

The same [Chat Completions API contract](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)
is used for generation and review. A configured compatible provider must support
JSON object responses. Generated files are validated as untrusted projects.

Personal OpenAI keys route to OpenAI. OpenRouter uses its documented
[Chat Completions endpoint](https://openrouter.ai/docs/api/api-reference/chat/send-chat-completion-request).
For OpenRouter, a model without a provider prefix receives `openai/`.
The platform-provider option preserves the server-configured endpoint and model.
Selecting a personal provider never routes the internal platform key to it.
Saved personal endpoint/model overrides are honored by the professor flow.
Custom endpoints use the public-HTTPS validation and no-redirect transport shared
with student AI settings. Test saved connection sends a small explicit check;
generation and review do not use an arbitrary endpoint from the exercise prompt.

Visible test-function counts are detected from uploaded source. Parametrized or
dynamic manual tests may execute more cases than this static function count;
submission totals always come from the runner. Generated rules require simple
named test functions/calls to make requested and executed counts comparable.

## Verification And Limits

### Shared OpenRouter Key

Configure the private environment of both the Django v2 web service and review
worker, then restart both processes:

```text
DEBUG_GYM_AGENT_KEY=<set privately on the host>
DEBUG_GYM_AGENT_PROVIDER=openrouter
DEBUG_GYM_AGENT_URL=https://openrouter.ai/api/v1/chat/completions
DEBUG_GYM_AGENT_MODEL=<provider/model available to the key>
```

For systemd, use an `EnvironmentFile` outside the repository with mode `0600`.
Attach it to each relevant service through a drop-in, run
`systemctl daemon-reload`, and restart the services. Never put the real key in
a PR, command arguments, screenshots or logs. Django does not read the root
`.env` automatically; root Compose runs the legacy app. The explicit URL also
supports deployments predating the provider setting.

A user without a personal key uses the shared configuration automatically.
To switch an existing account to it, clear its personal key in Settings and save.
Saved personal credentials remain encrypted and take precedence. Verify the
connection from an account without a personal key after restarting.

A host receiving HTTP 403 even for the public OpenRouter models endpoint needs
a separate network/provider access investigation; a shared key cannot remove
that restriction.

### Observed Checks

Automated tests cover credentials, access, deadlines, retries, generation
validation, one-time scheduled reviews, result export and project imports.
A disposable runtime rehearsal used the updated extension's snapshot helper
inside actual code-server containers, saved an author project, submitted a
student fix, observed a server-computed 2/2 result and exported it after closure.
Separate real-container checks observed 0/1 before and 1/1 after a fix in both
Python and JavaScript.

On December 3, browser checks reproduced and fixed closed-round reassignment,
imported two real ZIP archives and assigned the resulting 3-visible/2-hidden bug.
Real Python and JavaScript containers observed 3/3 visible samples, 3/5 on the
buggy program and 5/5 after the fix. No hidden source appeared in student pairing
payloads, workspaces or pages. See [the professor demo steps](professor-demo.md).

The student image was rebuilt locally with extension 0.2.2. An actual student
browser workspace launched, ran three sample tests and reached the platform
from inside Docker. The shared extension preserves professor Save project,
including the private verification namespace but excluding connection metadata.

The provider integration has controlled-response and rule-file regression tests.
After the owner configured credentials on December 3, a live OpenRouter connection
check and actual generation through the professor form succeeded. The private
exercise contained three visible and five hidden tests: buggy code scored 3/8,
and an independently corrected candidate scored 8/8 in Docker. The candidate
was checked in memory and was not stored as a reference solution.

Per-exercise dependency installation and building uploaded Dockerfiles remain
outside this iteration. Both language runners use the common prebuilt image.
