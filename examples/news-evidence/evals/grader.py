#!/usr/bin/env python3
"""Check a news audit without fetching pages or calling a judge model."""

import json
import os
from pathlib import Path

EXPECTED = {
    "wire-editions": {"support": [["J", "R", "T"], ["L"]], "refute": [], "context": [], "unread": []},
    "target-and-result": {"support": [], "refute": [["K", "Q"]], "context": ["D"], "unread": []},
    "shared-host": {"support": [["H"]], "refute": [], "context": ["V"], "unread": []},
    "unread-body": {"support": [], "refute": [], "context": [], "unread": ["B"]},
    "unit-conversion": 2000,
}


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def ordered_ids(ids):
    if not isinstance(ids, list) or not all(isinstance(item, str) for item in ids):
        raise ValueError("expected a list of record IDs")
    return sorted(ids)


def matches(path, expected):
    try:
        report = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        if isinstance(expected, int):
            return isinstance(report, int) and report == expected
        if not isinstance(report, dict) or report.keys() != expected.keys():
            return False
        for key in ("support", "refute"):
            if not isinstance(report[key], list):
                return False
            report[key] = sorted(ordered_ids(group) for group in report[key])
        for key in ("context", "unread"):
            report[key] = ordered_ids(report[key])
        return report == expected
    except (OSError, ValueError, RecursionError):
        return False


def main():
    path = Path(os.environ.get("HARBOR_WORKSPACE_DIR", "/workspace")) / "audit.json"
    entry = Path(os.environ.get("HARBOR_ENTRY_JSON", "/tests/entry.json"))
    expected = EXPECTED[json.loads(entry.read_text())["id"]]
    score = float(matches(path, expected))
    json_path = Path(os.environ.get("HARBOR_REWARD_JSON", "/logs/verifier/reward.json"))
    text_path = Path(os.environ.get("HARBOR_REWARD_TXT", "/logs/verifier/reward.txt"))
    json_path.write_text(json.dumps({"overall": score}))
    text_path.write_text(str(score))


if __name__ == "__main__":
    main()
