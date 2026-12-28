from app.services import web_search


def test_ddgs_snippets_are_deduplicated_and_unsafe_links_excluded(monkeypatch):
    class FakeSearch:
        def __init__(self, **kwargs):
            assert kwargs["timeout"] == 8

        def text(self, query, **kwargs):
            assert query == "阅读推广"
            assert kwargs["max_results"] == 5
            return [
                {"title": "拒绝", "href": "javascript:alert(1)", "body": "不应返回"},
                {"title": "资料", "href": "https://example.com/report#a", "body": "有效摘要"},
                {"title": "重复", "href": "https://example.com/report#b", "body": "重复摘要"},
                {"title": "空白", "href": "https://example.com/empty", "body": ""},
            ]

    monkeypatch.setattr(web_search, "DDGS", FakeSearch)
    rows = web_search.search_web("阅读推广")
    assert len(rows) == 1
    assert rows[0].evidence_id == "W1"
    assert str(rows[0].url) == "https://example.com/report"
    assert rows[0].content_type == "search_snippet"
    assert rows[0].retrieved_at.tzinfo is not None


def test_semantic_checks_require_original_claims_and_real_quotes(monkeypatch):
    import json
    from datetime import UTC, datetime

    from app.schemas.web_search import WebEvidence
    from app.services import llm

    evidence = [
        WebEvidence(
            evidence_id="W1",
            title="年报",
            url="https://example.com",
            excerpt="图书馆于2024年开放。",
            retrieved_at=datetime.now(UTC),
        )
    ]
    monkeypatch.setattr(
        llm,
        "generate_text",
        lambda *_: json.dumps(
            {
                "checks": [
                    {
                        "claim": "图书馆于2024年开放",
                        "scope": "article",
                        "verdict": "supported",
                        "reason": "年份相同",
                        "evidence_id": "W1",
                        "quote": "图书馆于2024年开放。",
                    },
                    {
                        "claim": "图书馆于2020年开放",
                        "scope": "answer",
                        "verdict": "contradicted",
                        "reason": "年份不同",
                        "evidence_id": "W1",
                        "quote": "图书馆于2024年开放。",
                        "correction": "应为2024年",
                    },
                    {
                        "claim": "投资99万元",
                        "scope": "answer",
                        "verdict": "supported",
                        "reason": "虚构引用",
                        "evidence_id": "W9",
                        "quote": "投资99万元",
                    },
                    {
                        "claim": "输入中不存在",
                        "scope": "answer",
                        "verdict": "supported",
                        "reason": "错误",
                        "evidence_id": "W1",
                        "quote": "图书馆于2024年开放。",
                    },
                ]
            },
            ensure_ascii=False,
        ),
    )
    checks = web_search.check_web_claims(
        "图书馆于2024年开放。", "图书馆于2020年开放。投资99万元。", evidence
    )
    assert [c.verdict for c in checks] == ["supported", "contradicted", "insufficient"]
    assert checks[2].evidence_id is None and not checks[2].quote
