# Debug GYM handoff

The handoff took place at the demo day on 4 December 2026, which was the
team's last meeting with the Customer; no separate handoff meeting was held.
The team reports that the Customer accepted the product there, as at the
[Week 9 meeting](reports/week-09/meeting-report.md); the acceptance was given
verbally and is not a written decision. See the [Week 10 report](reports/week-10/README.md) and the
[Week 9 preparation](reports/week-09/README.md#handoff-preparation).

| Item | Status | Where it lives |
| --- | --- | --- |
| MVP and REL-10 | Delivered | [Protected tag v1.0.0 and release](https://github.com/team-ok-ITPD/team-OK-itpd/releases/tag/v1.0.0), recorded in [REL-10](docs/project-plan.md#rel-10) |
| Repository | Public during grading | [Product repository](https://github.com/team-ok-ITPD/team-OK-itpd) |
| Deployment instructions | Delivered | [docs/deployment.md](docs/deployment.md) |
| Handoff UAT results | Not run individually | The product was demonstrated at the 4 December demo day and the team reports the Customer's acceptance, but no per-test run of UAT-01, UAT-02 or UAT-03 was recorded. See [the UAT record](docs/user-acceptance-tests.md) and the [Week 10 deviations](reports/week-10/README.md#deviations). |
| Deployed data | No export recorded | The production database, workspaces folder and `.agent-encryption-key` stay on the university VM until its shutdown. [docs/deployment.md](docs/deployment.md#manual-deployment) gives the backup procedure that also serves as an export; the VM's data is removed when the VM is shut down. |
| Product documentation | Delivered | [README.md](README.md), [docs/setup.md](docs/setup.md), [docs/features.md](docs/features.md) and the [documentation index](docs/index.md) |
| Dashboards and access | No dashboards; VM access provided privately | The product sends no telemetry, so there are no analytics or observability dashboards ([docs/deployment.md](docs/deployment.md#telemetry-pipelines)). VM access is in the Week 10 Moodle wrapper, For customer. |
| Credentials | Provided privately | Week 10 Moodle wrapper, For customer. |
| Limitations | Open | See [Limitations](#limitations) below. |
| Open issues | Open and unscheduled | [Repository Issues page](https://github.com/team-ok-ITPD/team-OK-itpd/issues) |
| Private usability-data deletion | Pending team confirmation | Dated confirmation in the Week 10 Moodle wrapper, For customer. |
| Usability results | Published | [Sanitized usability results](docs/usability-tests/ut-01/results.md) |

## Limitations

- **One server:** the site, SQLite database and Docker engine run on one
  machine; there is no multi-server setup. Back up the database, workspaces
  folder and key file together.
- **Languages:** exercises are checked automatically for Python and JavaScript
  only.
- **Submission time limit:** a runaway submission is stopped after about 35–37
  seconds against QR-02's 30-second measure, and two runaways at once make other
  submissions wait and may return "busy"; the student can resubmit. See the
  [containment check](reports/week-10/qr02-containment.md).
- **No telemetry:** no usage analytics or operating signal; plain-language
  exercise search and the catalog telemetry were removed with the legacy
  catalog ([features](docs/features.md#no-longer-in-the-product)).
- **No SSH access:** students use browser VS Code or pair desktop VS Code with a
  one-time code; remote SSH ([FR-005](docs/functional-requirements/fr/FR-005.md))
  is not provided.
- **Grades:** a professor enters each grade; Debug GYM does not calculate grades.
- **Uploaded Dockerfiles:** an exercise's optional Dockerfile is stored but not
  used; every exercise runs in the standard `debug-gym-v2-ide` image.
- **AI features:** exercise generation and the suspicious-submission review need
  a working AI provider key; without one, both are unavailable and every other
  task still works.
