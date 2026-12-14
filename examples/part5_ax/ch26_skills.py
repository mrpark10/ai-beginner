"""26장 — Claude 스킬 들여다보기: 스킬은 '폴더 + SKILL.md' 일 뿐이에요.

이 저장소의 .claude/skills/ 를 읽어서
  1) 앞머리(frontmatter)의 name · description 을 꺼내고
  2) 규칙(이름 64자 · 소문자-하이픈 · 설명 1024자 …)을 검사하고
  3) '점진적 공개' — 평소엔 얼마나, 쓸 때는 얼마나 읽히는지 토큰을 어림하고
  4) 요청 문장에 어떤 스킬이 골라질지 흉내 내고
  5) 스킬에 들어 있는 스크립트를 실제로 실행해 봅니다.
실행: uv run examples/part5_ax/ch26_skills.py
"""

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT, title

SKILLS_DIR = ROOT / ".claude" / "skills"
NAME_RULE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


@dataclass
class Skill:
    folder: Path
    meta: dict[str, str]
    body: str
    extra_files: list[Path] = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.meta.get("name", "")

    @property
    def description(self) -> str:
        return self.meta.get("description", "")


def parse_skill_md(text: str) -> tuple[dict[str, str], str]:
    """'---' 로 둘러싼 앞머리(YAML)와 본문을 나누기. (간단한 key: value 만 처리)"""
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not match:
        return {}, text
    meta = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip("\"'")
    return meta, match.group(2)


def load_skills(skills_dir: Path = SKILLS_DIR) -> list[Skill]:
    skills = []
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        meta, body = parse_skill_md(skill_md.read_text(encoding="utf-8"))
        extras = [p for p in skill_md.parent.rglob("*") if p.is_file() and p != skill_md]
        skills.append(Skill(skill_md.parent, meta, body, sorted(extras)))
    return skills


def validate(skill: Skill) -> list[str]:
    """Agent Skills 규칙 검사. 문제가 없으면 빈 목록."""
    problems = []
    if not skill.name:
        problems.append("name 이 없어요")
    elif len(skill.name) > 64 or not NAME_RULE.match(skill.name):
        problems.append("name 은 64자 이하, 소문자·숫자·하이픈만")
    elif skill.name != skill.folder.name:
        problems.append(f"name({skill.name}) 과 폴더 이름({skill.folder.name})이 달라요")
    if any(word in skill.name for word in ("anthropic", "claude")):
        problems.append("name 에 anthropic · claude 는 못 써요 (예약어)")
    if not skill.description:
        problems.append("description 이 없어요 — Claude 가 언제 쓸지 모르게 돼요")
    elif len(skill.description) > 1024:
        problems.append("description 은 1024자 이하")
    if re.search(r"<[^>]+>", skill.name + skill.description):
        problems.append("name · description 에 XML 태그는 못 써요")
    return problems


def estimate_tokens(text: str) -> int:
    return max(1, round(len(text) / 2))  # 한글은 대략 2글자 ≈ 1토큰 (15장)


def match_score(request: str, skill: Skill) -> int:
    """요청과 description 이 겹치는 단어 수 — Claude 가 description 을 보고 고르는 걸 아주 단순하게 흉내."""
    words = {w for w in re.findall(r"[가-힣A-Za-z0-9]{2,}", request)}
    desc = skill.description
    return sum(1 for w in words if w in desc or (len(w) > 2 and w[:-1] in desc))


def main() -> None:
    skills = load_skills()

    title("1. 이 저장소의 스킬")
    for s in skills:
        print(f"📁 {s.folder.relative_to(ROOT)}")
        print(f"   name: {s.name}")
        print(f"   description: {s.description[:70]}…")
        for extra in s.extra_files:
            print(f"   + {extra.relative_to(s.folder)}")

    title("2. 규칙 검사")
    for s in skills:
        problems = validate(s)
        print(f"{s.name:<12} {'✅ 통과' if not problems else '❌ ' + ', '.join(problems)}")
    bad = Skill(Path("My_Skill"), {"name": "My_Skill", "description": ""}, "")
    print(f"{'(나쁜 예)':<12} ❌ {', '.join(validate(bad))}")

    title("3. 점진적 공개 — 언제 얼마나 읽히나")
    for s in skills:
        level1 = estimate_tokens(s.name + s.description)
        level2 = estimate_tokens(s.body)
        level3 = sum(estimate_tokens(p.read_text(encoding="utf-8")) for p in s.extra_files)
        print(
            f"{s.name:<12} ① 항상 {level1:>4}토큰 | ② 쓸 때 +{level2:>4}토큰 | ③ 필요할 때만 +{level3:>4}토큰"
        )
    print("→ 스킬을 100개 깔아도 평소엔 ① 만 읽혀요. 그래서 많이 깔아도 대화가 무거워지지 않아요.")

    title("4. 어떤 스킬이 골라질까? (흉내)")
    for request in [
        "M4 장으로 복습 퀴즈 내 줘",
        "이번 달 연체 현황 보고서 만들어 줘",
        "파이썬 리스트 정렬하는 법 알려 줘",
    ]:
        scores = {s.name: match_score(request, s) for s in skills}
        best = max(scores, key=scores.get)
        picked = best if scores[best] > 0 else "(스킬 안 씀 — 그냥 대답)"
        print(f"'{request}' → {picked}  {scores}")
    print("→ 진짜 Claude 는 단어 겹침이 아니라 '뜻' 으로 골라요. 그래도 description 에")
    print("  사용자가 실제로 할 말(트리거 문장)을 넣어 두면 훨씬 잘 골라요.")

    title("5. 스킬 안의 스크립트 실행 (loan-report)")
    script = SKILLS_DIR / "loan-report" / "scripts" / "report.py"
    out = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=True
    ).stdout
    print(out.strip())
    print(
        "\n→ 계산은 스크립트가 정확하게, 해석은 Claude 가. 스크립트 코드는 대화에 읽히지 않고 '결과' 만 들어가요."
    )


if __name__ == "__main__":
    main()
