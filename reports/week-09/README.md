# Week 9 report — Sprint 9 acceptance review and handoff preparation

Debug GYM, Team 02.

The reference is [Assignment 9 at the team's supplied revision](https://github.com/inno-itpd/itpd/blob/33e889a8617d04a1c31c4ab395c75cf15224ad4e/assignments/assignment-9.md).

## Summary

The 28 November review demonstrated administrator provisioning and import,
student work in browser and local VS Code, and the professor workflow.
In the reconstructed numbering, UAT-01 showed successful professor-account
creation and sign-in; UAT-02 received an explicit Pass for the demonstrated
student generation, correction and submission journey; and UAT-03 was blocked
when professor group assignment failed. The fresh student submission and
professor export therefore were not reached in UAT-03.

The [meeting report](meeting-report.md) records the observations and story-level
feedback; individual story verdicts and UAT decision entries still need member
verification. The candidate review baseline is
[`43de5255488ddd6f98e254c05da50c7a1d8f4edf`](../../docs/user-acceptance-tests.md#review-baseline),
assuming UTC+03:00 for the team's reported build time; it is not confirmed
for each run. The administrator corrections in PR #220 merged after the review.

The quality plan contains two earlier passes and three unverified checks;
all three threshold proposals remain open in the maintained record. `REL-09`
is still unpublished. Sprint 10 priorities are fixing assignment, re-running
the full teaching journey, and preparing user and deployment guidance for
handoff.

## Quality plan results

The [maintained testing plan](../../docs/project-plan.md#quality-requirement-testing-plan)
owns the evidence and planned checks. The recording alone does not establish
a Sprint 9 QRT execution.

| Test | Result | Last check | Evidence |
| --- | --- | --- | --- |
| QR-01 QRT-01 | Passes | SPRINT-05, 2026-10-31 | [Product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/41228949546) |
| QR-02 QRT-01 | Not verified | None | [Testing plan](../../docs/project-plan.md#quality-requirement-testing-plan) |
| QR-03 QRT-01 | Passes | SPRINT-05, 2026-10-31 | [Product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/41228949546) |
| QR-06 QRT-01 | Not verified | None | [Testing plan](../../docs/project-plan.md#quality-requirement-testing-plan) |
| QR-07 QRT-01 | Not verified | None | [UT-01 protocol shortfall](../../docs/usability-tests/ut-01/results.md) |

There is no recorded `Fails` result in the plan. `Not verified` indicates the
required check has no qualifying result. The failed professor assignment is a
UAT observation and does not change the quality-test table.

## Threshold review

| Goal | Observed result | Status after documentation review |
| --- | --- | --- |
| [TOS-01](../../docs/threshold-of-success.md#tos-01) | No three dated, timely Week 5 debugger records supplied. | Open, unchanged. |
| [TOS-02](../../docs/threshold-of-success.md#tos-02) | A student generated and corrected an exercise; no ten-exercise validation supplied. | Open, unchanged. |
| [TOS-03](../../docs/threshold-of-success.md#tos-03) | Positive student-workflow feedback does not establish complete-workflow acceptance plus the required five learner usefulness responses. | Open, unchanged. |

This is evidence reconciliation, not a claim that every measure was reviewed
with the Customer at the meeting. No threshold was changed or declared achieved.

## Handoff preparation

The [meeting report](meeting-report.md#action-points) and
[handoff preparation](handoff-preparation.md#customer-expectations) record the
Customer's expectations: fix the assignment blocker, polish the root README
for users, link deployment guidance, and meet before demo day.

| Item | Ready or observed | Missing before handoff |
| --- | --- | --- |
| Account/student journeys | Working demonstrations and an explicit student passing statement. | Original UAT identities, reviewed build, actual runners and verified DEC records. |
| Professor/student/results cycle | Existing catalog/results and export discussion. | Fix assignment and complete a fresh cross-role rerun; independently verify professor generation. |
| Product instructions | Existing setup, deployment and role-workflow documents. | User-oriented root README, clearer local-editor instructions/copy-code and safe return navigation. |
| Account/group/student polish | Administrator corrections merged in [#220](https://github.com/team-ok-ITPD/team-OK-itpd/pull/220). | Verify the deployed corrections and prioritise remaining student feedback; historical submissions and forks remain future work. |
| Acceptance package | Meeting report, sanitized notes and reconstructed UAT record. | Verify review metadata and permissions, record the tagged build and complete the team retrospective. |
| Review date | Before demo day was requested. | A confirmed appointment and the exact deployed handoff release. |

## Coverage

| Deliverable | Artifact |
| --- | --- |
| Sprint 9 and provisional Sprint 10 plan | [docs/project-plan.md#sprint-09](../../docs/project-plan.md#sprint-09), [docs/project-plan.md#sprint-10](../../docs/project-plan.md#sprint-10). Scheduling/velocity confirmation remains pending. |
| UAT record | [docs/user-acceptance-tests.md](../../docs/user-acceptance-tests.md), retrospective draft with incomplete run metadata. |
| Sprint 9 UAT run | [reports/week-09/meeting-report.md#user-acceptance-tests](meeting-report.md#user-acceptance-tests). |
| Meeting report | [reports/week-09/meeting-report.md](meeting-report.md), team verification pending. |
| Supporting notes | [reports/week-09/meeting-notes.md](meeting-notes.md), sanitized paraphrases. |
| Meeting script | Not supplied/found. Recover the original or declare missing; do not backdate a reconstruction. |
| Meeting transcript | No public transcript: publication permission for this meeting is not established. Private automatic drafts are not repository evidence and require review. |
| REL-09 | [docs/project-plan.md#rel-09](../../docs/project-plan.md#rel-09). No release or released changelog section is available. |
| Retrospective | [reports/week-09/sprint-retrospective.md](sprint-retrospective.md), preparation scaffold only; actual team ceremony not established. |
| AI usage | [reports/week-09/ai-usage.md](ai-usage.md). |

## Contribution

The contribution links show repository work. Meeting roles were not verified.

| Contributor | Contribution evidence |
| --- | --- |
| @adelazzi | Reviewed the [professor workflow changes](https://github.com/team-ok-ITPD/team-OK-itpd/pull/201) and [human usability observations](https://github.com/team-ok-ITPD/team-OK-itpd/pull/214). |
| @Danashi11 | Authored the [review evidence](https://github.com/team-ok-ITPD/team-OK-itpd/pull/218), [administrator corrections](https://github.com/team-ok-ITPD/team-OK-itpd/pull/220) and [closeout preparation](https://github.com/team-ok-ITPD/team-OK-itpd/pull/222). |
| @qwxiae | Authored the [VS Code extension changes](https://github.com/team-ok-ITPD/team-OK-itpd/pull/205) and reviewed the [closeout preparation](https://github.com/team-ok-ITPD/team-OK-itpd/pull/222). |
| @UTKANOS-RIBA | Authored the [professor workflow changes](https://github.com/team-ok-ITPD/team-OK-itpd/pull/201). |

## Repository evidence

Merged work includes the [usability observations](https://github.com/team-ok-ITPD/team-OK-itpd/pull/214),
[review record](https://github.com/team-ok-ITPD/team-OK-itpd/pull/218),
[administrator corrections](https://github.com/team-ok-ITPD/team-OK-itpd/pull/220)
and [closeout preparation](https://github.com/team-ok-ITPD/team-OK-itpd/pull/222).
The inspected `main` commit `1671c6a` has green
[link check](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/46168461040),
[Markdown check](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/46168461042),
[actionlint](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/46168460981)
and [product checks](https://github.com/team-ok-ITPD/team-OK-itpd/actions/runs/46168461000).
The private usability-data repository is excluded in
[`.lycheeignore`](../../.lycheeignore) because it requires authenticated access.

## Deviations

- The team confirmed that the review took place on 28 November, before the
  deadline. The in-person format and attendance are unverified.
- No pre-review Week 9 script or UAT record was found; current definitions
  were reconstructed afterwards and must not be represented as advance preparation.
- Original UAT numbering/criteria, build/deployment identity, actual runner
  attribution and separate member-verified DEC entries remain incomplete.
- Early administrator demonstration is local; a later VM-deployment statement
  does not establish that every test ran on the required university deployment.
- Professor group assignment failed. Do not claim three passing UATs or replace
  the fresh run with an export of old demo data.
- No public transcript is available because publication permission has not been
  established. The meeting report and notes summarize the available evidence.
- Quality/threshold review completion, release/tag, actual velocity, completed
  retrospective and issue rescheduling/milestone closure are not established.
- An instructor-accessible recording link and current production and dashboard
  access details were not available when this report was prepared. The private
  wrapper records these gaps.

## Privacy

No private-only recording, raw transcript, credential, private operational
address or identifying participant data was committed with this report.
