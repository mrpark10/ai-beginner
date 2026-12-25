"""과제 19 채점기"""

import numpy as np
import pytest
from hw19_rag import build_prompt, chunk_text, cosine_top_k, hit_rate


def test_1_chunk_text():
    assert chunk_text("abcdefghij", 4, 1) == ["abcd", "defg", "ghij"]
    assert chunk_text("abcdefgh", 4, 0) == ["abcd", "efgh"]
    assert chunk_text("abcdefghijk", 4, 2) == ["abcd", "cdef", "efgh", "ghij", "ijk"]
    assert chunk_text("ab", 4, 1) == ["ab"]
    with pytest.raises(ValueError):
        chunk_text("abc", 2, 2)


def test_2_cosine_top_k():
    m = np.array([[1.0, 0.0], [0.0, 5.0], [1.0, 1.0]])
    top = cosine_top_k(np.array([2.0, 0.1]), m, 2)
    assert [i for i, _ in top] == [0, 2]
    assert top[0][1] == pytest.approx(np.cos(np.arctan(0.05)), abs=1e-6)
    assert len(cosine_top_k(np.array([0.0, 1.0]), m, 3)) == 3


def test_3_build_prompt():
    p = build_prompt("대출 기간은?", ["대출은 14일이에요.", "연체료는 없어요."])
    assert '<document index="1">대출은 14일이에요.</document>' in p
    assert '<document index="2">연체료는 없어요.</document>' in p
    assert p.rstrip().endswith("대출 기간은?"), (
        "질문은 맨 끝에 (긴 문서 뒤에 질문을 두면 답이 좋아져요)"
    )
    assert "모르면 모른다고" in build_prompt("아무거나", [])


def test_4_hit_rate():
    assert hit_rate([[1, 2], [3, 4]], [2, 9]) == 0.5
    assert hit_rate([[1]], [1]) == 1.0
