# Changelog

All notable user-visible changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0) - 2026-12-06

### Added

- Professors grade each student's counted submission with optional feedback
  after results open; the grade appears in the results table, in a new Grade
  column of the CSV export and on the student's results page.
- Gmail deployment template, optional explicit private environment-file loading
  and a credential-redacted SMTP authentication check that sends no email.
- Shared AI keys support an explicit provider, including OpenRouter. Personal
  credentials keep precedence; deployment guidance covers the web and worker.

- Professor creation separates visible sample tests from backend-only hidden
  verification ZIPs. Generation uses configurable MD rules and separate counts;
  student pages, pairing and workspaces never receive hidden test files.
- Professor settings honor saved endpoint/model values and offer a saved API
  connection check. Reassigning a closed exercise starts a fresh round while
  archiving previous results, instead of refusing the assignment.
- The current v2 VS Code extension retains professor Save project alongside
  student Test/Submit, preserving separate hidden tests on author saves.
- Teaching groups have group names and optional course text. Separate number
  inputs and number suffixes are removed; legacy numbers remain stored for
  CSV compatibility. Reversible deactivation preserves student memberships,
  materials and assignments and sorts inactive groups last for administrators.
- Student editing shows current groups with Remove actions and a searchable
  Add group picker. Inactive students can also be added to or removed from groups
  without activating their accounts. Hidden selections are cleared on filtering.

- Administrator student management supports group filtering, batch membership
  and activity actions, and atomic, idempotent CSV imports. Groups have
  searchable teacher selection, and accounts have confirmed, history-protected
  deletion.
- Optional account-creation emails contain only a password-setup link, never an
  administrator-set password. Interactive and CSV creation start without a usable
  password; legacy CSV password cells are ignored and existing passwords preserved.
  Manual resend sends only the link.
  Passwords remain hashed in application storage. Deactivation revokes
  existing web and IDE access.

- Administrators can edit student and administrator names, emails
  and activity status; self-deactivation is blocked. Password fields are absent
  from administrator creation/editing; owners choose passwords via setup links.

- The v2 administrator panel can create student and administrator accounts,
  create teaching groups, and assign one active teacher per group, alongside
  existing teacher provisioning and student membership management.
- The v2 professor workspace lists assigned groups and students, manages
  group-specific assignments with optional deadlines, and opens results and
  CSV exports after the deadline or manual closure.
- Professors can browse accessible exercises, publish owned exercises, import
  text projects as ZIP files and create an exercise directly for a group.
- Browser VS Code supports professor project saves and verified student
  submissions through the Debug GYM extension, with Python and JavaScript
  runners and automatic result refresh.
- Professors can configure an encrypted personal generation key, generate
  validated debugging projects and receive one-time post-deadline agent
  findings across all submitted attempts.
- The professor workspace uses a spacious sidebar layout, balanced cards
  and grouped authoring actions.
- Professors can unpublish their own exercises. Assigning another author's
  public exercise creates a private project copy with a source link in its
  description, keeping the group's work independent of the original.
- The repository has a maintained configuration plan that inventories the
  configuration that builds, checks, delivers and explains Debug GYM, and the
  Week 8 customer decisions `DEC-044` through `DEC-052` are recorded.

### Changed

- Account emails use separate welcome and password-setup templates with expiry,
  sign-in and security guidance; repeat access emails never include a password.
- Exercise creation uses separate upload/generation tabs and accepts optional
  Dockerfiles instead of Compose uploads (storage only). The catalog filters
  availability and ownership live; assignment is available only after opening
  an exercise, through a group/deadline dialog. Personal generation credentials
  include a provider selector.
- Professor catalog includes a private-only filter, owner names and privacy
  guidance. Group pages show an administrator-managed course and assignment
  tables with independently editable group deadlines.
- Closing an assignment requires confirmation; unassigning archives results
  and revokes student access while retaining the exercise.
- Exercise uploads accept ZIP only with explicit size/file limits, optional
  description/difficulty and automatic entry-file detection. Reference solution
  storage, editing and generation are removed from v2.
- Administrator account forms use one password input with Show/Hide.
  Membership management is centralized in Students; administrator assignment
  inspection pages and separate group-member pages are removed.
- The Django v2 site in `app/v2/debug_gym` is the only product. Professor
  authoring, student VS Code sessions and submission checks all use the
  `debug-gym-v2-ide` image by default; operators build it from `app/v2/ide`
  before starting the site.
- `run.py --demo` loads the demo accounts and exercises with `seed_demo` and
  keeps existing demo data instead of loading it twice.

### Removed

- The legacy prepared-exercise catalog with its exercise, root Docker Compose
  deployment, host launchers, analytics events and request metrics.
- The earlier Django prototype in `app/adel_b`; the code v2 still used from it
  now lives in v2.

### Fixed

- `run.py` reports correctly whether demo data or any account already exists.
- CSV password updates for existing students send an access-link message,
  not a new-account invitation; new accounts still receive welcome emails.
- Local VS Code pairing accepts a student's own private practice exercises
  while continuing to reject other authors' private exercises.
- Workspace callbacks enforce the graded-assignment submission lock, including
  when grading happens during verification.
- Manually closed assignments explain that the professor closed them instead
  of claiming that a nonexistent deadline has passed.
- Reconciled overlapping v2 test-result migrations and joined the independent
  exercise-test migration so a fresh database can be migrated.
- Role-restricted class-based pages accept their configured required role.

## [0.4.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.4.0) - 2026-11-15

### Added

- The `UT-01` usability test is designed, with its surveys, consent template,
  session template and the `QR-07` interaction-capability requirement; no
  usability result exists yet.
- Operators can set `DEBUG_GYM_ANALYTICS_SOURCE=usability-test` on staging so
  that analytics events from a usability session are marked and excluded from
  product metrics; production keeps `web`.
- The product records an analytics event for each core-task step, with a random
  learner identifier and no personal data, when an analytics backend is
  configured.
- The catalog search exposes a request-duration metric and a structured request
  log, so an operator can find a failed request and read its latency.

- A sourced administrator, teacher and student capability model, access constraints,
  proposed enforcement rules and unresolved policy questions.

### Changed

- Prepared exercise search matches titles and sits above the exercise list.
- Prepared exercises enforce private, signed-in public and assigned-group access,
  with server-filtered My, Public, Group and All catalog views.
- Teachers assign exercises to administrator-managed groups with an independent
  deadline per group, replacing direct student assignments and estimated duration.
- Submitted solutions are verified in a fresh, resource-limited container instead
  of trusting test counts reported by the browser or VS Code extension; concurrent
  verification and its waiting queue are bounded to protect the service.
- Open exercise pages detect new VS Code submissions, rerun their displayed tests
  and refresh results, reproduction and history without a page reload.

- Exercise pages use VS Code for source editing and retain reproduction, actions,
  tests and read-only output; manual actions read the latest saved solution.

### Fixed

- Successful registration and sign-in now open the learner or professor workspace
  instead of reporting a false server-reachability error.
- The teacher's student progress table fits its card and scrolls horizontally
  within the card on narrow screens.

## 0.3.0 - 2026-10-31

### Added

- A signed-in Django learner flow with separate persistent drafts and attempts.
- Browser-based VS Code launch, test-result display and solution submission.
- Prepared-exercise title search and automated Django and extension checks.

### Changed

- Product documentation now describes the implemented features, four
  environments, manual deployment and rollback procedure.

## [0.2.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.2.0) - 2026-10-25

### Added

- A linked functional-requirements index, architecture decision records and
  glossary, with documentation navigation and contribution guidance.

### Changed

- Setup and repository guidance now describe the optional launchers, tracked
  debugger configuration, workspace readiness and current MUP limitations.

### Fixed

- Exercise lookup rejects known unsupported bug categories instead of returning
  the list-mutation exercise because another keyword overlaps.

- The terminal in the browser workspace finds Python and pytest, so
  `python -m pytest -q` runs the exercise's tests.

## [0.1.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.1.0) - 2026-10-18

### Added

- Setup and reset instructions and a published documentation site for the
  prepared Python debugging exercise.

- A prepared Python list-mutation exercise that learners can find in plain
  language, open in browser-based VS Code, reproduce, debug, and verify with
  pytest.
