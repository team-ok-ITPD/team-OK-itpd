# Sprint 10 retrospective

The final retrospective of Debug GYM, written after the
[v1.0.0 release](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0)
and the 4 December demo day. Sprint 10's actual velocity is recorded in
[the project plan](../../docs/project-plan.md#sprint-10).

Written by [@adelazzi](https://github.com/adelazzi) from the project record
with AI assistance.

## What Went Well

| What went well |
| --- |
| The Customer accepted the product at the [Week 9 meeting](../week-09/meeting-report.md) and again at the 4 December demo day. |
| [v1.0.0](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0) was released with the [handoff package](../../handoff.md), user README, setup and deployment instructions. |
| Professor grading and the CSV Grade column were added with tests, completing the assign, fix, submit and grade workflow. |

## What Did Not

| Problem | Root cause |
| --- | --- |
| REL-10 was released on 6 December, two days after the demo day, so the build shown to the Customer is not a tagged release. | The release was left until after the Customer meeting instead of being cut before it. |
| Dependabot updates merged after the release broke the product tests on main twice. | `main` does not require passing checks before a merge, so a red pull request could still be merged. |

## Actions

There is no later sprint, so every action is `Carried: No`.

| Action | Owner | Impact | Reason | Carried |
| --- | --- | --- | --- | --- |
| Cut and deploy the release before any Customer meeting. | adelazzi | High | The demo build was not a tagged release. | No |
| Make the product checks required on `main`. | adelazzi | High | Red dependency updates could be merged and broke `main`. | No |
| Prepare a short UAT script with the build and runner before each Customer demo. | qwxiae | Medium | The demo day acceptance has no per-test UAT record. | No |

## Carried Actions

The [Sprint 9 retrospective](../week-09/sprint-retrospective.md) is a
preparation draft: it lists proposals with no agreed owner and marks no action
`Carried: Yes`, so no action is carried into this sprint.
