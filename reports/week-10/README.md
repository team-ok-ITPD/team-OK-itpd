# Week 10 final project report

Debug GYM, Team 02.

The reference is [Assignment 10](https://github.com/inno-itpd/itpd/blob/main/assignments/assignment-10.md).

## Summary

Debug GYM is handed over as [v1.0.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0),
the Django site in `app/v2/debug_gym` with its VS Code image. Administrators
manage accounts and groups; professors create, assign, grade and export
exercises; students fix them in browser VS Code and submit fixes that the server
checks in locked-down containers.

The handoff took place at the 4 December demo day, the team's last meeting with
the Customer, and the team reports that the Customer accepted the product there.
No per-test UAT run was recorded at the demo day, so all three UATs are Not run
for Sprint 10. Open work stays on the [Issues page](https://github.com/team-ok-ITPD/team-OK-itpd/issues).
Product code is frozen at the release.

Read [handoff.md](../../handoff.md) first.

## Handoff results

The MVP is [v1.0.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0)
([tagged source](https://github.com/team-ok-ITPD/team-OK-itpd/tree/v1.0.0)).
The release was cut on 6 December, after the demo day, so the build shown at
the demo day is not identified by this tag; see [Deviations](#deviations).
The [handoff package](../../handoff.md) records the team-reported acceptance,
the limitations and the private items, and links the
[Week 9 preparation](../week-09/README.md#handoff-preparation).

## Threshold of success results

| Goal | Final status | Final observed result |
| --- | --- | --- |
| [TOS-01](../../docs/threshold-of-success.md#tos-01) | Open | No three dated Week 5 pilot records exist. |
| [TOS-02](../../docs/threshold-of-success.md#tos-02) | Open | No ten-exercise validation run was recorded. |
| [TOS-03](../../docs/threshold-of-success.md#tos-03) | Open | The team reports Customer acceptance at the demo day; five comparable learner usefulness responses were not recorded. |

[TOS-01](../../docs/threshold-of-success.md#tos-01) remains Open because its
Week 5 deadline passed without the required pilot records and no team verdict
has been recorded.
[TOS-02](../../docs/threshold-of-success.md#tos-02) remains Open because its
Week 7 deadline passed without the validation run and no team verdict has been
recorded.
[TOS-03](../../docs/threshold-of-success.md#tos-03) remains Open because the
Customer acceptance is not yet a recorded decision and the learner responses
are missing.

## Coverage

| Deliverable | Evidence |
| --- | --- |
| Sprint plan | [docs/project-plan.md#sprint-10](../../docs/project-plan.md#sprint-10) |
| UAT re-run | [docs/user-acceptance-tests.md](../../docs/user-acceptance-tests.md); no separate run, see [Deviations](#deviations) |
| REL-10 | [docs/project-plan.md#rel-10](../../docs/project-plan.md#rel-10), [v1.0.0 release](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0), [tagged source](https://github.com/team-ok-ITPD/team-OK-itpd/tree/v1.0.0), [released changelog section](../../CHANGELOG.md#100---2026-12-06) |
| Project reflection | [reports/week-10/reflection.md](reflection.md) |
| User-facing README | [README.md](../../README.md) |
| Final repository state | [Closed sprint milestones](https://github.com/team-ok-ITPD/team-OK-itpd/milestones?state=closed), [open issues](https://github.com/team-ok-ITPD/team-OK-itpd/issues?q=is%3Aissue+is%3Aopen), [open pull requests](https://github.com/team-ok-ITPD/team-OK-itpd/pulls?q=is%3Apr+is%3Aopen) |
| Repository evidence | [Merged pull requests](https://github.com/team-ok-ITPD/team-OK-itpd/pulls?q=is%3Apr+is%3Amerged), [workflow runs on main](https://github.com/team-ok-ITPD/team-OK-itpd/actions?query=branch%3Amain) |
| Meeting script | None. The demo day was the handoff; no separate handoff meeting was scripted. |
| Meeting report | None. See [Deviations](#deviations). |
| Meeting transcript | None. No separate handoff meeting took place. |
| Sprint retrospective | [reports/week-10/sprint-retrospective.md](sprint-retrospective.md) |
| AI usage | [reports/week-10/ai-usage.md](ai-usage.md) |

Supporting Week 10 evidence: [local v2 functional checks](functional-testing.md),
the [technical rehearsal](technical-rehearsal.md) and the
[QR-02 containment check](qr02-containment.md).

## Contribution

| GitHub username | Contribution |
| --- | --- |
| [@UTKANOS-RIBA](https://github.com/UTKANOS-RIBA) | Professor side: [professor demo flow](https://github.com/team-ok-ITPD/team-OK-itpd/pull/227), [shared AI provider](https://github.com/team-ok-ITPD/team-OK-itpd/pull/232) and [earlier pull requests](https://github.com/team-ok-ITPD/team-OK-itpd/pulls?q=is%3Apr+is%3Amerged+author%3AUTKANOS-RIBA) |
| [@Danashi11](https://github.com/Danashi11) | Administrator side: [Gmail deployment and diagnostics](https://github.com/team-ok-ITPD/team-OK-itpd/pull/234) and [earlier pull requests](https://github.com/team-ok-ITPD/team-OK-itpd/pulls?q=is%3Apr+is%3Amerged+author%3ADanashi11) |
| [@adelazzi](https://github.com/adelazzi) | Student side, final checks, handoff preparation and release owner: [student visibility](https://github.com/team-ok-ITPD/team-OK-itpd/pull/230), [student UX](https://github.com/team-ok-ITPD/team-OK-itpd/pull/229), [grading](https://github.com/team-ok-ITPD/team-OK-itpd/issues/235) and [handoff record](https://github.com/team-ok-ITPD/team-OK-itpd/issues/236) |
| [@qwxiae](https://github.com/qwxiae) | Reports and scripts: [merged pull requests](https://github.com/team-ok-ITPD/team-OK-itpd/pulls?q=is%3Apr+is%3Amerged+author%3Aqwxiae) |

## Deviations

- **No separate handoff meeting:** the 4 December demo day was the team's last
  meeting with the Customer and served as the handoff. There is no Sprint 10
  meeting script, meeting report or transcript.
- **UATs Not run:** UAT-01, UAT-02 and UAT-03 have no Sprint 10 run because no
  per-test run was recorded at the demo day.
- **Customer acceptance not written down:** the Customer accepted the product
  verbally at the [Week 9 meeting](../week-09/meeting-report.md) and the
  4 December demo day; it was not recorded as a written decision in
  [the decision log](../../docs/decisions.md).
- **Release after the handoff:** REL-10 was cut on 6 December, after the demo
  day, instead of before it, and its deployment to the university VM is not
  recorded in this repository.
- **Threshold verdicts:** TOS-01 and TOS-02 passed their deadlines without the
  required evidence and still have no team verdict.
- **Product change after the release:** the shared sidebar layout, page
  styling and exercise cards
  ([#243](https://github.com/team-ok-ITPD/team-OK-itpd/pull/243)) were merged
  into main on 6 December, after v1.0.0. They are not part of the handoff
  build, which stays the v1.0.0 tag.
- **Dependency updates after the release:** Dependabot raised Django to 6.1
  and cryptography to 51.0.0 on main after v1.0.0
  ([#242](https://github.com/team-ok-ITPD/team-OK-itpd/pull/242),
  [#239](https://github.com/team-ok-ITPD/team-OK-itpd/pull/239), then again
  [#245](https://github.com/team-ok-ITPD/team-OK-itpd/pull/245) and
  [#246](https://github.com/team-ok-ITPD/team-OK-itpd/pull/246)). The Django
  update failed the product tests. [#244](https://github.com/team-ok-ITPD/team-OK-itpd/pull/244)
  and [#247](https://github.com/team-ok-ITPD/team-OK-itpd/pull/247) put back
  the v1.0.0 versions and stop Dependabot proposing them again.

## Privacy

No private-only material was committed to the repository. Access values,
addresses and credentials are in the Week 10 Moodle wrapper, For customer. The
team's deletion of its private usability data is to be confirmed there with its
date. The handoff points to the sanitized usability results.
