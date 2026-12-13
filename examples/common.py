"""여러 예제가 같이 쓰는 도우미.

- ROOT / DATA / OUTPUTS : 폴더 위치 (어디서 실행해도 같은 파일을 찾도록)
- title(...)            : 콘솔에 구역 제목 출력
- setup_korean_font()   : matplotlib 그래프에 한글이 깨지지 않게 설정
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def title(text: str) -> None:
    print(f"\n{'=' * 10} {text} {'=' * 10}")


def setup_korean_font() -> None:
    import matplotlib

    matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 저장 (서버·터미널에서도 동작)
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in ["AppleGothic", "Apple SD Gothic Neo", "Malgun Gothic", "NanumGothic"]:
        if name in installed:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False  # 한글 폰트에서 마이너스(-) 깨짐 방지
    OUTPUTS.mkdir(exist_ok=True)
