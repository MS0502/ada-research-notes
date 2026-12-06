"""Verify the published Ada field measurements without engines or model weights."""

import hashlib
import json
import math
from pathlib import Path
import re
import struct


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rate_agrees(tokens, milliseconds, displayed_rate):
    # The log prints whole milliseconds and rates to one decimal place.
    lower = tokens * 1000 / (milliseconds + 1)
    upper = tokens * 1000 / (milliseconds - 1)
    return lower - 0.05 <= displayed_rate <= upper + 0.05


def verify_qwen():
    timing = re.compile(
        r"prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([\d.]+) tok/s\), "
        r"(\d+) generated in (\d+) ms \(([\d.]+) tok/s\)"
    )
    records = read("qwen4")
    retrieval_count = 0
    for row in records:
        match = timing.search(row["timing_log"])
        require(match is not None, "Missing Strata timing fields")
        total, reuse, fresh, prefill_ms, prefill, generated, decode_ms, decode = map(float, match.groups())
        require(total == reuse + fresh, "Qwen prompt token counts disagree")
        require(rate_agrees(fresh, prefill_ms, prefill), "Qwen prefill rate disagrees")
        require(rate_agrees(generated, decode_ms, decode), "Qwen decode rate disagrees")
        if "needle" in row:
            require(row["needle"]["response"].strip() == row["needle"]["expected"], "Needle mismatch")
            retrieval_count += 1
    require(len(records) == 7 and retrieval_count == 4, "Unexpected Qwen evidence inventory")
    print(f"Qwen4: {len(records)} timing rows, including {retrieval_count} exact retrieval matches")


def verify_inkling():
    records = read("inkling")
    for case in records["first_token_cases"]:
        ref_top1 = case["reference_top20_ids"][0]
        for arm in ("before", "after"):
            run = case[arm]
            require(run["top1_same"] == (run["fork_top6_ids"][0] == ref_top1), "First-token mismatch")
        require(case["after"]["overlap20"] > case["before"]["overlap20"], "Overlap did not increase")
    counts = []
    for arm in ("before", "after"):
        runs = records["short_answer_runs"][arm]
        require(len(runs) == 9 and all(r["finish_reason"] == "length" for r in runs), "Unexpected short-run records")
        counts.append(sum(r["answer_chars"] > 0 for r in runs))
    require(counts == [0, 7], "Inkling answer counts disagree")
    print("Inkling: 3 first-token cases, answer presence 0/9 to 7/9")


def verify_ling():
    records = read("ling")
    fields = [{key: float(value) for key, value in re.findall(r"(\w+)=([\d.]+)", line)} for line in records]
    require([x["req"] for x in fields] == [1, 2, 3, 4, 5], "Ling requests out of order")
    require(all(0 <= x["reused"] <= x["n"] and x["prefill"] < x["prompt_ms"] for x in fields), "Invalid Ling timing")
    first, second = fields[:2]
    require(first["reused"] == 0 and second["n"] - second["reused"] == 677, "Ling reuse disagrees")
    print(f"Ling: {len(records)} prompt traces, {int(second['reused']):,} tokens reused on request two")


def verify_stage6():
    records = read("stage6-materials")
    levels = []
    for snapshot in records["sleeve_snapshots"]:
        count = snapshot["selected_pixels"]
        mean = sum(value * count_at_level for value, count_at_level in snapshot["rgb_histogram"]) / (3 * count)
        require(sum(p[1] for p in snapshot["rgb_histogram"]) == 3 * count, "Wrong histogram sample count")
        require(round(100 * count / math.prod(snapshot["size"]), 1) == snapshot["coverage_percent"], "Coverage disagrees")
        levels.append(round(mean))
    require(levels == [39, 222], "Saved sleeve means disagree")
    require(records["layer_changes"] == [{"material_index": 55, "changed_image_layers": ["Jakcet_sleeve"]}], "Unexpected saved-file change")
    print("Stage 6: material 55 sleeve mean 39 to 222, from saved-layer histograms")


def verify_stage7():
    records = read("stage7-route")
    for image in records["captures"]:
        png = (HERE / image["file"]).read_bytes()
        require(png[:8] == b"\x89PNG\r\n\x1a\n", "Invalid PNG")
        require(list(struct.unpack(">II", png[16:24])) == image["size"], "Capture dimensions disagree")
        require(hashlib.sha256(png).hexdigest() == image["sha256"], "Capture hash disagrees")
    for sample in records["render_fps_samples"]:
        require(round(sample["frames_drawn"] / sample["seconds"], 2) == sample["fps"], "Render rate disagrees")
    route = records["walkthrough_notes"]
    require(abs(route["corrected_m"] - route["independent_m"]) <= 0.11, "Route checks disagree")
    print("Stage 7: 2 capture hashes and 2 render-rate calculations verified")


if __name__ == "__main__":
    verify_qwen()
    verify_inkling()
    verify_ling()
    verify_stage6()
    verify_stage7()
