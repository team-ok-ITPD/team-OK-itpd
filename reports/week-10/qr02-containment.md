# QR-02 Submission-Verification Containment Check

**Date:** 2026-12-03.
**Baseline:** `94149615f524139259c932027e1b38366f160d7e` on `main`.
**Script:** [`scripts/qr02_containment.py`](../../scripts/qr02_containment.py).
**Raw output:** [`evidence/qr02-containment.json`](evidence/qr02-containment.json).
**Environment:** team member's Linux laptop, 4 CPUs, Docker 29.1.3, image
`debug-gym-ide`. This is not staging, the university VM or Customer acceptance.

## What Was Checked

The script submits code with the container settings of `verify()` in
`app/v2/debug_gym/core/runtime.py` ([ADR-004](../../docs/architecture/adr/ADR-004.md)):
no network, read-only mount, 256 MB memory, half a CPU, 64 processes, no
capabilities, `no-new-privileges`, a non-executable `/tmp`, and a 35-second wait.
Load cases pass through the real `VerificationGate` with two runners, eight queued
requests and a 10-second wait. The exercise is a synthetic two-test Python project.

## Results

| Case | Observed |
| --- | --- |
| Probe: TCP to 1.1.1.1, DNS lookup, write to `/work`, write to `/etc`, read `/etc/shadow`, Docker socket, executing from `/tmp` | All blocked; only the `lo` interface exists; effective capabilities are zero; `/work` holds only the submission |
| Endless loop alone | Stopped at the 35-second wait after 35.5 s; 0/2 |
| Fork bomb alone | Stopped at the 35-second wait after 37.4 s; 0/2 |
| Memory hog alone | Killed by the memory limit (OOM) after 2.3 s; 0/2 |
| Honest submission alone | 2/2 in 1.0 s |
| One endless loop and five honest students at once | All five 2/2; the slowest finished after 4.9 s, including queueing |
| One fork bomb and five honest students at once | All five 2/2; the slowest finished after 6.4 s, including queueing |
| Two endless loops, then one honest student | The student received "busy" after 10.0 s |

An earlier exploratory run the same evening, with the same settings, gave
equivalent outcomes (fork bomb stopped after 36.0 s; five students within
5.3 s and 6.2 s). The final-exam deck quotes that run.

## Conclusion

- No submission reached the network, wrote outside `/tmp` or read a protected file.
- Runaway submissions are stopped, but after about 35–37 s, which misses the
  30-second stop in [QR-02](../../docs/quality-requirements/qr/QR-02.md)'s
  response measure. Lowering the wait in `verify()` is a candidate fix, not yet
  made.
- One runaway does not prevent other students' verification. Two concurrent
  runaways occupy both runners, so an honest submission is refused as busy
  after 10 s. This is ADR-004's stated tradeoff, now measured.

## Limits

- This checks the verification containers only. It is not
  [QR-02 QRT-01](../../docs/quality-requirements/qr/QR-02.md#qrt-01), which
  requires five concurrent learner workspaces and their health checks; the
  browser VS Code containers were not tested, so QRT-01 stays `Not verified`.
- One host, each case run once per run, two runs in total, a two-test exercise.
- No deployed environment, real learners or real deadline load.
