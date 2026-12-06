# Project plan

## Milestones

### MLS-03

- **Due:** 2026-10-17
- **Sprints:** [SPRINT-03](#sprint-03)
- **Advances:** [TOS-01](threshold-of-success.md#tos-01)

A learner can choose a prepared Python bug, open a ready VS Code environment,
reproduce the failure, debug it, and verify the fix. The increment includes one
curated exercise and the setup evidence needed to run the flow from a clean
checkout.

### MLS-05

- **Due:** 2026-10-31
- **Sprints:** [SPRINT-04](#sprint-04), [SPRINT-05](#sprint-05)
- **Advances:** [TOS-01](threshold-of-success.md#tos-01), [TOS-03](threshold-of-success.md#tos-03)

A signed-in learner completes the prepared debugging workflow from choosing an
exercise through submitting the tested fix from browser-based VS Code. The
increment also keeps each learner's drafts and attempts separate and records
the Customer's validation of the workflow.

### MLS-06

- **Due:** 2026-11-08
- **Sprints:** [SPRINT-06](#sprint-06)
- **Advances:** [TOS-03](threshold-of-success.md#tos-03)

Teachers and students have the first university-specific sharing increment:
roles determine who may publish an exercise and which prepared exercises each
learner may open. Group assignment, deadlines and result export build on this
access model in later increments.

The increment also makes the product's use and operation visible: the analytics and observability pipelines run in staging and production, with four dashboards the team and the Customer can read.

## Sprints

### SPRINT-03

A clean checkout provides one complete prepared Python debugging exercise through a browser-based VS Code environment.

- **Due:** 2026-10-17
- **Sprint Backlog:** [the issues scheduled into SPRINT-03](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/2)

#### REL-03

Released as [v0.1.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.1.0) on 2026-10-18.

### SPRINT-04

The product has documented quality requirements and architecture, and the team has validated and selected a safe execution architecture for multi-file learner submissions.

- **Due:** 2026-10-24
- **Sprint Backlog:** [the issues scheduled into SPRINT-04](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/5)
- **Planned Velocity:** 22
- **Actual Velocity:** 0; `US-01` through `US-05` received no Customer verdict at the 2026-10-26 review and moved to `SPRINT-05`.

#### REL-04

Released as [v0.2.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.2.0) on 2026-10-25 as a pre-meeting validation candidate. It
adds the documented
requirements and architecture package, improves local setup and terminal use,
and prevents known false-positive exercise matches. It remains a learner-local,
browser-based flow with one prepared exercise; Customer acceptance,
SSH/authentication, multi-user isolation, agent assistance (US-06), and category
browsing (US-07) are not included.

### SPRINT-05

A signed-in learner can choose a prepared exercise, work on it in browser-based VS Code, run its tests and submit the result in the validated end-to-end workflow.

- **Due:** 2026-10-31
- **Sprint Backlog:** [the issues scheduled into SPRINT-05](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/7)
- **Planned Velocity:** 23
- **Actual Velocity:** 23; `US-01` through `US-05` and `US-08` completed, while the refined `US-09` remains unscheduled for `SPRINT-06` planning.

#### REL-05

Released as `v0.3.0` on 2026-10-31. It adds the signed-in, multi-user Django learner flow, persistent
drafts and attempts, browser-based VS Code launch, in-editor test results and
submission, and the prepared-exercise title search. The university VM was not
available, so this release has CI and local-container evidence but no staging or
production deployment evidence.

### SPRINT-06

The product tells its team how it is used and how it operates, through an analytics pipeline, an observability pipeline and four dashboards, while teachers and students get the first role-based sharing increment.

- **Due:** 2026-11-08
- **Sprint Backlog:** [the issues scheduled into SPRINT-06](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/3)
- **Planned Velocity:** 10
- **Actual Velocity:** 0; the required product-analyst and system-operator
  stories were not created, so no story points can be counted. The telemetry
  deployment, dashboards and deployed QRT move to `SPRINT-07` because the
  university VM was unavailable.

#### REL-06

Not released. The final production deployment, four dashboards and
`QR-06 QRT-01` remain unavailable, so the Week 6 changes stay in
`[Unreleased]` and no release tag is claimed.

### SPRINT-07

Design UT-01, implement its staging-only telemetry marking, and prepare the
private evidence and recruitment work needed to run counted sessions in SPRINT-08.

- **Due:** 2026-11-15
- **Sprint Backlog:** [the issues scheduled into SPRINT-07](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/4)
- **Planned Velocity:** 0; the currently scheduled work is task work.
- **Actual Velocity:** 0; the sprint carried only tasks and no story points were completed. The `UT-01` instrumentation verification, the dry run and the deployed `QR-02 QRT-01` and `QR-06 QRT-01` runs move to `SPRINT-08` because the university VM and staging were not available to run them.

#### REL-07

Released as [v0.4.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v0.4.0) on 2026-11-15. It carries the changes that accumulated since `v0.3.0`, because `REL-06` was not cut: private, signed-in public and group exercise audiences, administrator-managed groups with per-group deadlines, isolated server-side verification, the analytics events and the request-duration signal, and the optional `DEBUG_GYM_ANALYTICS_SOURCE` setting that marks staging usability-session events with `source=usability-test`. Deploying this version needs the database migrations; no other upgrade step is required, and production keeps `DEBUG_GYM_ANALYTICS_SOURCE` at `web`.

- **Released:** `v0.4.0`, 2026-11-15.
- **Checked QRs:** None.

No quality requirement was checked in this sprint, and the rows that are not `Passes` are in [the testing plan](#quality-requirement-testing-plan).

### SPRINT-08

Run the UT-01 sessions, publish their sanitized results and findings and settle QR-07, review the project configuration against its goals, and record the Week 8 Customer review's decisions.

- **Due:** 2026-11-21
- **Sprint Backlog:** [the issues scheduled into SPRINT-08](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/1)
- **Planned Velocity:** 0; the scheduled work is task work, because no product story was scheduled into the sprint.

#### REL-08

Planned: the release that carries the `UT-01` results and the `QR-07 QRT-01` verdict, cut at the end of `SPRINT-08`.

### SPRINT-09

Review the Sprint 9 increment through the three acceptance journeys, reconcile
quality and threshold evidence, prepare the handoff, and follow up on the
Week 8 group/assignment, submission, CSV, extension and usability actions.
The [review report](../reports/week-09/meeting-report.md) records an assignment
blocker and incomplete acceptance metadata; it does not establish sprint closure.

- **Due:** 2026-11-29, per the Assignment 9 revision supplied by the team.
- **Sprint Backlog:** [the issues scheduled into SPRINT-09](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/6)
- **Planned Velocity:** Not supplied; verify the actual scheduled story estimates rather than infer points from documentation tasks.

Sprint close is pending reviewed/released build verification, the release-owner
action, team retrospective and disposition of unfinished work. Planned story
points cannot be recovered from the current task-only milestone inventory;
they must not be inferred from task counts. Record Actual Velocity at the close.
See [closeout preparation](../reports/week-09/closeout-checklist.md).

#### REL-09

### SPRINT-10

Hand the Customer a released, documented product: professors assign, students
fix and submit, and professors grade and export results, with user, setup and
deployment instructions a new operator can follow.

- **Due:** 2026-12-06
- **Sprint Backlog:** [the issues scheduled into SPRINT-10](https://github.com/team-ok-ITPD/team-OK-itpd/milestone/8)
- **Planned Velocity:** 0; the scheduled work is task work, because no product story was scheduled into the sprint.
- **Actual Velocity:** 0. There is no later sprint; unfinished work remains open in the unscheduled product backlog.

The handoff took place at the 4 December demo day, the team's last meeting with
the Customer; no separate handoff meeting was held. The team reports that the
Customer accepted the product there. The [Week 10 report](../reports/week-10/README.md)
records the evidence and deviations.

#### REL-10

- **Released:** [v1.0.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0) on 2026-12-06.
- **Checked QRs:** None. The
  [Quality Requirement Testing Plan](#quality-requirement-testing-plan) carries
  every planned and unverified test.
- **Checked UATs:** None. The product was demonstrated at the 4 December demo
  day without a recorded per-test run; see the
  [Week 10 deviations](../reports/week-10/README.md#deviations).

## Quality Requirement Testing Plan

| QR                                        | QRT                                                     | Status       | Checked | Planned for sprint      | Evidence |
| ----------------------------------------- | ------------------------------------------------------- | ------------ | ------- | ----------------------- | -------- |
| [QR-01](quality-requirements/qr/QR-01.md) | [QR-01 QRT-01](quality-requirements/qr/QR-01.md#qrt-01) | Passes      | 2026-10-31 | [SPRINT-05](#sprint-05) | [Product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/41228949546) |
| [QR-02](quality-requirements/qr/QR-02.md) | [QR-02 QRT-01](quality-requirements/qr/QR-02.md#qrt-01) | Not verified | None    | [SPRINT-08](#sprint-08) | None; moved from `SPRINT-07` because no deployed environment was available to run it |
| [QR-03](quality-requirements/qr/QR-03.md) | [QR-03 QRT-01](quality-requirements/qr/QR-03.md#qrt-01) | Passes      | 2026-10-31 | [SPRINT-05](#sprint-05) | [Product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/41228949546) |
| [QR-06](quality-requirements/qr/QR-06.md) | [QR-06 QRT-01](quality-requirements/qr/QR-06.md#qrt-01) | Not verified | None | [SPRINT-07](#sprint-07) | University VM and staging OpenObserve organization unavailable in SPRINT-06 and SPRINT-07; moved from `SPRINT-07` |
| [QR-07](quality-requirements/qr/QR-07.md) | [QR-07 QRT-01](quality-requirements/qr/QR-07.md#qrt-01) | Not verified | None | [SPRINT-09](#sprint-09) | [Late qualitative shortfall record](usability-tests/ut-01/results.md) |

Late update, 2026-11-27: QR-07 QRT-01 moves from SPRINT-08 to
SPRINT-09 because the three local sessions on 26–27 November do not establish
the required staging conditions or prior instrumentation verification.
The team reports instructor approval of a recording-requirement exception;
the remaining conditions still require verification.
No check sprint or passing/failing verdict is claimed from these observations.

Supplementary evidence, 2026-12-03: a
[scripted check of the submission-verification containers](../reports/week-10/qr02-containment.md)
found no network, file or capability escape, but runaway submissions stopped
after about 35–37 s against QR-02's 30-second measure, and two concurrent
runaways made an honest submission wait 10 s and receive "busy". It does not
run QR-02 QRT-01's five-workspace procedure, so that row remains Not verified.

## Progress Monitoring

- **Review:** the team reviews
  [threshold-of-success.md](threshold-of-success.md) and
  [risks.md](risks.md), including every testing-plan row that is not `Passes`,
  every Friday before the weekly submission.
- **Checked by:** all four team members walk the sprint goal, scheduled issues,
  threshold measures, and risk triggers; each accountable member reports the
  state of their issues.
- **Visible at:** the public
  [GitHub Projects sprint table](https://github.com/orgs/team-ok-ITPD/projects/1)
  and the [sprints' GitHub milestones](https://github.com/team-ok-ITPD/team-OK-itpd/milestones).
