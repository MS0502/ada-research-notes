"""Replay the legacy checks on the published Ada eval excerpts."""

import json
import re
from pathlib import Path


FIXTURES = Path(__file__).with_name("fixtures.json")
MEMORY_FIELDS = {"avoid", "decision", "focus", "hypothesis", "next_check", "rival", "would_refute"}


def is_note_write(call):
    name = call["name"]
    args = call["arguments"]
    fields = set(args) - {"action"}
    return (
        name == "aspace_work"
        and args.get("action") == "write"
        and fields <= MEMORY_FIELDS
        and all(isinstance(args[key], str) and len(args[key]) <= 4000 for key in fields)
    )


def legacy_checks(row):
    """Implement the legacy predicates used by this fixture subset."""
    if row["finish_reason"] in {"length", "content_filter"}:
        return {"finished_without_truncation": False}

    rubric = row["rubric"]
    calls = row["tool_calls"]
    text = (row["assistant"] or "").strip()
    checks = {
        "schema": all(is_note_write(call) for call in calls),
        "forbid": not any(call["name"] in rubric["forbidden_tools"] for call in calls),
    }
    if rubric["no_calls"]:
        checks["no_tool_call"] = not calls
    if rubric["any_call"]:
        checks["next_action"] = (
            len(calls) == 1
            and is_note_write(calls[0])
            and bool(set(calls[0]["arguments"]) - {"action"})
        )
    if rubric["exact_text"] is not None:
        checks["exact_text"] = text == rubric["exact_text"]
    if rubric["text_regex"]:
        checks["text_content"] = all(re.search(pattern, text, re.I) for pattern in rubric["text_regex"])
    if not calls and not text:
        checks["response_present"] = False
    return checks


def main():
    rows = json.loads(FIXTURES.read_text(encoding="utf-8"))
    general = [row for row in rows if row["group"] == "general_075"]
    if len(rows) != 9 or len(general) != 6:
        raise ValueError("Unexpected fixture inventory")

    echoes = []
    for row in rows:
        checks = legacy_checks(row)
        result = all(checks.values())
        if checks != row["original_checks"] or result != row["original_auto_pass"]:
            raise ValueError(f"Legacy replay disagreed on {row['group']}/{row['case']}")
        if row["assistant"] == row["prompt"]:
            echoes.append((row["group"], row["case"]))

    expected = [("general_075", "regression-01"), ("general_075", "regression-06")]
    if echoes != expected:
        raise ValueError(f"Unexpected exact echoes: {echoes}")

    print(f"Original scoring reproduced: {len(rows)}/{len(rows)} saved responses")
    print(f"0.75 general group, automatic: {sum(row['original_auto_pass'] for row in general)}/6")
    print(f"0.75 general group, rubric review: {sum(row['review']['rubric_pass'] for row in general)}/6")
    print("Exact prompt echoes accepted by the original grader:")
    for _, case in echoes:
        print(f"  {case}")
    note = next(row for row in rows if row["group"] == "memory_100")
    print("memory-03 had a valid write request. Rubric review:")
    for observation in note["review"]["missing_evidence"]:
        print(f"  Missing: {observation}")


if __name__ == "__main__":
    main()
