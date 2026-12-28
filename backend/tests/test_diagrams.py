import json
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.deps import current_identity, get_db, require_csrf
from app.api.routes.diagrams import router
from app.core.errors import ApiError
from app.schemas.diagram import DiagramRequest, Evidence
from app.services import diagram
from app.services.llm import ModelError


def request(**kwargs):
    return DiagramRequest(
        **({"input_type": "work", "input_id": uuid4(), "template": "timeline"} | kwargs)
    )


def test_contract():
    for arg in [{"user_id": "injected"}, {"template": "other"}, {"focus": "x" * 201}]:
        with pytest.raises(ValidationError):
            request(**arg)


@pytest.mark.parametrize(
    ("text", "date", "ids", "expected"),
    [
        ("开园", "2022年", ["E1"], "supported"),
        ("2022年开园", None, ["E1"], "needs_review"),
        ("开园", "2099年", ["E1"], "needs_review"),
        ("投资99万元", "2022年", ["E1"], "needs_review"),
        ("2022年开园", "2022年", ["E9"], "needs_review"),
        ("2022年开园", "2024年", ["E1"], "needs_review"),
    ],
)
def test_evidence(monkeypatch, text, date, ids, expected):
    def reply(system, prompt):
        assert "2022年开园" in prompt
        return json.dumps(
            {"title": "花园", "nodes": [{"text": text, "time": date, "evidence_ids": ids}]}
        )

    monkeypatch.setattr(diagram, "generate_text", reply)
    ref = Evidence(id="E1", location="图", excerpt="2022年开园。2024年扩建。")
    node = diagram.generate(request(), "花园", "全部", [ref]).nodes[0]
    assert node.status == expected
    assert "E9" not in node.evidence_ids
    assert "99" not in node.text
    assert node.time == ("2022年" if expected == "supported" else None)


@pytest.mark.parametrize("raw", ["invalid", '{"title":"a","nodes":[]}', "{}"])
def test_bad_response(monkeypatch, raw):
    monkeypatch.setattr(diagram, "generate_text", lambda *_: raw)
    with pytest.raises(ModelError, match="结构"):
        diagram.generate(request(), "标题", "全部", [])


async def test_work_scope():
    db = AsyncMock()
    db.scalar.return_value = SimpleNamespace(title="作品", content="甲\n乙\n" + "丙" * 13000)
    user = uuid4()
    body = request()
    _, _, refs = await diagram.read_input(db, user, body)
    assert len(refs) == 3 and sum(len(r.excerpt) for r in refs) == 12000
    params = db.scalar.call_args.args[0].compile().params
    assert {user, body.input_id} <= set(params.values())


@pytest.mark.parametrize(
    ("kind", "status", "code"),
    [
        ("work", None, 404),
        ("source", None, 404),
        ("source", "deleted", 404),
        ("source", "pending", 409),
    ],
)
async def test_unavailable(kind, status, code):
    db = AsyncMock()
    db.scalar.return_value = SimpleNamespace(status=status) if status else None
    user = uuid4()
    body = request(input_type=kind)
    with pytest.raises(ApiError) as exc:
        await diagram.read_input(db, user, body)
    assert exc.value.status == code
    params = db.scalar.call_args.args[0].compile().params
    assert {user, body.input_id} <= set(params.values())


async def test_image_scope(monkeypatch):
    db = AsyncMock()
    user = uuid4()
    body = request(input_type="source", focus="开园")
    db.scalar.return_value = SimpleNamespace(
        id=body.input_id, status="ready", kind="fact", title="图片", version=3
    )
    chunk = SimpleNamespace(
        ordinal=0,
        id=uuid4(),
        content="图片可见文字：2022年",
        page_number=None,
        origin="image_analysis",
    )
    db.scalars.return_value = [chunk]
    search = AsyncMock(return_value=SimpleNamespace(sources=[]))
    monkeypatch.setattr(diagram, "research", search)
    _, scope, refs = await diagram.read_input(db, user, body)
    assert "无直接匹配" in scope and refs[0].chunk_id == chunk.id
    assert search.call_args.args[2].source_ids == [body.input_id]
    params = db.scalars.call_args.args[0].compile().params
    assert {user, body.input_id, 3} <= set(params.values())


def test_endpoint(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[current_identity] = lambda: SimpleNamespace(
        user=SimpleNamespace(id=uuid4())
    )
    db = AsyncMock()
    db.scalar.return_value = SimpleNamespace(title="标题", content="准备材料。")
    app.dependency_overrides[get_db] = lambda: db
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: '{"title":"步骤","nodes":[{"text":"准备材料","evidence_ids":["E1"]}]}',
    )
    with TestClient(app) as client:
        payload = request(template="flowchart").model_dump(mode="json")
        app.dependency_overrides[require_csrf] = lambda: None
        r = client.post("/diagrams/generate", json=payload)
        assert r.status_code == 200
        assert r.json()["nodes"][0]["status"] == "supported"
        assert r.headers["cache-control"] == "no-store"


def test_paraphrased_nodes_use_relevant_source_sentences_without_placeholders(monkeypatch):
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: json.dumps(
            {
                "title": "问候语的传播",
                "nodes": [
                    {"text": "电话推动问候语传播", "evidence_ids": ["E1"]},
                    {"text": "用于引起注意", "evidence_ids": ["E1"]},
                ],
            },
            ensure_ascii=False,
        ),
    )
    refs = [
        Evidence(
            id="E1",
            location="正文",
            excerpt="电话的普及推动了问候语的传播。它也用于引起别人的注意。",
        )
    ]
    result = diagram.generate(request(template="flowchart"), "问候语", "全部", refs)
    assert [node.text for node in result.nodes] == [
        "电话的普及推动了问候语的传播",
        "它也用于引起别人的注意",
    ]
    assert all(node.status == "supported" and node.evidence_ids == ["E1"] for node in result.nodes)


def test_repeated_nodes_are_removed_and_orders_remain_contiguous(monkeypatch):
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: json.dumps(
            {
                "title": "准备",
                "nodes": [
                    {"text": "准备材料", "evidence_ids": ["E1"]},
                    {"text": "准备材料", "evidence_ids": ["E1"]},
                    {"text": "完成检查", "evidence_ids": ["E1"]},
                ],
            },
            ensure_ascii=False,
        ),
    )
    result = diagram.generate(
        request(template="flowchart"),
        "准备",
        "全部",
        [
            Evidence(id="E1", location="正文", excerpt="准备材料。完成检查。"),
        ],
    )
    assert [node.text for node in result.nodes] == ["准备材料", "完成检查"]
    assert [node.order for node in result.nodes] == [1, 2]


def test_invalid_claim_is_replaced_with_source_not_invented_numbers(monkeypatch):
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: json.dumps(
            {
                "title": "开放",
                "nodes": [{"text": "2099年开放", "evidence_ids": ["E9"]}],
            },
            ensure_ascii=False,
        ),
    )
    result = diagram.generate(
        request(template="flowchart"),
        "开放",
        "全部",
        [
            Evidence(id="E1", location="正文", excerpt="2024年开放。"),
        ],
    )
    assert result.nodes[0].text == "2024年开放"
    assert result.nodes[0].evidence_ids == ["E1"]


def test_model_summary_is_preserved_and_markdown_removed(monkeypatch):
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: json.dumps(
            {
                "title": "传播脉络",
                "structure": "outline",
                "nodes": [
                    {
                        "heading": "**电话普及**",
                        "text": "**快速回答：** 电话让问候方式逐渐普及",
                        "evidence_ids": ["E1"],
                    },
                    {
                        "heading": "同一观点",
                        "text": "电话让问候方式逐渐普及",
                        "evidence_ids": ["E1"],
                    },
                ],
            },
            ensure_ascii=False,
        ),
    )
    result = diagram.generate(
        request(template="auto"),
        "传播",
        "全部",
        [
            Evidence(id="E1", location="正文", excerpt="电话的使用帮助人们采用统一的问候语。"),
        ],
    )
    assert result.template == "outline"
    assert len(result.nodes) == 1
    assert result.nodes[0].heading == "电话普及"
    assert result.nodes[0].text == "电话让问候方式逐渐普及"
    assert result.nodes[0].status == "needs_review"


@pytest.mark.parametrize(
    "description,refs",
    [
        ("投资99万元建设新馆", ["E1"]),
        ("投资20亿元建设新馆", ["E1"]),
        ("新馆开放", ["E9"]),
    ],
)
def test_summary_rejects_unsupported_numbers_units_and_citations(monkeypatch, description, refs):
    monkeypatch.setattr(
        diagram,
        "generate_text",
        lambda *_: json.dumps(
            {
                "title": "新馆",
                "structure": "outline",
                "nodes": [
                    {"heading": "新馆建设", "text": description, "evidence_ids": refs},
                ],
            },
            ensure_ascii=False,
        ),
    )
    with pytest.raises(ModelError, match="没有"):
        diagram.generate(
            request(template="auto"),
            "新馆",
            "全部",
            [
                Evidence(id="E1", location="正文", excerpt="投入20万元建设新馆。"),
            ],
        )


def test_schema_failure_retries_once_with_validation_feedback(monkeypatch):
    calls = []

    def generate(system, prompt):
        assert "JSON Schema" in system
        calls.append(json.loads(prompt))
        if len(calls) == 1:
            return json.dumps({"title": "图解", "structure": "内容脉络", "nodes": []})
        return json.dumps(
            {
                "title": "准备",
                "structure": "outline",
                "nodes": [
                    {"heading": "准备材料", "text": "按照要求准备材料", "evidence_ids": ["E1"]},
                ],
            },
            ensure_ascii=False,
        )

    monkeypatch.setattr(diagram, "generate_text", generate)
    result = diagram.generate(
        request(template="auto"),
        "准备",
        "全部",
        [
            Evidence(id="E1", location="正文", excerpt="请按照要求准备所需材料。"),
        ],
    )
    assert len(calls) == 2
    assert "结构错误" in calls[1]
    assert result.nodes[0].heading == "准备材料"
