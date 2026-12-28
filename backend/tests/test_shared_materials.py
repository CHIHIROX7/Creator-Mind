from test_auth_resources import client_for, seed_user
from test_auth_resources import material_storage as material_storage
from test_auth_resources import resource_database as resource_database

from app.services.shared_materials import material_text, shared_materials


def test_catalog_contains_licensed_text_cards_in_all_categories():
    rows = shared_materials()
    assert len(rows) == 8
    assert {r["category"] for r in rows} == {"音乐", "美术", "人文历史", "科技"}
    assert len({r["id"] for r in rows}) == len(rows)
    assert all(len(r["content"]) > 150 for r in rows)
    assert all(r["license_url"].startswith("https://") for r in rows)
    assert all("不包含外部" in material_text(r) for r in rows)


async def test_shared_catalog_is_common_but_imports_are_private(
    resource_database, material_storage
):
    _, owner = await seed_user(resource_database, "shared_owner")
    _, other = await seed_user(resource_database, "shared_other")
    async with client_for(owner) as client:
        rows = (await client.get("/api/v1/shared-materials")).json()
        item = rows[0]
        result = await client.post(f"/api/v1/shared-materials/{item['id']}/import")
        assert result.status_code == 200, result.text
        source = result.json()
        assert source["title"] == item["title"]
        downloaded = await client.get(f"/api/v1/sources/{source['id']}/download")
        assert downloaded.status_code == 200
        assert item["content"] in downloaded.content.decode("utf-8")
        assert item["license_url"] in downloaded.content.decode("utf-8")
        blocked = await client.post(
            f"/api/v1/shared-materials/{item['id']}/import", headers={"X-CSRF-Token": "invalid"}
        )
        assert blocked.status_code == 403
    async with client_for(other) as client:
        assert (await client.get("/api/v1/shared-materials")).json() == rows
        assert (await client.get("/api/v1/sources")).json() == []
        assert (await client.get(f"/api/v1/sources/{source['id']}/download")).status_code == 404
        missing = await client.post("/api/v1/shared-materials/unknown/import")
        assert missing.status_code == 404
