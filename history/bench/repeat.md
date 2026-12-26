# Repeating the JSON comparison after a host suspension

During the [first explicit handoff comparison](snapshot.md), the Windows
host entered sleep during native row 14. Only the CLI thread start was
recorded. The process returned code 124, elapsed time was 12,502.86 seconds
and token usage is unavailable. A 300-second process timeout cannot ensure
an elapsed limit while its supervisor is suspended. We continued from
row 15 with the files left by the failed turn.

This decision was made during that run, after detecting the interruption
and before running the repeat. It is a response to an infrastructure issue.
The original 96 assignments and their scores remain in the study.

## What we will compare

1. Report every observation from the first run. Show its planned gate and
   the actual elapsed time. Do **not** count this gate as evidence of an
   efficiency gain. Do not subtract sleep time, impute missing token usage
   or replace row 14. The next native conversation may have lacked a file
   that was expected from the interrupted task.
2. As a sensitivity check only, show the first run with the entire affected
   project/block history removed on **both** arms. Also show all pairs that
   completed on both sides. These comparisons describe the data. Neither
   earns a pass for the first run.
3. After the existing schedule and the separate bypass check, run all **96**
   assignments once more with new conversations, new workspaces and the
   same three sets of writer text. Do not call the writers again. Keep the
   same task order, CLI, model settings, XML, expected files and answers,
   snapshot bytes and 300-second process limit. Verify that all original
   task and input digests match the first run. Request protection against
   idle sleep while on AC power. Do not change the computer's power plan.
4. Keep every repeat result, including errors. Apply the [same quality,
   timing and token rules](snapshot.md#decision-rule) to the repeat alone.
   For an efficiency claim, also require **all 96** turns to complete with
   usage and no suspension. No additional repeat for a poor result.
5. Report the two runs separately. Repeated questions, shared caches,
   time-of-day effects and the activity of a personal machine limit
   generalization. We did not compare the JSON workflow against a script.

See [both results](results.md#an-explicit-json-handoff), the
[first assignments](evidence/snapshot.json) and the [full repeat](evidence/repeat.json).
