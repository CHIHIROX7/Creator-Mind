from uuid import uuid4

import pytest
from pydantic import ValidationError
from test_auth_resources import client_for, seed_user
from test_auth_resources import resource_database as resource_database

from app.schemas.work import WorkPayload


def diagram_data():
    return {
        "title": "流程",
        "template": "flowchart",
        "appearance": {
            "background": "#faf4e8",
            "pattern": "dots",
            "font_family": "SimSun",
            "footer_text": "自定义脚注",
        },
        "connections": [{"label": "继续", "bend": {"x": 600, "y": 240}, "dashed": True}],
        "input_type": "work",
        "input_id": str(uuid4()),
        "source_title": "原文",
        "scope": "全部",
        "nodes": [
            {
                "order": 1,
                "heading": "准备工作",
                "text": "准备",
                "time": None,
                "status": "needs_review",
                "evidence_ids": ["E1"],
                "shape": "hexagon",
                "text_offset": {"x": 12, "y": -8},
                "fill": "#e2f0df",
                "font_family": "KaiTi",
                "bold": True,
                "note_override": "展示编号",
                "height": 400,
                "width": 360,
                "font_size": 28,
                "position": {"x": 800, "y": 400},
            }
        ],
        "evidence": [{"id": "E1", "excerpt": "准备材料", "location": "第1行"}],
    }


def guide_data():
    return {
        "work_id": str(uuid4()),
        "needs_review": [True],
        "cards": [
            {
                "web_evidence": [
                    {
                        "evidence_id": "W1",
                        "title": "网页",
                        "url": "https://example.com/report",
                        "excerpt": "搜索摘要",
                        "retrieved_at": "2026-12-01T00:00:00Z",
                        "cited": True,
                    }
                ],
                "research_scope": "web",
                "web_checks": [
                    {
                        "claim": "文章正文",
                        "scope": "article",
                        "verdict": "insufficient",
                        "reason": "摘要未说明",
                    }
                ],
                "status": "completed",
                "question": "为什么？",
                "paragraph_index": 0,
                "paragraph_text": "文章正文",
                "explanation": "修改后的解释",
                "evidence": [],
            }
        ],
    }


@pytest.mark.parametrize(
    "payload",
    [
        {"kind": "diagram"},
        {"kind": "guide", "data": {"work_id": str(uuid4()), "cards": []}},
        {"kind": "article", "data": diagram_data()},
        {"kind": "diagram", "data": {**diagram_data(), "nodes": []}},
    ],
)
def test_reject_invalid_work_snapshots(payload):
    with pytest.raises(ValidationError):
        WorkPayload(title="作品", content="正文", **payload)


@pytest.mark.parametrize(
    "kind,data", [("article", None), ("diagram", diagram_data()), ("guide", guide_data())]
)
async def test_project_roundtrip_and_move(resource_database, kind, data):
    _, token = await seed_user(resource_database, "project_owner")
    async with client_for(token) as client:
        project = (await client.post("/api/v1/works/projects", json={"title": "专题"})).json()
        payload = {
            "title": "作品",
            "content": "正文",
            "kind": kind,
            "data": data,
            "project_id": project["id"],
        }
        response = await client.post("/api/v1/works", json=payload)
        assert response.status_code == 201, response.text
        saved = response.json()
        restored = (await client.get(f"/api/v1/works/{saved['id']}")).json()
        assert restored["kind"] == kind
        assert restored["project_id"] == project["id"]
        if kind == "diagram":
            assert restored["data"]["nodes"][0]["evidence_ids"] == ["E1"]
            assert restored["data"]["nodes"][0]["shape"] == "hexagon"
            assert restored["data"]["nodes"][0]["heading"] == "准备工作"
            assert restored["data"]["nodes"][0]["position"] == {"x": 800, "y": 400}
            assert restored["data"]["nodes"][0]["font_size"] == 28
            assert restored["data"]["nodes"][0]["height"] == 400
            assert restored["data"]["appearance"]["background"] == "#faf4e8"
            assert restored["data"]["appearance"]["footer_text"] == "自定义脚注"
            assert restored["data"]["nodes"][0]["font_family"] == "KaiTi"
            assert restored["data"]["nodes"][0]["text_offset"] == {"x": 12, "y": -8}
            assert restored["data"]["connections"][0]["label"] == "继续"
        if kind == "guide":
            assert restored["data"]["needs_review"] == [True]
            assert restored["data"]["cards"][0]["explanation"] == "修改后的解释"
            assert restored["data"]["cards"][0]["web_evidence"][0]["cited"] is True
            assert restored["data"]["cards"][0]["web_checks"][0]["verdict"] == "insufficient"
        payload["project_id"] = None
        assert (await client.put(f"/api/v1/works/{saved['id']}", json=payload)).status_code == 200
        assert (await client.get("/api/v1/works")).json()[0]["project_id"] is None
        renamed = await client.patch(
            f"/api/v1/works/projects/{project['id']}", json={"title": "新专题"}
        )
        assert renamed.json()["title"] == "新专题"


async def test_projects_are_private_and_require_csrf(resource_database):
    _, owner = await seed_user(resource_database, "project_owner")
    _, other = await seed_user(resource_database, "project_other")
    async with client_for(owner) as client:
        project = (await client.post("/api/v1/works/projects", json={"title": "私有"})).json()
        work = (
            await client.post("/api/v1/works", json={"title": "旧文章", "content": "正文"})
        ).json()
        assert work["kind"] == "article" and work["project_id"] is None
        blocked = await client.post(
            "/api/v1/works/projects", json={"title": "失败"}, headers={"X-CSRF-Token": "invalid"}
        )
        assert blocked.status_code == 403
    async with client_for(other) as client:
        assert (await client.get("/api/v1/works/projects")).json() == []
        assert (await client.get(f"/api/v1/works/{work['id']}")).status_code == 404
        payload = {"title": "越权", "content": "正文", "project_id": project["id"]}
        assert (await client.post("/api/v1/works", json=payload)).status_code == 404
        assert (
            await client.patch(f"/api/v1/works/projects/{project['id']}", json={"title": "越权"})
        ).status_code == 404


async def test_article_typography_roundtrip(resource_database):
    _, token = await seed_user(resource_database, "rich_article_owner")
    doc = {
        "type": "doc",
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": "彩色正文",
                        "marks": [
                            {
                                "type": "textStyle",
                                "attrs": {
                                    "fontFamily": "SimSun, serif",
                                    "fontSize": "24px",
                                    "color": "#224466",
                                },
                            }
                        ],
                    }
                ],
            }
        ],
    }
    async with client_for(token) as client:
        response = await client.post(
            "/api/v1/works", json={"title": "排版文章", "content": "彩色正文", "data": {"doc": doc}}
        )
        assert response.status_code == 201, response.text
        saved = response.json()
        restored = (await client.get(f"/api/v1/works/{saved['id']}")).json()
        assert restored["data"]["doc"] == doc
