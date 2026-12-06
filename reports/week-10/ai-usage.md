# Week 10 AI usage

## 2026-12-06 app layout and styling (branch `ui-sidebar`)

**Tools:** Claude Code (Claude Opus 5.5), on the local branch `ui-sidebar`,
which the user will merge after the course; product code at the v1.0.0 tag is
unchanged. The user approved a preview before each part; the agent made no
commit.

**How it was used:** the agent replaced the separate administrator, professor
and student menus with one shared sidebar, unified the visible wording on
"exercise", "Exercise library" and "My workspace" (URLs, models and code names
are unchanged), and restyled the page content in `main.css` and `tokens.css`:
cards, stat tiles, tables, badges, form focus, empty states, alerts and a
short fade-in that respects reduced motion. Both exercise libraries now show
the same exercise card, styled as a small code window with the language,
difficulty, owner and the existing actions; the student library moved from a
table to these cards, and the professor cards keep the "Owner:" text the
Customer feedback test checks. It also versioned the tokens
import so browsers reload it after an update, and updated three student tests
for the new menu labels and the style guide for the new tokens.

**How it was checked:** all 312 Django tests and the 5 professor frontend
tests passed; pages for all three roles were viewed in a browser on a scratch
copy with demo data, including the narrow-screen menu; Markdown lint and
`git diff --check` passed. No usability test or Customer review of the new
look is claimed.

On the same day Claude Code drafted the Week 10 deviation lines, the
[sprint retrospective](sprint-retrospective.md) and the
[project reflection](reflection.md) from the project record and the team's
account of the Customer's acceptance; @adelazzi reviewed and approved them. No
Customer decision or threshold verdict was written.

## 2026-12-06 handoff preparation

**Tools:** Claude Code (Claude Opus 5.5), working on branch `handoff` at the
user's request. The user planned and approved each step and commits the
changes after their own review; the agent made no commit.

**How it was used:** the agent moved the code v2 still imported from
`app/adel_b` into v2, removed the legacy catalog and `app/adel_b`, rewrote the
product CI for v2 with a real Docker check, fixed `run.py --demo`, rewrote the
README with new screenshots, brought the QR-02 containment script into the
branch and adapted it to v2, and updated the setup, deployment, features,
architecture, configuration, AGENTS.md and changelog text. Requirement records
for removed capabilities received dated notes only; their wording and status
are unchanged.

After the user reported the Customer's acceptance at the 4 December demo day
and named the team's roles, the agent created issues
[#235](https://github.com/team-ok-ITPD/team-OK-itpd/issues/235) and
[#236](https://github.com/team-ok-ITPD/team-OK-itpd/issues/236) at the user's
request, added the professor grading page and the CSV Grade column with tests,
removed three scripts of the removed catalog, and drafted `handoff.md`, this
week's final report, the Sprint 10 and REL-10 entries, the UAT Sprint 10 rows
and the 1.0.0 changelog section. The acceptance is recorded as reported by the
team; the agent did not write a Customer decision, a reflection or a
retrospective.

At the user's request it also restyled the documentation site: the Material
for MkDocs theme with the app's colours, grouped navigation tabs, light and
dark modes, and a card-based home page; page content is unchanged apart from
the home page layout. The strict build and a local browser preview in both
modes were checked.

**How it was checked:** the v2 Django and Node tests passed locally,
including new grading tests, and the grading page was tried in a browser on a
scratch copy with demo data; the
opt-in Docker runtime test passed against the rebuilt `debug-gym-v2-ide`
image; a browser run covered professor and student flows with demo data; the
quick start was repeated from a fresh clone; and a QR-02 re-run matched the
recorded evidence. Markdown lint, the strict MkDocs build and
`git diff --check` were run on the final documentation.

**What worked:** small approved steps with a check after each one. Running
the quick start from a fresh clone exposed that `run.py` misread Django 5.2's
shell output, which was then fixed.

**What did not / not verified:** the new GitHub Actions workflow has not run
yet, nothing was deployed to the university VM, and no UAT run or threshold
verdict is claimed. The reflection, retrospective and Customer decision entry
are left to the team.

## 2026-12-04–05 deployed Gmail configuration and handoff preparation

At the user's request, OpenCode inspected the VM's existing systemd service
and installed an owner-supplied App Password in a restricted private mail file
outside Git. An additional systemd EnvironmentFile setting connected it to
the existing service without replacing the base environment file, application
checkout or database. The service restarted and returned an HTTP 302 login
redirect. STARTTLS and SMTP authentication succeeded directly and through
Django using the running service's environment; those checks sent no email.
The user subsequently confirmed inbox receipt of a real access-link message.
Password-link completion and subsequent sign-in remain unverified; this is
not a Customer UAT or handoff acceptance verdict.

OpenCode prepared a sanitized template, optional explicit private-file loading,
redacted SMTP diagnostics, regression tests and operator guidance under
[task #233](https://github.com/team-ok-ITPD/team-OK-itpd/issues/233).
The PR uses a separate worktree based on current main, preserving earlier
uncommitted local work. No secret, recipient identity, private VM address or
usable access token is included. Week 10 records this final-handoff work
as requested by the user; no earlier verification or approval is inferred.

On the PR checkout, 64 targeted Django tests and 11 root pytest tests passed.
Markdown lint passed for all 141 Markdown files, the strict MkDocs build
passed and `git diff --check` reported no whitespace errors. Mocked SMTP
tests do not establish delivery; the separate receipt claim above comes
from the user's confirmation.

## 2026-12-04 shared platform AI configuration

At the user's request, Codex configured the authorized shared OpenRouter key
outside Git and restarted the deployed web service. An account without personal
credentials resolved the shared key and endpoint; the site returned HTTP 200.
The provider still rejected requests from that host with HTTP 403, including
requests to its public models endpoint. Successful deployed generation is not
claimed. Codex added explicit shared-provider selection, fallback/precedence
regression tests and deployment instructions. No real credentials are committed.

## 2026-12-03 QR-02 containment check and exam preparation

Claude Code (Claude Opus 5.5) wrote `scripts/qr02_containment.py` at the
user's request, ran it against the local `debug-gym-ide` image and recorded the
[results](qr02-containment.md). It also drafted the final-exam pitch deck,
which is kept outside this repository. The product source was not changed.
No Customer decision, acceptance or QR-02 QRT-01 verdict is claimed.

## 2026-12-03 professor demo preparation

Codex pulled `main` before editing, reproduced closed-round assignment failure
in the browser and corrected it with archival preservation. It implemented
separate visible/hidden test storage, import, generation and workspace filtering;
added a versioned generation-rules MD, endpoint/model reuse and an explicit API
connection check; and added regression coverage. Browser checks imported real
ZIPs and assigned a demo bug. Real isolated Python and JavaScript runs observed
3/3 visible samples, 3/5 for the buggy program and 5/5 after its fix.

Synthetic demonstration attempts were submitted through the real callback and
left in an open local assignment for the owner to inspect. No live AI provider
request was made or claimed successful: credentials were absent in the inspected local
database/environment and their location was requested from the owner. Existing
Customer records and human-session evidence were not changed.

Codex also refreshed the local student IDE image, retained author Save project
in the shared extension and corrected stale extension-test mocks. The updated
container ran visible tests and reached the platform. Credentials were requested
from the owner; the initial controlled responses were not a live AI test.

After the owner saved OpenRouter credentials, Codex performed a successful live
connection check and generated an actual private exercise through the professor
form using the configured MD. Its three visible and five hidden tests ran in
Docker: generated buggy source scored 3/8 and an independently corrected
candidate scored 8/8. The candidate stayed in memory; no reference solution or
key value was stored in repository files. This verifies the observed live flow,
not Customer acceptance or a deployment/release.

## 2026-11-28 functional verification

OpenCode (GPT-6.1 Sol) inspected the v2 application, ran automated tests,
performed local browser checks with synthetic demo data, and prepared fixes
and regression tests. The user requested functional testing and bug fixes.

The work corrected private-practice pairing and graded-assignment callback
authorization, including grading during verification on both callback paths.
It also corrected the explanation for manually closed assignments.
An outdated progress test was updated to check that the student's own code
is returned without exposing another student's code. The initial hypothesis
that returning any source was a defect was rejected after inspecting the
student update script; that API behavior was preserved.

The agent used a separate checkout based on `dbb4854`, without modifying the
original checkout's uncommitted usability materials. Changes are prepared for
[task #211](https://github.com/team-ok-ITPD/team-OK-itpd/issues/211) on
`211-v2-functional-fixes` for team review. No review approval, merge or
Customer acceptance is claimed.

See [the functional check record](functional-testing.md) for evidence and
limitations. These agent-driven checks are not human usability sessions,
Customer UAT, or proof that every requirement is met.

## 2026-11-28 local email configuration

At the user's request, OpenCode connected the local development process to
Gmail SMTP using an owner-created, Git-ignored credential file. STARTTLS and
SMTP authentication succeeded without sending a message. The web process
was restarted with account email enabled and the service mailbox as sender;
the login endpoint returned HTTP 200. No secret was printed or committed.
Inbox delivery is not yet verified. Account links currently use the local
development origin and are not a deployed handoff configuration.

At the user's request, OpenCode subsequently prepared plain-text account
invitation and access-link templates, with distinct subjects, role and login
details, expiry guidance and unexpected-message instructions. Creation can
include the administrator-supplied initial password; resend never does.
All 45 administrator tests passed, including template-content assertions.
Three clearly marked test previews were accepted by Gmail SMTP for the
user-designated recipient. They contained no real credentials or usable reset
token, and did not create or change an account. Inbox receipt is not confirmed.
The local web process was restarted to use the templates.

OpenCode later exercised email and CSV workflows with a disposable database
and in-memory mail capture, added regression tests, and corrected the template
selection for CSV password updates of existing accounts. No separate testing
report was created, as requested by the user.

At the user's request, the email/template changes are prepared separately on
`215-account-email-templates` under
[task #215](https://github.com/team-ok-ITPD/team-OK-itpd/issues/215) for
independent team review. SMTP credentials and local environment files are
excluded from the commit; no review approval or deployment is inferred.
