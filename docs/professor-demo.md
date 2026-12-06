# Professor Demo Checklist

Use synthetic demo accounts and a local server with Docker running.
Keep existing student workspaces and credentials; do not reset the database.

## Import And Assignment

1. Open Create exercise as a professor and select Upload project.
2. Enter a title and choose Python. Upload `project-visible.zip` as the project
   and `tests-hidden.zip` as hidden verification tests. Leave optional fields
   blank; `main.py` is detected automatically.
3. Create and open the exercise. The prepared zero-counter example shows three
   visible test functions and two hidden verification functions.
4. Choose Assign to a group, select an active owned group and leave the deadline
   blank. The browser returns to the group's assignment table.
5. Assign to a second group if needed; its deadline is independent. Reassigning
   a closed round keeps its results in the archive and starts a fresh round.

The local rehearsal's prepared archives are in the user's Downloads demo folder.
The example is a zero counter: the buggy program skips the first list element.
Public samples cover an empty list and ordinary cases; hidden tests cover zero
as the first element and a list containing only zeros.

## Visible Versus Hidden Tests

1. Sign in as a synthetic student in the assigned group and open the workspace.
2. The page shows sample test source and the hidden count, but no hidden source.
   Browser VS Code and local pairing receive the same visible files only.
3. Run visible samples: the prepared buggy program passes **3/3**.
4. Make a small change and submit: server verification runs both suites and
   records **3/5**. Counts sent by the client are ignored.
5. Fix the zero-counting behavior and resubmit: backend results become **5/5**.
6. As professor, close the assignment and confirm the dialog to unlock results
   and CSV. Without a deadline, results stay hidden until manual closure.
7. Press **Grade** next to the student's result, save a grade and feedback, and
   export the CSV: its Grade column carries the saved value.

The local rehearsal retains an open demonstration assignment with two synthetic
students: one attempt at 3/5 and one at 5/5. A third student has no attempt.
It is left open so closure can be demonstrated, rather than pre-completing it.

## AI Generation

1. In professor Settings, select the provider and enter the existing endpoint,
   model and key privately. Save, then use Test saved connection.
2. Open Create exercise and select Generate with AI. Suggested prompt:
   `A small Python list-processing bug with an edge case at the first element.`
3. Use three visible samples and five hidden verification tests.
4. Generation reads the configured MD rules, validates the returned project,
   checks visible/total case counts and requires a failing hidden case.
5. Inspect the created exercise before assigning it. Keep the ZIP example as a
   reproducible fallback if the external provider is unavailable or rejects a request.

On December 3, the owner configured OpenRouter credentials and live verification
succeeded. The generated private exercise `Counting Zeros in a List` contains
three visible and five hidden tests. Its buggy source scored 3/8; an independently
corrected candidate scored 8/8 without storing a reference solution. Automated
request-routing tests still use controlled responses rather than live credentials.
