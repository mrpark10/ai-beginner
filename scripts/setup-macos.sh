#!/usr/bin/env bash
# ai-beginner 개발 환경 확인·설치 (macOS)
# 사용: bash scripts/setup-macos.sh
set -euo pipefail
cd "$(dirname "$0")/.."

echo "① uv 확인"
if ! command -v uv >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install uv
  else
    echo "uv 가 없어요. https://docs.astral.sh/uv/ 에서 설치한 뒤 다시 실행하세요." && exit 1
  fi
fi
uv --version

echo "② 파이썬 + 패키지 설치 (처음엔 PyTorch 때문에 몇 분 걸려요)"
uv sync

echo "③ 설치 확인"
uv run python - <<'PY'
import numpy, pandas, sklearn, torch, anthropic, fastapi
print("numpy", numpy.__version__, "| pandas", pandas.__version__, "| scikit-learn", sklearn.__version__)
print("torch", torch.__version__, "| Mac GPU(mps):", torch.backends.mps.is_available())
print("anthropic", anthropic.__version__, "| fastapi", fastapi.__version__)
PY

echo "④ API 키"
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  echo "ANTHROPIC_API_KEY 있음 → 4부 예제가 진짜 Claude 로 실행돼요"
else
  echo "ANTHROPIC_API_KEY 없음 → 4부 예제는 연습 모드(가짜 Claude)로 실행돼요 (강의 02장 참고)"
fi

echo "⑤ 테스트"
uv run pytest -q

echo "✅ 준비 끝! 강의/00-커리큘럼.md 부터 시작하세요."
