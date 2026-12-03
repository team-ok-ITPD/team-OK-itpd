# Separate Technical Rehearsal And AI Disclosure

## Human Sessions And Separate Technical Rehearsal

The team confirmed on 2026-11-28 that P-01, P-02 and P-03 were conducted
with real people. The separate agent-driven technical rehearsal below is
not one of those sessions. Its simulated questionnaire scores must not be
attributed to any participant or used in the human usability results.
AI assistance in preparing documentation does not mean AI conducted the
human sessions.

## 2026-11-27: Separate Agent-Driven Technical Rehearsal

OpenCode with GPT-6 Astra followed the user-provided participant worksheet
against a disposable local copy of Debug GYM v2 at commit
`53ee0487cec87b1229bf1c4f45853474d3ee16e6`.
It created demo data, used the browser to navigate the student practice flow,
edited the exercise and ran its tests, then restored the disposable exercise
for the second task and returned to its description for the third task.

The initial IDE launch required an explicit Docker Desktop socket setting.
The exercise tests changed from one failure and two passes to three passes;
the subsequent submission returned HTTP 403. The reset restored the expected
test failure. Browser back navigation was interrupted by a dialog, so the
exercise description was reopened at its previously visited address.

The requested standalone report was saved to the user's Downloads folder.
It explicitly labels the run and questionnaire scores as an AI simulation.
Setup included reading seed code containing solutions, so independent
discovery of the bug is not claimed. This is not a counted human usability
session, a quality-requirement verdict or Customer acceptance.

The product source was not changed. Follow-up recommendations in the report
require team review; no acceptance or implementation decision was made.

## 2026-12-03: Professor Pre-Demo Rehearsal

Codex pulled `main` (`cd0fffb`) before editing and checked local changes with
synthetic demo accounts. This technical rehearsal is separate from the human
usability sessions above and makes no Customer acceptance claim.

- Reproduced assignment failure in the browser when a group had a closed round.
  Reassignment now archives the old round, retains its attempts and starts a new
  active assignment. The same browser flow then succeeded.
- Imported real project/sample and hidden-test ZIPs through the browser. The
  exercise showed three visible and two hidden test functions and was assigned
  to an owned group without a deadline.
- Actual Python and JavaScript verification containers observed 3/3 visible
  samples, 3/5 for buggy source and 5/5 after correction. Hidden test files were
  excluded from student pages, pairing payloads and student workspaces.
- Submitted two synthetic attempts through the real authenticated IDE callback:
  one stored 3/5 and another 5/5. The demonstration assignment remains open for
  the owner to demonstrate manual closure, results and CSV.
- Rehearsed generation in a disposable database with a controlled provider
  response, the real configured MD and actual Docker verification, then saved
  a private exercise. This proves the local flow, not external provider access.
- Built the local student image overlay with extension 0.2.2, launched browser
  VS Code, ran its three visible tests and checked platform reachability from
  the container. Native VS Code button interaction was not independently
  observed; transport/author-save behavior has automated extension coverage.

Verification: 283 Django tests, five professor UI behavior tests, 11 extension
tests and 11 root product tests passed. Migration drift, strict MkDocs,
repository Markdown lint and whitespace checks passed. Compose configuration
was valid. A full legacy Compose image rebuild was started but canceled during
the fresh code-server base-layer download; it is not claimed complete. The
updated v2 overlay image built and ran successfully from the existing local base.

Initially no credentials were configured locally. After the owner saved them,
the OpenRouter connection check succeeded and the actual professor generation
form returned HTTP 302 to a newly created private exercise, `Counting Zeros in a
List`. Its configured MD rules produced three visible and five hidden tests.
Real Docker verification observed 3/8 for the generated buggy source and 8/8
for an independently corrected in-memory candidate. No reference solution was
stored. No key value, deployment, release or Customer acceptance is claimed.
