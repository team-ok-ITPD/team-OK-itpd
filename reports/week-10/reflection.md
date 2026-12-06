# Project reflection

Written by [@adelazzi](https://github.com/adelazzi) from the project record
with AI assistance.

## Lessons learned

The product reached the Customer's acceptance, but the steps around it came in
the wrong order: the release followed the demo instead of preceding it, and
`main` was not protected against failing changes. Checking the product the way
a new user meets it, from a clean checkout, found problems that green tests
missed.

## Lesson 1

**What happened:** the Customer accepted the product at the 4 December demo
day, but [REL-10](../../docs/project-plan.md#rel-10) was cut on 6 December, so
the build the Customer saw is not identified by a release tag (see the
[Week 10 deviations](README.md#deviations)).

**Lesson:** a review or demo is only evidence for a release when the release
exists before the meeting.

**Next time:** cut and deploy the release first, then show that exact tag to
the Customer.

## Lesson 2

**What happened:** after the release, Dependabot pull requests that raised
Django to 6.1 were merged although their test check had failed, and `main`
failed its product checks until
[#244](https://github.com/team-ok-ITPD/team-OK-itpd/pull/244) and
[#247](https://github.com/team-ok-ITPD/team-OK-itpd/pull/247) restored the
release versions.

**Lesson:** a green pipeline only protects the product if a red one blocks the
merge.

**Next time:** make the product checks required on `main` from the first
sprint, and review dependency updates like any other change.

## Lesson 3

**What happened:** during the handoff preparation, following the quick start
from a fresh clone showed that `run.py --demo` misread Django's shell output,
although all automated tests passed (see the
[Week 10 AI usage record](ai-usage.md)).

**Lesson:** tests check the code, not the first-run experience of a new
operator.

**Next time:** repeat the README quick start from a clean clone before every
release.
