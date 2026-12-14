"""5부(AX · Claude Code · 스킬) 예제의 핵심 로직 검사."""

import json
import subprocess
import sys
from pathlib import Path

import ch24_ax_pipeline as ch24
import ch26_skills as ch26

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "examples" / "part5_ax" / "ch25_hook_guard.py"


def test_rules_baseline_and_routing():
    t = ch24.classify_with_rules("의자가 부러져서 넘어질 뻔했어요")
    assert t.category == "시설" and t.urgent
    assert ch24.route(t).startswith("🚨")
    vague = ch24.classify_with_rules("급식 메뉴 좀 바꿔 주세요")
    assert vague.category == "기타" and not vague.confident
    assert ch24.route(vague) == "👀 사람 검토 큐"


def test_batch_requests_have_schema():
    reqs = ch24.build_batch_requests({1: "a", 2: "b"})
    assert [r["custom_id"] for r in reqs] == ["suggestion-1", "suggestion-2"]
    fmt = reqs[0]["params"]["output_config"]["format"]
    assert fmt["type"] == "json_schema" and fmt["schema"]["additionalProperties"] is False


def _hook(event: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOK)], input=json.dumps(event), capture_output=True, text=True
    )


def test_hook_blocks_with_exit_2_and_allows_with_0():
    blocked = _hook({"tool_name": "Bash", "tool_input": {"command": "cat .env"}})
    assert blocked.returncode == 2 and ".env" in blocked.stderr
    ok = _hook({"tool_name": "Bash", "tool_input": {"command": "uv run pytest"}})
    assert ok.returncode == 0 and ok.stderr == ""


def test_repo_skills_are_valid():
    skills = ch26.load_skills()
    assert {s.name for s in skills} == {"ai-quiz", "loan-report"}
    for s in skills:
        assert ch26.validate(s) == [], s.name


def test_skill_validation_catches_mistakes():
    bad = ch26.Skill(Path("x"), {"name": "claude-Helper", "description": "<b>hi</b>"}, "")
    problems = " ".join(ch26.validate(bad))
    assert "소문자" in problems and "XML" in problems
