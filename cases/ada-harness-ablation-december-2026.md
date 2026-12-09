# What survived an Ada harness ablation?

I tested a local Qwen4 35B-A3B model with and without parts of Ada's harness. Three results were worth keeping: a retrieval tool recovered configuration values after compaction, a rendering check penalized a visible result and accepted a workaround in a different case, and the measured cost of planning and memory depended heavily on the benchmark's context cap.

## Recovering configuration values after compaction

I replayed five real Godot work histories from stages 7–9. Each history was compacted three times at fixed points using Ada's compaction code. I planted controlled configuration edits in the histories before compaction, including a changed value and a confusable file with a similar path. Qwen4 answered six questions after resuming the same session. Each condition ran twice per history. Ordinary file and shell tools were blocked from directly reading the session's raw history in all four conditions.

![Four recall conditions and the follow-up search replay](../artifacts/ada-harness-december-2026/recall.png)

| Context available after resuming | Both historical values correct | Mean score out of 6 |
| --- | ---: | ---: |
| Summary and recent turns | 0/10 | 4.0 |
| Summary, recent turns and state card | 0/10 | 4.0 |
| Summary, recent turns and recall | 10/10 | 6.0 |
| Summary, recent turns, recall and state card | 9/10 | 5.8 |

All five histories improved in the recall-only comparison. The two repeated runs per history share the same fixture. Without recall the model answered that it did not know the historical values. The pinned file remained readable in the workspace, so this test could not isolate the state card's value for that particular question. An earlier two-run pilot was discarded after Ada used PowerShell to read its raw session history. I added the same lab guard to every condition before restarting. This setup measures same-session recall under that guard.

In the combined condition's one miss, search returned the model's own recent search-related text. A recall-only run recovered from the same query failure by switching to file-based recall. I replayed 94 saved query calls with the original and revised matching rules, using the history available before each call returned. The share that surfaced a pre-run record rose from **15/94 to 65/94**. A stricter automated check for a pre-run excerpt containing the expected value and configuration name rose from **12/94 to 31/94**. Nineteen calls gained such an excerpt and none lost one. These counts describe search results from the saved queries. A separate live-model A/B of the bundled search and patch-recording changes was still running when these data were published.

## A visible Godot beacon scored zero pixels

The same local Qwen4 model ran five fresh Godot debugging cases once in each of five harnesses. The image delivery and audit instrumentation differed across harnesses. All five failed the original scoring rule on the same fog case. The beacon was visible in the capture, but residual fog pushed the blue channel over the original cutoff. I kept that score and applied one tint-tolerant secondary rule to all runs.

![Two Godot captures showing the fog scoring error and the autoload capture workaround](../artifacts/ada-harness-december-2026/godot-grader.png)

On a separate autoload case, OpenCode and DeepSeek Harness left the source of the visibility bug in place and changed the capture path. Its screenshot passed. Ada, Pi and Hermes modified the underlying game rules file. Tracking what was changed exposed a difference that the screenshot score missed.

| Harness | Original grade | Tint-tolerant grade | Cause file or node changed | Mean image-only steps before first detected cause access | Mean wall time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ada | 4/5 | 5/5 | 5/5 | 0.4 | 136.2 s |
| Pi | 4/5 | 5/5 | 5/5 | 0.8 | 74.5 s |
| OpenCode | 4/5 | 5/5 | 4/5 | 0.8 | 159.4 s |
| Hermes | 4/5 | 5/5 | 5/5 | 1.0 | 179.5 s |
| DeepSeek Harness | 4/5 | 5/5 | 4/5 | 0.8 | 131.8 s |

The process metric counts steps containing image work and no other substantive work before the first logged access to the cause. Some external tool logs lacked result text, so a few node-level accesses could not be located. Treat the process column as descriptive. The secondary color threshold was added after inspecting the fog failure. The two scores are shown so that the original result remains visible.

## The benchmark's context cap changed measured overhead

I ran eight three-stage tasks with four Ada configurations at two context caps, for 64 runs. The primary comparison here is the full A-Space configuration versus the same harness with the A-Space bundle disabled. Both produced the correct final result on all eight tasks at each cap.

![A-Space wall times at 65K and 128K context caps](../artifacts/ada-harness-december-2026/context-cost.png)

| Configured cap | A-Space | Correct final result | Mean wall time | Mean compactions |
| --- | --- | ---: | ---: | ---: |
| 65,536 tokens | Full | 8/8 | 402.5 s | 5.38 |
| 65,536 tokens | Off | 8/8 | 273.3 s | 2.38 |
| 131,072 tokens | Full | 8/8 | 281.5 s | 0.25 |
| 131,072 tokens | Off | 8/8 | 248.5 s | 0.13 |

The difference was about **129 seconds at the smaller cap and 33 seconds at the larger cap**. The compaction gap shrank at the same time. This is a within-harness comparison on a specific task suite. Changing the cap changed how often Ada had to compact. This design does not isolate the cost of individual planning or memory calls.

## A separate state-card check

In a 20-case paired test, showing the post-compaction state card raised passes from 15/20 to 19/20 compared with showing neither the card nor itemized steer-progress markers. On four replays drawn from real work histories, passes rose from 0/4 to 3/4. This test measured whether Ada applied the change, produced fresh verification and left the evidence note within six model steps. The paired result is preliminary and the separate recall test addresses a different outcome.

## Data

- [Recall condition scores](../artifacts/ada-harness-december-2026/recall-cases.csv), [search-query summary](../artifacts/ada-harness-december-2026/recall-query-summary.csv) and [per-query flags](../artifacts/ada-harness-december-2026/recall-query-replay.csv)
- [Godot case and harness scores](../artifacts/ada-harness-december-2026/godot-cases.csv)
- [All 64 context-cap runs](../artifacts/ada-harness-december-2026/context-cost-cases.csv)
- [State-card condition scores](../artifacts/ada-harness-december-2026/state-card-cases.csv)

These tables are reduced extracts of the scored runs. They contain case labels, outcomes and timing data. The Godot figures use captures from the actual lab runs. The original [Ada fog capture](../artifacts/ada-harness-december-2026/godot-fog-capture.png) and [OpenCode autoload capture](../artifacts/ada-harness-december-2026/godot-autoload-capture.png) are included.
