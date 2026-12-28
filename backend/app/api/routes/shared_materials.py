from io import BytesIO

from fastapi import APIRouter, HTTPException, UploadFile

from app.api.deps import CsrfProtected, CurrentIdentity, DbSession
from app.api.routes.sources import upload_source
from app.schemas.source import SourceOut
from app.services.shared_materials import material_text, shared_materials

router = APIRouter(prefix="/shared-materials", tags=["shared-materials"])


@router.get("")
async def list_shared_materials(identity: CurrentIdentity):
    return shared_materials()


@router.post("/{material_id}/import", response_model=SourceOut, dependencies=[CsrfProtected])
async def import_shared_material(material_id: str, db: DbSession, identity: CurrentIdentity):
    item = next((item for item in shared_materials() if item["id"] == material_id), None)
    if item is None:
        raise HTTPException(404, "共享素材不存在")
    file = UploadFile(
        filename=material_id + ".txt", file=BytesIO(material_text(item).encode("utf-8"))
    )
    return await upload_source(
        db, identity, file, kind="fact", title=item["title"], source_url=item["source_url"]
    )
