from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.api.routes.guides import GuideRequest
from app.schemas.diagram import DiagramRequest
from app.retrieval import service
from app.services import diagram
from app.services.shared_materials import shared_materials


async def test_explicit_shared_selection_excludes_other_cards(monkeypatch):
    cards = shared_materials()[:2]
    monkeypatch.setattr(service, 'rank_shared_materials', lambda *_: [(0.9, card) for card in cards])
    monkeypatch.setattr(service, 'fetch_shared_resource', lambda *_: ('Source text ' * 30, 'now'))
    found, _ = await service.search_shared_evidence('query', None, 3, 'keyword', [cards[1]['id']])
    assert len(found) == 1
    assert found[0].source_url == cards[1]['source_url']
    found, _ = await service.search_shared_evidence('query', None, 3, 'keyword', [])
    assert found == []


async def test_shared_diagram_needs_no_personal_source(monkeypatch):
    from app.services import shared_resource_fetch
    card = shared_materials()[0]
    monkeypatch.setattr(shared_resource_fetch, 'fetch_shared_resource', lambda *_: ('Source text ' * 30, 'now'))
    db = AsyncMock()
    body = DiagramRequest(input_type='shared', input_id=card['id'], template='auto')
    title, _, evidence = await diagram.read_input(db, uuid4(), body)
    assert title == card['title']
    assert evidence[0].source_url == card['source_url']
    db.execute.assert_not_called()
    db.scalar.assert_not_called()


def test_guide_accepts_shared_only_and_article_only_scopes():
    card = shared_materials()[0]
    body = GuideRequest(work_id=uuid4(), source_ids=[], shared_material_ids=[card['id']])
    assert body.include_shared and body.shared_material_ids == [card['id']]
    body = GuideRequest(work_id=uuid4(), source_ids=[], include_shared=False)
    assert not body.include_shared


async def test_joint_diagram_includes_private_and_shared_with_fair_budget(monkeypatch):
    from types import SimpleNamespace
    from app.services import shared_resource_fetch
    sid = uuid4()
    private = SimpleNamespace(id=sid, title="用户笔记", status="ready", kind="fact", version=1)
    monkeypatch.setattr(diagram, 'get_owned_source', AsyncMock(return_value=private))
    monkeypatch.setattr(shared_resource_fetch, 'fetch_shared_resource', lambda *_: ('Shared page ' * 3000, 'now'))
    db = AsyncMock()
    db.scalars.return_value = [SimpleNamespace(content='个人素材' * 4000, id=uuid4(), origin='document', page_number=1, ordinal=0)]
    card = shared_materials()[0]
    body = DiagramRequest(input_type='source', input_id=sid, template='auto',
                          additional_inputs=[{'input_type': 'shared', 'input_id': card['id']}])
    title, scope, evidence = await diagram.read_input(db, uuid4(), body)
    assert '用户笔记' in title and card['title'] in title
    assert '联合分析 2' in scope
    assert len(evidence) == 2
    assert all(len(ref.excerpt) <= 6000 for ref in evidence)
    assert [ref.id for ref in evidence] == ['E1', 'E2']
    assert evidence[1].source_url == card['source_url']


def test_joint_diagram_rejects_duplicate_inputs():
    from pydantic import ValidationError
    sid = uuid4()
    with pytest.raises(ValidationError, match='不能重复'):
        DiagramRequest(input_type='source', input_id=sid, template='auto',
                       additional_inputs=[{'input_type': 'source', 'input_id': str(sid)}])
