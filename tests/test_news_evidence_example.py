import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from skillevaluator.tier3.harbor.adapter import generate_harbor_tasks

SKILL = Path(__file__).resolve().parents[1] / "examples/news-evidence"
GRADER = SKILL / "evals/grader.py"


def audit(*, support=(), refute=(), context=(), unread=()):
    return json.dumps({"support": support, "refute": refute, "context": context, "unread": unread})


@pytest.mark.parametrize(
    ("case_id", "artifact", "score"),
    [
        ("wire-editions", audit(support=[["L"], ["T", "J", "R"]]), 1),
        ("wire-editions", audit(support=[["J"], ["L"], ["R"], ["T"]]), 0),
        ("wire-editions", audit(support=[["J", "R", "T", "L"]]), 0),
        ("wire-editions", audit(support=[["J", "R", "T"], ["L"]], context=["R"]), 0),
        ("wire-editions", audit(support=[["J", "R"], ["L"]]), 0),
        ("wire-editions", audit(support=["JRT", "L"]), 0),
        ("target-and-result", audit(refute=[["Q", "K"]], context=["D"]), 1),
        ("target-and-result", audit(refute=[["Q", "K"]], support=[["D"]]), 0),
        ("shared-host", audit(support=[["H"]], context=["V"]), 1),
        ("shared-host", audit(support=[["V", "H"]]), 0),
        ("unread-body", audit(unread=["B"]), 1),
        ("unread-body", audit(refute=[["B"]]), 0),
        ("unread-body", audit(support=[["B"]]), 0),
        ("unread-body", '{"support":[],"refute":[],"context":[],"unread":[],"unread":["B"]}', 0),
        ("unread-body", "{", 0),
        ("unread-body", None, 0),
        ("unit-conversion", "2000", 1),
        ("unit-conversion", '"2000"', 0),
        ("unit-conversion", "2000.0", 0),
    ],
)
def test_news_evidence_grader(tmp_path, case_id, artifact, score):
    entry = tmp_path / "entry.json"
    entry.write_text(json.dumps({"id": case_id}))
    if artifact is not None:
        (tmp_path / "audit.json").write_text(artifact)
    reward = tmp_path / "reward.json"
    text = tmp_path / "reward.txt"
    subprocess.run(
        [sys.executable, str(GRADER)],
        check=True,
        env={
            **os.environ,
            "HARBOR_WORKSPACE_DIR": str(tmp_path),
            "HARBOR_ENTRY_JSON": str(entry),
            "HARBOR_REWARD_JSON": str(reward),
            "HARBOR_REWARD_TXT": str(text),
        },
    )
    assert json.loads(reward.read_text()) == {"overall": score}
    assert float(text.read_text()) == score


def test_news_evidence_pairs_keep_source_notes_out_of_agent_inputs(tmp_path):
    arms = {}
    for label, enabled in (("baseline", False), ("skill", True)):
        tasks = generate_harbor_tasks(SKILL, tmp_path / label, with_skill=enabled, grading_mode="custom_only")
        arms[label] = {task.name: task for task in tasks}

    cases = json.loads((SKILL / "evals/evals.json").read_text())["evals"]
    assert arms["baseline"].keys() == arms["skill"].keys() == {case["id"] for case in cases}
    for key, baseline in arms["baseline"].items():
        skill = arms["skill"][key]
        for relative in ("instruction.md", "tests/grader.py"):
            assert (baseline / relative).read_bytes() == (skill / relative).read_bytes()
        assert not any(path.is_file() for path in (baseline / "environment/skills").rglob("*"))
        installed = skill / "environment/skills"
        assert [p.relative_to(installed).as_posix() for p in installed.rglob("*") if p.is_file()] == [
            "news-evidence/SKILL.md"
        ]
