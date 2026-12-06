# Ada field evidence: five local inference and 3D cases

These are companion records for the [December field notes](../../cases/ada-field-notes-december-2026.md) and the [Inkling RTX 3060 report](../../cases/inkling2-rtx3060-egpu.md). The published files include numerical log excerpts, selected saved-file measurements, and rendered frames. The offline check uses Python 3.10+ and its standard library.

```sh
python artifacts/ada-field-evidence/verify.py
```

The checker recalculates measurements from the selected data and checks the capture files. A fresh runtime or renderer benchmark requires the original engine and hardware conditions. Some measurements below come from the walkthrough notes, and those are identified separately.

## Qwen4: nearly a million fresh tokens on a 12 GB RTX 3060

[Strata timing excerpts, KV allocation, and retrieval responses](qwen4.json) · [Recorded CSV](../../data/ada-december-2026/qwen4-strata.csv)

**947,832 fresh tokens in 1,810.095 seconds of engine prompt time**, at **523.6 tok/s**. The next 128 tokens took 3.203 seconds, or **40.0 tok/s**. The request's time to first output was about 30 minutes and 11 seconds. The context limit was 1,048,576 tokens. The largest input used INT8 KV and the separate 477,897-token KV test used YaRN scale 4 in both arms.

| 477,897-token test | INT8 KV | Q4_0 KV |
|---|---:|---:|
| First request, zero reused tokens | 628.3 tok/s | 732.3 tok/s |
| Pinned host RAM for KV | 10.31 GiB | 5.63 GiB |
| Hidden number at 90% and 50% of document characters | 2/2 | 2/2 |

On each profile, the 50% request reused 20,425 tokens. The reported prompt rates count newly read tokens. Pinned KV RAM is one allocation category. The timings are single observations per arm and the two retrieval cases use the same source document. These measurements establish the two retrieval outcomes and on-machine performance under the recorded settings.

For a fresh comparison, use Strata 0.1.74 Q4 Lite, the same `Qwen4-35B-A3B UD-Q4_K_XL` pack, MTP with three draft tokens, a 4,096-token prefill chunk, a 1,048,576-token limit, and a 16,384-cell GPU-resident KV window per QSA layer. Record the tokenizer's actual prompt count and keep request text, output cap, sampling, and available VRAM fixed. Restart or explicitly clear context to collect each cold sample. Use several documents and needle depths to test retrieval separately from throughput.

## Inkling: a silent zero-MoE contribution

[Same-input first-token records and short-generation result flags](inkling.json)

On the affected Strata fork, the host table marked some experts resident while the GPU's slot entry was `-1`. The CPU branch skipped the experts that the host considered resident. The GPU branch skipped entries that had no valid device slot. The local fix synchronized the device slot table before the forward pass. The measured symptom was a missing expert contribution in blocks 0 and 1.

| Case | First token matches reference, before → after | Top-20 overlap, before → after |
|---|---|---|
| `ko_open` | no → yes | 1 → 19 |
| `en_open` | yes → yes | 1 → 19 |
| `en_mid` | no → yes | 10 → 20 |

The reference was Unsloth's `llama.cpp b12651` using the corresponding `UD-Q4_K_M` weights. The artifact includes the exact token IDs, reference top-20 IDs and the saved fork top-six IDs so the first-token comparisons are independently checkable. The fork's top-20 totals are archived summaries. The broader short-generation check produced answer text in **0/9 → 7/9** cases. All nine runs ended with `length` on each build, so the count measures answer presence.

To retest, pass the same saved IDs to both builds in greedy mode and dump logits for the position that predicts the first output. Compare token IDs before decoding them to strings. Use the same KV, context, weights and runtime settings on both sides of the fix. The recorded diagnostic isolates a failure path. The main performance comparison also changed profile and memory availability.

## Ling 3.2 Air: prefix reuse on a live run

[Five consecutive prompt-phase traces](ling.json) · [Recorded CSV](../../data/ada-december-2026/ling-prefix.csv)

The first Maya-S `IQ2_XXS` request read **172,395 tokens** from scratch and spent **545.01 seconds** in the prompt phase. The second request had 172,980 input tokens, reused **172,303**, and read **677** new ones. Its prompt phase took **7.72 seconds**, including **0.266 seconds** to restore the prefix. The trace keeps the restore, prefill, and snapshot counters so the difference in workload is visible.

The local engine investigation produced a shared-KV CUDA attention path for rows in a verification window and a KV-only MTP catch-up path. The separate serving profile used checkpoint deduplication. The prompt times above measure cache reuse on consecutive requests. A controlled replay is still needed to quantify the effect of either CUDA change. To isolate it, freeze the weights, input token IDs, cache prefix, and sampling, then vary one implementation at a time. Log verification time, draft time, and acceptance count as well as decode throughput. [Project Maya](https://github.com/mw00/project-maya) · [HyperLing](https://github.com/neyisyavuz-afk/hyperling)

## Stage 6: the wrong material and the coat that was dropped

[Read-only measurements from the two VRoid saves](stage6-materials.json) · [Design target and carried-forward model](../../assets/ada-december-2026/stage6.png)

Two standalone `.vroid` checkpoints were re-read. They contain separate coat body, sleeve/lining, and shoulder materials. The snapshots show the diagnostic body swatch set to red while the sleeve swatch was white. The saved-file diff between the two checkpoints found one change, to the sleeve PNG in material 55. Over its near-opaque mask (`alpha > 128`), the rounded arithmetic mean of RGB values moved from **39 to 222**. The coverage stayed **15.7%** at the displayed precision. The exported histograms let the reader recompute both values without the avatar or the texture images.

The later handoff was a separate decision: use the last verified VRM for the Godot look pass and stop reopening the editor. The carried-forward character kept a simpler robe and did not include the requested open coat, layered clothing geometry, boots, asymmetric accessories, or hair streak texture. This distinction matters because the validated sleeve edit was on an earlier coat attempt.

To apply the diagnostic elsewhere, first identify the saved material by its stable ID. Save a single edit under a new name and compare the target material's color values and image hashes. For a visual follow-up, export after saving and render both checkpoints with the same camera and lights. [Stage 6 timeline and model observations](../../cases/ada-field-notes-december-2026.md#3-stage-6-the-character-i-stopped-trying-to-finish-in-vroid)

## Stage 7: 60 ticks per second and a black camera frame

[Walkthrough measurements and capture hashes](stage7-route.json)

The early implementation counted `_physics_process` invocations as FPS. It also initialized the previous position at the origin, adding roughly **86.5 m** at spawn and triggering an early capture before rendering. The corrected implementation seeded the previous position from the player's world position, counted differences in `Engine.get_frames_drawn()`, and guarded capture until the renderer was ready. The corrected walk was **176.7 m in 44.6 seconds**, compared with **263.0 m** in the earlier recorded run. The independent check measured **176.6 m**. [Godot Engine frame counter](https://docs.godotengine.org/en/stable/classes/class_engine.html#class-engine-method-get-frames-drawn)

| Earlier capture from the review | Later corrected capture from the project |
|---|---|
| [Black frame, 1920 × 1061](stage7-early-black.png) | [Rendered 10% frame, 1152 × 648](stage7-corrected-10.png) |

The images come from different runs and have different dimensions. They document the failure and a later corrected output. They are unsuitable for pixel-level A/B comparison. The checker validates image dimensions and SHA-256 and recalculates the two render-only frame rates from the documented 08:38 sample. Those frame rates describe short measurement windows with VSync disabled. They do not summarize the performance of the complete level.
