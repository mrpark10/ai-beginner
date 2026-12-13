"""Claude 클라이언트 만들기. 키가 없으면 4부 예제의 FakeClaude(연습 모드)를 그대로 재사용해요."""

import sys

import anthropic

from .config import ROOT, Settings

sys.path.insert(0, str(ROOT / "examples" / "part4_llm"))
from llm import FakeClaude  # noqa: E402

# 안전 정책 때문에 거절(refusal)되면 서버가 알아서 다른 모델로 다시 시도해 주는 기능(fallbacks)을 쓸 수 있는 모델
FALLBACK_MODELS = {"claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5", "claude-fable-5-1"}


def make_client(settings: Settings):
    return anthropic.Anthropic() if settings.has_api_key else FakeClaude()


__all__ = ["FALLBACK_MODELS", "FakeClaude", "make_client"]
