import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # library-ai/ → import app
sys.path.insert(0, str(HERE.parents[1] / "tests"))  # stub_server 재사용
