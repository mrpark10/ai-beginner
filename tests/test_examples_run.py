"""모든 예제 스크립트가 에러 없이 끝까지 실행되는지 (연습 모드)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = sorted((ROOT / "examples").glob("part0_math/m*.py")) + sorted(
    (ROOT / "examples").glob("part*/ch*.py")
)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_example_runs(script: Path):
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
    }
    if script.name == "ch17_claude_api.py":
        env["ANTHROPIC_BASE_URL"] = (
            "http://127.0.0.1:9"  # 8번 '틀린 키' 예시가 인터넷에 나가지 않도록
        )
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        stdin=subprocess.DEVNULL,
    )
    assert result.returncode == 0, result.stderr[-2000:]
