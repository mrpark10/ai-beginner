"""설정은 전부 환경 변수로 받아요. 키·주소를 코드에 적지 않기!

ANTHROPIC_API_KEY  없으면 연습 모드(가짜 Claude)
CLAUDE_MODEL       기본 claude-opus-5-5
BOOK_API_URL       스프링 책 API 주소. 예: http://localhost:8080/lesson5/books
                   없으면 서버 안 메모리에 책을 저장 (연습 모드)
"""

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # ai-beginner/
DATA = ROOT / "data"


@dataclass(frozen=True)
class Settings:
    model: str
    book_api_url: str | None
    has_api_key: bool


def load_settings() -> Settings:
    return Settings(
        model=os.environ.get("CLAUDE_MODEL", "claude-opus-5-5"),
        book_api_url=os.environ.get("BOOK_API_URL") or None,
        has_api_key=bool(
            os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
        ),
    )
