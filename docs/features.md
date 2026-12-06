# Features

This page introduces Debug GYM's implemented capabilities, grouped by the role
that uses them. Project-specific words use the definitions in the
[glossary](glossary.md). The [teaching workflow](teaching-workflow.md) records
the professor flow in more detail, and [setup](setup.md) shows how to try every
feature with demo data.

## Manage Accounts And Groups

An administrator creates teacher, student and administrator accounts, imports
students from a CSV file and maintains each [teaching group](glossary.md#teaching-group):
its name, course text, one teacher and its student members. Invitation and
access-link emails are optional.

- **Access model:** [Roles and access](roles-and-access.md#groups-and-assignments)
- **Guide:** [Administrator workflows](admin-workflows.md)
- **Decisions:** [DEC-017](decisions.md#dec-017), [DEC-019](decisions.md#dec-019), [DEC-033](decisions.md#dec-033), [DEC-044](decisions.md#dec-044)

## Build An Exercise Catalog

A professor keeps private [exercises](glossary.md#exercise), publishes them to
the shared library or unpublishes them. Another author's public exercise is
copied into a private, owned exercise before it is assigned. A copied link
does not grant access to an exercise.

- **Story:** [US-09](https://github.com/team-ok-ITPD/team-OK-itpd/issues/111)
- **Behavior:** [FR-009](functional-requirements/fr/FR-009.md)
- **Access model:** [Roles and access](roles-and-access.md#exercise-audience)
- **Decisions:** [DEC-017](decisions.md#dec-017), [DEC-020](decisions.md#dec-020)

## Create An Exercise

A professor creates an exercise in one of three ways: by uploading a project
ZIP with a separate ZIP of hidden tests, by authoring the project in browser
VS Code and saving it, or by generating it with an AI provider from a short
topic. Visible sample tests reach students; hidden tests run only on the
server. A generated exercise is saved only when its tests run in Docker and at
least one hidden test fails on the buggy code.

- **Quality requirement:** [QR-01](quality-requirements/qr/QR-01.md)
- **Guide:** [Teaching workflow](teaching-workflow.md)
- **Decisions:** [DEC-052](decisions.md#dec-052)

## Assign Exercises To Groups

A professor assigns an exercise to one of their groups with an optional
deadline for that group, changes the deadline, unassigns it, or closes it
early. Closing is final and opens the results.

- **Story:** [US-09](https://github.com/team-ok-ITPD/team-OK-itpd/issues/111)
- **Behavior:** [FR-010](functional-requirements/fr/FR-010.md)
- **Access model:** [Roles and access](roles-and-access.md#groups-and-assignments)
- **Decisions:** [DEC-033](decisions.md#dec-033), [DEC-035](decisions.md#dec-035), [DEC-040](decisions.md#dec-040), [DEC-045](decisions.md#dec-045), [DEC-046](decisions.md#dec-046), [DEC-047](decisions.md#dec-047)

## Solve An Exercise In VS Code

A student opens an assigned exercise in browser-based VS Code, a
[workspace](glossary.md#workspace) with Python, pytest and the debugger ready,
and uses **Test** to run the sample tests while reproducing and fixing the bug.
A student can instead pull the exercise into desktop VS Code with a one-time
code.

- **Stories:** [US-02](https://github.com/team-ok-ITPD/team-OK-itpd/issues/29), [US-03](https://github.com/team-ok-ITPD/team-OK-itpd/issues/30), [US-05](https://github.com/team-ok-ITPD/team-OK-itpd/issues/32)
- **Behavior:** [FR-005](functional-requirements/fr/FR-005.md)
- **Decisions:** [ADR-001](architecture/adr/ADR-001.md), [ADR-003](architecture/adr/ADR-003.md)

## Submit A Trusted Fix

**Submit** sends the student's code from VS Code without signing in again. The
server [verifies](glossary.md#verification) it with the sample and hidden tests
in a fresh, locked-down container and records only that result. A student may
resubmit until the deadline, and failing attempts are kept.

- **Story:** [US-04](https://github.com/team-ok-ITPD/team-OK-itpd/issues/31)
- **Behavior:** [FR-011](functional-requirements/fr/FR-011.md), [FR-012](functional-requirements/fr/FR-012.md)
- **Quality requirement:** [QR-02](quality-requirements/qr/QR-02.md)
- **Decisions:** [ADR-004](architecture/adr/ADR-004.md), [DEC-037](decisions.md#dec-037), [DEC-048](decisions.md#dec-048)

## Review Results

After the deadline or closure, a professor sees each student's tests passed,
grades each counted submission with optional feedback and exports the results
and grades as CSV. Debug GYM stores the grade as entered and does not calculate
it. Students see the grade and feedback on their results page. An optional AI
review, run once by a background worker, flags suspicious submissions as
advice only.

- **Decisions:** [DEC-042](decisions.md#dec-042), [DEC-043](decisions.md#dec-043), [DEC-047](decisions.md#dec-047), [DEC-049](decisions.md#dec-049)

## Practise Freely

A student practises on public bugs that are never graded, keeps copies in
**My workspace** and writes private bugs of their own, which cannot be
published.

- **Decisions:** [DEC-020](decisions.md#dec-020), [DEC-050](decisions.md#dec-050)

## No Longer In The Product

The legacy prepared-exercise catalog was removed before the handoff. With it
went three capabilities that the current product does not provide:

- plain-language search for a prepared exercise
  ([FR-001](functional-requirements/fr/FR-001.md));
- analytics events for each core-task step
  ([FR-014](functional-requirements/fr/FR-014.md), [analytics plan](analytics.md));
- the catalog search's operating signal
  ([FR-013](functional-requirements/fr/FR-013.md), [observability plan](observability.md)).

Their requirement records remain unchanged; whether to retire or reimplement
them is a team and Customer decision.
