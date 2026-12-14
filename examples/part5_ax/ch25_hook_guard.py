"""25장 — Claude Code 훅(hook) 예제: 위험한 명령을 '실행 전에' 막는 경비원.

Claude Code 는 도구를 쓰기 직전(PreToolUse)에 이 스크립트를 실행하고,
표준 입력(stdin)으로 JSON 을 넘겨줘요:
    {"tool_name": "Bash", "tool_input": {"command": "cat .env"}, ...}
이 스크립트가
    - exit 0  → 통과 (그대로 실행)
    - exit 2  → 차단 (stderr 에 쓴 이유가 Claude 에게 전달돼요)

연결 방법은 강의 25장 참고 (.claude/settings.json 의 "hooks").
직접 실행하면(입력 없이) 연습용 예시 몇 개로 스스로 시험해 봐요.
실행: uv run examples/part5_ax/ch25_hook_guard.py
"""

import json
import re
import sys

RULES = [
    (r"(^|[\s/'\"])\.env\b", "비밀 파일(.env)은 읽거나 바꾸지 않아요"),
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "rm -rf 는 사람이 직접 하세요"),
    (r"git\s+push\s+.*(--force|-f\b)", "강제 push 는 금지예요"),
    (r"sk-ant-[A-Za-z0-9_-]{8,}", "API 키처럼 보이는 문자열이 들어 있어요"),
]


def check(event: dict) -> str | None:
    """막아야 하면 이유를, 괜찮으면 None 을 돌려줘요."""
    tool_input = event.get("tool_input", {})
    text = " ".join(str(v) for v in tool_input.values())  # command · file_path · content 등
    for pattern, reason in RULES:
        if re.search(pattern, text):
            return reason
    return None


def run_hook(raw: str) -> int:
    event = json.loads(raw)
    reason = check(event)
    if reason:
        print(f"차단: {reason}", file=sys.stderr)  # exit 2 일 때 stderr 가 Claude 에게 보여요
        return 2
    return 0


def demo() -> None:
    samples = [
        {"tool_name": "Bash", "tool_input": {"command": "uv run pytest"}},
        {"tool_name": "Bash", "tool_input": {"command": "cat .env"}},
        {"tool_name": "Read", "tool_input": {"file_path": "/Users/me/project/.env"}},
        {"tool_name": "Bash", "tool_input": {"command": "rm -rf outputs"}},
        {"tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}},
        {
            "tool_name": "Write",
            "tool_input": {"file_path": "a.py", "content": "KEY='sk-ant-abcdefgh1234'"},
        },
        {"tool_name": "Edit", "tool_input": {"file_path": "README.env.md", "new_string": "설명"}},
    ]
    for event in samples:
        reason = check(event)
        shown = json.dumps(event["tool_input"], ensure_ascii=False)[:58]
        print(f"{event['tool_name']:<5} {shown:<60} → {'⛔ ' + reason if reason else '✅ 통과'}")


if __name__ == "__main__":
    raw = "" if sys.stdin.isatty() else sys.stdin.read()
    if raw.strip():
        sys.exit(run_hook(raw))  # Claude Code 가 실행했을 때 (stdin 으로 JSON 이 들어와요)
    demo()  # 사람이 직접 실행했을 때
