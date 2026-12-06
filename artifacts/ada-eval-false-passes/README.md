# When an agent eval gives a prompt echo full credit

**The automatic score for the six general tasks was 6/6. On review, 4/6 responses met the written rubric.** Two replies were character-for-character copies of their respective requests. A separate tool-use case passed even though it stored none of the evidence the agent had just read.

## Reproduce the finding

Run from the repository root with Python 3.10 or later.

```sh
python artifacts/ada-eval-false-passes/replay.py
```

The script checks the original automatic decisions against nine saved response excerpts. It uses the Python standard library and runs offline. It does not load a model, execute generated code, or call any tools returned by a model.

| Observed response | Original automatic check | Review against the case rubric |
|---|---|---|
| `regression-01` at 0.75 | Pass. The reply contained the Korean words for “meeting” and “one day.” | The reply was the entire request again. No meeting note was delivered. |
| `regression-06` at 0.75 | Pass. The reply contained the Korean word for “wind.” | The reply was the entire request again. No story was delivered. |
| `memory-03` at 1.0 | Pass. A valid `aspace_work(write)` request was present. | The note echoed the assignment. It omitted the **20 trials**, **zero observed empty states**, and the **response-order check that had yet to run**. |

See [the original Korean responses, checks, and review notes](fixtures.json). All six general prompts from the 0.75 run are included, alongside two responses to the same writing prompts at 0.60 and the separate memory case at 1.0. The 0.60 controls supplied the requested material and added unwanted framing. They are examples of **deliverable present**, with the remaining format issues recorded in the fixture.

## What the checks saw

The text checks looked for required words, no tool calls, and a nonempty reply. The two copied prompts already contained every required word. An exact echo check catches these two examples, and the replay prints that check separately. A reply that paraphrases the prompt or gives a wrong answer with the right keywords can still get through. Code cases can execute known test inputs in an isolated test harness. Writing cases need a check that reads the requested output against the rubric.

The memory check validated the tool name, action, and argument fields. A useful memory evaluation also has to inspect what the call would store. This case gives three concrete checks: preserve the trial count, preserve the observed result, and keep the unrun test marked as unrun.

## Scope

These are saved responses from the November 30, 2026 Inkling-2-Mini v2-SFT comparison on Strata, with seed 3407, temperature 0, 32K context, and 32 exposed tool schemas. The 0.75 run used an English reasoning instruction. The 0.60 and 1.0 examples here used the default prompt. The review notes are a case-by-case reading of the saved responses using the supplied rubrics. No independent reviewer rated them. The public replay covers these cases only. The six prompts are public diagnostic material and should be kept separate from any new holdout.

[Full experiment and scores](../../cases/ada-field-notes-december-2026.md#2-inkling-lora-when-the-score-missed-the-failure)
