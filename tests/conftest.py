import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples"))
sys.path.insert(0, str(ROOT / "examples" / "part4_llm"))
sys.path.insert(0, str(ROOT / "examples" / "part5_ax"))
