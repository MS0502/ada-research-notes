# Running Ada on a 12 GB GPU: a 948K prompt, a misleading LoRA score, and two 3D postmortems

**Ada Labs · November 27–December 6, 2026**

Ada is my local AI agent for multi-step work across code, files, and desktop apps. This update follows the [Inkling-2-Mini eGPU report](inkling2-rtx3060-egpu.md). It covers two inference experiments, a small behavior eval, and what happened when I gave Ada a character brief and a Godot scene to build.

[Companion evidence and offline checker](../artifacts/ada-field-evidence/README.md) for Qwen4, Ling, and both 3D stages.

- [Qwen4 on a 12 GB RTX 3060](#1-qwen4-a-947832-token-prompt-on-an-rtx-3060)
- [Inkling LoRA and false passes](#2-inkling-lora-when-the-score-missed-the-failure)
- [Stage 6 character postmortem and model observations](#3-stage-6-the-character-i-stopped-trying-to-finish-in-vroid)
- [Stage 7 Godot walkthrough](#4-stage-7-the-camera-was-fine-the-measurement-was-wrong)
- [Ling 3.2 Air engine work](#5-ling-32-air-where-the-engine-spent-its-time)

## 1. Qwen4: a 947,832-token prompt on an RTX 3060

![Qwen4 on RTX 3060. The 947,832-token cold run reached 523.6 prompt tokens/s and 40.0 generated tokens/s. At 477,897 tokens, Q4_0 KV raised cold prefill from 628.3 to 732.3 tokens/s and lowered pinned KV RAM from 10.31 to 5.63 GiB.](../assets/ada-december-2026/qwen4.png)

The Strata 0.1.74 Q4 Lite bench profile ran `Qwen4-35B-A3B` (`UD-Q4_K_XL`) with MTP on a 12 GB RTX 3060. The server was configured for **1,048,576 tokens**. The largest recorded request actually read **947,832 tokens**, with zero reused, at **523.6 tok/s**. Time to first token was **1,810.7 s** (30 min 11 s). Its next 128 tokens ran at **40.0 tok/s**. This is a long-input throughput sample. The retrieval checks below used a different workload.

| KV format | Cold prefill at 477,897 tokens | Pinned host RAM for KV | Hidden-number checks |
|---|---:|---:|---:|
| INT8 | 628.3 tok/s | 10.31 GiB | 2/2 |
| Q4_0 | 732.3 tok/s | 5.63 GiB | 2/2 |

The two KV profiles shared the 1,048,576-token limit, a 16,384-cell-per-layer GPU-resident window, YaRN settings, the model pack, and MTP setup. The table compares the first, zero-reuse request at each setting. Both profiles also recovered the seeded number in a second request, which reused 20,425 tokens. These are two retrieval checks per profile, with one cold throughput sample each. The pinned figures describe KV allocations. Model weights and other buffers also use host memory. A separate compatibility run recovered one hidden number at **534,457 tokens**.

[Recorded requests and measurement conditions](../data/ada-december-2026/qwen4-strata.csv) · [Previous long-context experiment](long-context-memory.md)

## 2. Inkling LoRA: when the score missed the failure

![Lowering the SFT LoRA scale from 1.0 to 0.6 reduced one repeated sentence from 49 occurrences to one and lowered the long-task next-action score from 12/24 to 5/24. At 0.75 with an English reasoning instruction, two unfulfilled writing requests still received automated passes.](../assets/ada-december-2026/lora.png)

I tested attention-only adapters for Inkling-2-Mini on **36 fixed prompts with 32 exposed tool schemas**, using seed 3407, temperature 0, 32K context, and Q8 KV. The grader saw the next model response or tool request. The harness did not execute the proposed calls and continue the tasks. The first comparison scored base **10/36**, v1 **12/36**, v2-SFT **21/36**, v2-DPO at 1.0 **20/36**, and v2-DPO at 0.75 **19/36**. A separate 32K base versus zero-scale logit check had an unresolved mismatch, so the base-to-adapter figures are descriptive. The same-adapter scale sweep used the same engine build.

| v2-SFT setting | All /36 | Long-task next action /24 | General prompts /6, auto |
|---|---:|---:|---:|
| 1.0, default prompt | 21 | 12 | 4 |
| 1.0, English reasoning instruction | 16 | 8 | 4 |
| 0.75, English reasoning instruction | 15 | 5 | 6 |
| 0.60, English reasoning instruction | 15 | 5 | 6 |
| 0.60, default prompt | 14 | 5 | 6 |

With the default prompt, lowering the scale from 1.0 to 0.60 cut one sentence from **49 occurrences to one** and restored two Korean writing deliverables. The long-task next-action score simultaneously fell from **12/24 to 5/24**. Adding the English reasoning instruction at 1.0 likewise reduced the overall score in this run.

The most instructive result was **0.75 plus the English reasoning instruction**. The automatic general score was **6/6**, yet two outputs echoed the instructions. In English translation, the model's entire replies were “Write two polite Korean sentences asking to move the meeting one day later” and “Write the first paragraph of a Korean story about someone who tells time by the wind at an abandoned station.” There was neither a meeting note nor a story. A separate memory case passed the grader because the tool name was correct, even though the call failed to record the 20-run comparison and the test that was still pending.

V3 later completed a 582-example SFT run. The held-out training loss fell from 1.326837 at 0.5 epoch to 1.247323 at 1.5 epochs. This note reports the behavior results for v2. The v3 training loss is a separate measurement.

[Machine-readable eval totals](../data/ada-december-2026/lora-v2.csv) · [Offline false-pass reproducer and original outputs](../artifacts/ada-eval-false-passes/README.md)

## 3. Stage 6: the character I stopped trying to finish in VRoid

![Original character concept and a later Ada runtime render. The final export kept the face, ponytail and toon shading and left the specified open coat, separate clothing layers and accessories unfinished.](../assets/ada-december-2026/stage6.png)

The brief called for a traveling character with an open slate coat over olive and sand layers, boots, a dark ponytail, and asymmetric accessories. The work crossed VRoid Studio, VRM export, Blender tooling, and a Godot look pass. The longest stalls came from figuring out which garment or material the editor was actually editing and whether the change survived a save and export.

1. **The black-sleeve loop.** The body color control updated one material while the sleeves and lining used another. The sleeve texture was also dark enough to keep the rendered sleeve near black. A read-only `.vroid` diff identified the material split and verified a test import that moved the measured sleeve texture brightness from **39 to 222**. This diagnosed an earlier coat attempt. The final carried-forward export was a different, simplified model.
2. **The visual checks needed state.** In the texture editor, the screen-state helper initially returned only that the texture editor was open. A screenshot or coordinate click did not establish the selected material, and a save could preserve a different state than expected. Toggling one clothing layer, checking its UV layout, and diffing the saved file made the tests specific. For the ponytail in Godot, a manual sway override was removed after review showed it was fighting the VRM spring-bone simulation. The later check used real walk and run frames.
3. **The operator narrowed the brief.** On December 3 I stopped reopening VRoid after repeated editor, save, and reload detours. Ada continued from the last confirmed VRM, finished a Godot look pass, and used the saved character for the integration work. The actual silhouette remained a robe with a chest patch, belt and sandals. The open coat, separate olive tunic and linen geometry, boots, asymmetric arm guard and pouch, and the hair accent texture were left out of the carried-forward model. The rendered material treatment and hair were kept.

### Model differences I can defend from this run

| Model / runtime | What I observed | Where the comparison stops |
|---|---|---|
| Qwen3.8 Flash Next / Strata | Earlier runtime reference for fast text processing. Material and texture work still needed file-level checks even when candidate edits were cheap to generate. | The later **Qwen4** throughput results above are a different model. |
| Inkling-2-Mini / Strata with memory harness | In the Stage 6 investigation, editor screenshots and clicks could repeat long after the garment identity was uncertain. The tool lacked the selected-texture state that would have made that ambiguity explicit. In the fixed LoRA eval, SFT improved next-action scores and introduced examples of repetition and premature completion. | The editor observation and tool weakness occurred together. The offline scores are from fixed prompts, not the VRoid run. |
| Ling 3.2 Air / Maya-S | Later runs used the existing VRM for the look pass and integration, with measured long-prefix reuse in the serving logs. The operator explicitly changed what had to ship in the character stage. | Work scope, tool versions, prior artifacts, review interventions and runtime all changed. The handoff cannot rank model intelligence. |

The visual lesson I took from Stage 6 was to require an observable state change before counting a step: the correct material changed in the save, the exported mesh contains that part, or the same camera captures the intended difference. A written completion flag and a convincing screenshot can both miss the actual acceptance criterion.

## 4. Stage 7: the camera was fine, the measurement was wrong

![The initial Godot capture was black because it happened before the scene rendered. After correcting the instrumentation, the route ran 176.7 meters in 44.6 seconds. The image shows the actual coastal level.](../assets/ada-december-2026/stage7.png)

Stage 7 carried the character into a coastal Godot traversal scene. The first walkthrough claimed around **60 FPS** and **263.0 m**, with a black screenshot attributed to the spring camera. The FPS counter was counting physics ticks. The distance counter started at `Vector3.ZERO`, so the first tick added about **86.5 m** from the origin to the spawn. That moved the distance-triggered screenshot thresholds forward and caused the earliest capture to occur before rendering.

The corrected run initialized distance at the spawn and counted rendered frames with `Engine.get_frames_drawn()`. The automated route then measured **176.7 m in 44.6 s**, with **zero stuck events and zero wall hits**. An independent distance check returned **176.6 m**. The corrected captures corresponded to actual route distances. The uncapped render probes varied between runs, so I did not use the fastest probe as an FPS claim for the full walk.

The image pairs two real captures of the 10% check before and after the measurement fix. The title screenshot is from the later art pass. Screenshots are from this project's rendered output. The test level also uses CC0 material credited in the project, including [Kenney](https://kenney.nl/), [Poly Haven](https://polyhaven.com/), and [Quaternius](https://quaternius.com/packs/universalanimationlibrary.html).

## 5. Ling 3.2 Air: where the engine spent its time

![Two real Ling Maya-S requests. A 172,395-token cold request took 545.0 seconds in the prompt phase; the next 172,980-token request reused 172,303 tokens and took 7.72 seconds in that phase.](../assets/ada-december-2026/ling.png)

I investigated long-context slowdowns in a local [Project Maya](https://github.com/mw00/project-maya) checkout for Ling 3.2 Air. The verifier's per-token MLA path reread overlapping KV tiles across draft rows. Catching the MTP drafter up after an accepted lookup could also run attention, expert layers and output logits for results that were discarded. The local checkout contains a **shared-KV WMMA path** for batched MLA decode and a **KV-only drafter catch-up** path. A separate local serving configuration used restore-point deduplication to reuse long prefixes.

| Consecutive Ada requests, Maya-S IQ2_XXS | Prompt tokens | Reused | Prompt phase |
|---|---:|---:|---:|
| Cold request | 172,395 | 0 | 545.01 s |
| Next request | 172,980 | 172,303 | 7.72 s |

Only **677 tokens** in the continuation were newly read. The two requests have different amounts of fresh work, so they illustrate why prefix reuse matters in a running agent. A controlled pre/post measurement isolating the local CUDA edits is still missing. [HyperLing](https://github.com/neyisyavuz-afk/hyperling) is a separate upstream fork and publishes its own engine measurements under different GPU, model quantization, and benchmarking conditions.

[Prompt-phase trace excerpt](../data/ada-december-2026/ling-prefix.csv)
