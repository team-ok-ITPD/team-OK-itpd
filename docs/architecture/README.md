# Architecture

This document records the architecture serving the scope in the [product vision](../product-vision.md).

## Drivers

- **Business goals:** [the threshold of success](../threshold-of-success.md).
- **Constraints:** [the product vision's constraints](../product-vision.md#constraints).
- **Functional requirements:** [the functional requirements index](../functional-requirements/README.md).
- **Quality requirements:** [the quality requirements priority matrix](../quality-requirements/README.md).

## Container View

The product is one Django website that starts Docker containers for VS Code
sessions and for submission checks, plus a review worker that shares its
database. It runs on one server: the university VM in production, or a
contributor's computer during development.

![Container view](container.svg)

The AI provider and the mail server are external services the product calls
only when they are configured; every core task works without them. The product
sends no analytics or observability telemetry; [ADR-005](adr/ADR-005.md) and
[ADR-006](adr/ADR-006.md) were proposed for the legacy catalog, which was
removed before the handoff.

### Container Responsibilities

| Container | Responsibilities |
| --- | --- |
| `website` | Serves every page and form for administrators, professors and students; owns accounts, groups, exercises, assignments and submissions; starts VS Code sessions and submission checks through the Docker API; calls the AI provider to generate exercises and the mail server to send access emails. |
| `VS Code workspace` | Serves code-server with the Debug GYM extension, one container per open session; runs the sample tests and the debugger; sends test results, submissions and saved projects to the website. |
| `submission check` | Runs the sample and hidden tests on a submission in a fresh, one-use container with no network and fixed limits, and returns a JUnit report ([ADR-004](adr/ADR-004.md)). |
| `review worker` | Runs `manage.py review_due_assignments` every 30 seconds; asks the AI provider to review closed assignments once and stores the findings as advice. |
| `database` | SQLite file holding all product records. |
| `workspace files` | Server folder holding exercise projects, hidden tests and each session's working copy, bind-mounted into that session's VS Code container. |

The database, the workspace files and the AI key file (`.agent-encryption-key`)
must be backed up together; [Deployment](../deployment.md) describes the
procedure. [ADR-001](adr/ADR-001.md) and [ADR-003](adr/ADR-003.md) describe
the earlier learner-local packaging and remain as historical records.

## Diagrams And Legends

In the container diagram, solid blue boxes are applications, green cylinders
are data stores, and dashed grey boxes are external: the browser, the AI
provider and the mail server. Each arrow names the protocol and the exchanged
data. C4 containers are not a count of Docker containers.

The image is [container.svg](container.svg) and its Mermaid source is
[container.mmd](container.mmd), drawn with the ELK layout. Regenerate the image
from its source when changing the diagram, for example with
`npx -p @mermaid-js/mermaid-cli@11 mmdc -i container.mmd -o container.svg -b white`,
then rename the SVG id `my-svg` to `container`.
The broader vision's context diagram includes intended SSH interactions; it is
not a deployment inventory of implemented integrations.

## Architectural Decisions

The [unfilled template](adr/TEMPLATE.md) defines the record shape. Accepted records below document decisions already in force, not successful implementation of every addressed requirement.

| ADR | Status | Addresses | Decision |
| --- | --- | --- | --- |
| [ADR-001](adr/ADR-001.md) | Accepted | [`FR-001`](../functional-requirements/fr/FR-001.md), [`FR-002`](../functional-requirements/fr/FR-002.md), [`FR-003`](../functional-requirements/fr/FR-003.md), [`FR-004`](../functional-requirements/fr/FR-004.md), [`FR-005`](../functional-requirements/fr/FR-005.md), [`FR-006`](../functional-requirements/fr/FR-006.md), [`FR-007`](../functional-requirements/fr/FR-007.md), [`QR-03`](../quality-requirements/qr/QR-03.md), [`QR-04`](../quality-requirements/qr/QR-04.md) | Package The Catalog And VS Code Workspace Locally |
| [ADR-002](adr/ADR-002.md) | Accepted | [`FR-003`](../functional-requirements/fr/FR-003.md), [`FR-004`](../functional-requirements/fr/FR-004.md), [`QR-01`](../quality-requirements/qr/QR-01.md), [`QR-03`](../quality-requirements/qr/QR-03.md) | Validate Exercises With A Buggy Program And An Oracle |
| [ADR-003](adr/ADR-003.md) | Accepted | [`FR-002`](../functional-requirements/fr/FR-002.md), [`FR-005`](../functional-requirements/fr/FR-005.md), [`QR-02`](../quality-requirements/qr/QR-02.md), [`QR-05`](../quality-requirements/qr/QR-05.md) | Keep The Prototype Learner-Local With Persistent State |
| [ADR-004](adr/ADR-004.md) | Accepted | [`FR-011`](../functional-requirements/fr/FR-011.md), [`QR-02`](../quality-requirements/qr/QR-02.md) | Verify Submissions In Fresh Containers |
| [ADR-005](adr/ADR-005.md) | Proposed | [`FR-013`](../functional-requirements/fr/FR-013.md), [`QR-04`](../quality-requirements/qr/QR-04.md), [`QR-06`](../quality-requirements/qr/QR-06.md) | Export Catalog Request Signals To An External Observability Backend |
| [ADR-006](adr/ADR-006.md) | Proposed | [`FR-014`](../functional-requirements/fr/FR-014.md), [`QR-02`](../quality-requirements/qr/QR-02.md), [`QR-04`](../quality-requirements/qr/QR-04.md) | Send Analytics Events From The Catalog To An External Backend |
