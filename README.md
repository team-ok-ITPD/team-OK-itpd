# Debug GYM

**Team 02**

Debug GYM is a project focused on designing and developing a practical, interactive platform for improving debugging skills through realistic software-engineering challenges and guided practice.

## Overview

Modern software development depends not only on writing code, but also on diagnosing and fixing defects efficiently. Debug GYM aims to provide a structured environment where learners and developers can strengthen their debugging workflows through realistic tasks, feedback, and progressive learning experiences.

This repository is a work in progress for the ITPD course. It captures the project's research, requirements, product direction, prototypes, implementation, and weekly evidence.

## Current Report

- [Week 9: Acceptance Review and Handoff Preparation](reports/week-09/README.md)
- [Week 7: Usability Test Design and the Week 7 Release](reports/week-07/README.md)
- [Week 6: Product Analytics and Observability](reports/week-06/README.md)
- [Week 3: Planning and the Minimum Usable Product](reports/week-03/README.md)
- [Week 2: Requirements and Prototyping](reports/week-02/README.md)
- [Week 1: Research and Kickoff](reports/week-01/README.md)

## Setup and Documentation

- [Setup and run](docs/setup.md)
- [Documentation site](https://team-ok-itpd.github.io/team-OK-itpd/)
- [Documentation index](docs/index.md)

## Maintained Documentation

- [Product vision](docs/product-vision.md)
- [Roles, capabilities and access](docs/roles-and-access.md)
- [Functional requirements](docs/functional-requirements/README.md)
- [Quality requirements](docs/quality-requirements/README.md)
- [Architecture and decisions](docs/architecture/README.md)
- [Glossary](docs/glossary.md)
- [Decisions](docs/decisions.md)
- [Assumptions](docs/assumptions.md)
- [Research](docs/research/)

## Project Goals

- Explore existing debugging training and evaluation platforms.
- Identify useful patterns from current tools and research.
- Define a clear value proposition for a debugging-focused learning environment.
- Structure the project around realistic debugging tasks and workflow practice.
- Build a foundation for future implementation and iteration.

## Why Debug GYM?

Software debugging is a critical skill, yet many learning resources focus on coding rather than the process of finding and fixing real defects. Debug GYM addresses this gap by emphasizing:

- Realistic debugging scenarios.
- Structured problem-solving workflows.
- Progressive difficulty levels.
- Practice grounded in software-engineering contexts.
- Support for learning through iteration and feedback.

## Repository Structure

```text
.
├── .github/                       # Issue forms and GitHub workflows
├── app/                           # Exercise catalog server and browser UI
├── docs/                          # Maintained documentation
│   ├── architecture/              # Context, containers and ADRs
│   ├── functional-requirements/   # Product behavior specifications
│   ├── quality-requirements/      # Quality scenarios and priorities
│   ├── research/                  # Research and product comparisons
│   ├── assumptions.md
│   ├── decisions.md
│   ├── glossary.md
│   ├── index.md
│   ├── product-vision.md
│   └── setup.md
├── exercise/                      # Learner-facing buggy exercise and tests
├── exercise_author/               # Reference implementation for validation
├── product_tests/                 # Product and exercise-contract checks
├── reports/                       # Weekly project reports and evidence
│   ├── week-01/                   # Research and kickoff
│   ├── week-02/                   # Requirements and prototyping
│   ├── week-03/                   # MUP verification
│   └── week-04/                   # Current meeting evidence
├── runners/                       # Optional cross-platform launch entry points
├── scripts/                       # Container and documentation helpers
├── .gitignore
├── .lycheeignore
├── .markdownlint-cli2.jsonc
├── AGENTS.md
├── CHANGELOG.md
├── compose.yaml
├── CONTRIBUTING.md
├── Dockerfile
├── LICENSE
├── README.md
└── mkdocs.yml
```

## Project Status

Debug GYM is under active development as part of the ITPD course. The reports and documentation record the team's progress, verification evidence, decisions, and outstanding requirements.

## Dummy data

Run these from `app/v2/debug_gym/`. Demo accounts end in `@demo.debuggym.test`,
and `--reset` and `--delete` touch only their data.

```bash
python manage.py seed_demo             # add the demo data once
python manage.py seed_demo --reset     # delete it and add it again
python manage.py seed_demo --delete    # delete it only
python manage.py seed_demo --no-verify # skip running tests in Docker
```

The data shows:

- groups with a course and group number, plus one archived group
- a withdrawn assignment
- a bug with hidden tests
- a public bug a student copied into My Workspace
- an agent review with one flagged submission
- test counts on submissions

The test counts come from running each bug's tests in the `debug-gym-ide`
image. Without Docker or that image, the command still works but records no
test counts.
