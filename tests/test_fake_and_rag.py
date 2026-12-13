"""연습 모드(FakeClaude) 와 RAG 검색 품질 테스트."""

from common import DATA
from llm import FakeClaude, get_client, text_of


def test_get_client_without_key_is_fake(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    assert isinstance(get_client(), FakeClaude)


def test_fake_has_same_shape_as_sdk():
    client = FakeClaude()
    r = client.messages.create(
        model="m", max_tokens=10, messages=[{"role": "user", "content": "안녕"}]
    )
    assert r.stop_reason == "end_turn" and r.content[0].type == "text"
    assert "연습 모드" in text_of(r) and r.usage.input_tokens > 0
    with client.messages.stream(
        model="m", max_tokens=10, messages=[{"role": "user", "content": "시"}]
    ) as s:
        assert "".join(s.text_stream) == text_of(s.get_final_message())


def test_fake_tool_loop_end_to_end():
    import ch18_tool_use as ch18

    answer = ch18.ask_with_tools(FakeClaude(), "우주 관련 책 있어요?", verbose=False)
    assert "은하 철도의 소년" in answer or "화성 정원사" in answer


def test_rag_chunks_and_hit_rate():
    import ch19_rag as ch19

    chunks = ch19.load_chunks(DATA / "library_guide.md")
    assert len(chunks) >= 10 and all(c.section for c in chunks)
    retriever = ch19.Retriever(chunks)
    assert ch19.retrieval_hit_rate(retriever) >= 0.85
    top, _ = retriever.search("책은 최대 몇 권 빌려요?")[0]
    assert "5권" in top.text


def test_rag_prompt_contains_numbered_documents():
    import ch19_rag as ch19

    retriever = ch19.Retriever(ch19.load_chunks(DATA / "library_guide.md"))
    prompt = ch19.build_prompt("연장 몇 번?", retriever.search("연장 몇 번?"))
    assert '<document index="1"' in prompt and "<question>연장 몇 번?</question>" in prompt
