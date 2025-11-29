from uuid import uuid4
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, File, UploadFile, HTTPException, Query

from app.config import settings
from app.models.schemas import CaseCreateRequest, CaseMetaResponse
from app.services.case_graph import CaseGraphService

router = APIRouter()
case_graph_service = CaseGraphService()


@router.post("/cases", response_model=CaseMetaResponse)
async def create_case(payload: CaseCreateRequest) -> CaseMetaResponse:
    case_id = uuid4().hex
    created_at = datetime.utcnow()
    case_dir = settings.case_data_dir / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = case_dir / "raw_files"
    raw_dir.mkdir(parents=True, exist_ok=True)

    meta = {
        "case_id": case_id,
        "title": payload.title,
        "description": payload.description,
        "created_at": created_at.isoformat(),
        "files": [],
        "graph_path": None,
    }
    # Save metadata
    import json
    meta_path = case_dir / "case_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return CaseMetaResponse(
        case_id=case_id, title=payload.title, description=payload.description, created_at=created_at, files=[], graph_path=None
    )


@router.post("/cases/{case_id}/upload", response_model=CaseMetaResponse)
async def upload_to_case(case_id: str, file: UploadFile = File(...)) -> CaseMetaResponse:
    case_dir = settings.case_data_dir / case_id
    raw_dir = case_dir / "raw_files"
    if not case_dir.exists() or not raw_dir.exists():
        raise HTTPException(status_code=404, detail="Case not found")
    target = raw_dir / file.filename
    content = await file.read()
    target.write_bytes(content)
    # Update meta file
    meta_path = case_dir / "case_meta.json"
    meta = {}
    if meta_path.exists():
        try:
            import json
            meta = json.loads(meta_path.read_text(encoding='utf-8'))
        except Exception:
            meta = {}
    files = meta.get("files") or []
    if file.filename not in files:
        files.append(file.filename)
    meta["files"] = files
    meta_path.write_text(json.dumps(meta, indent=2), encoding='utf-8')
    return CaseMetaResponse(
        case_id=case_id,
        title=meta.get("title"),
        description=meta.get("description"),
        created_at=datetime.fromisoformat(meta.get("created_at")) if meta.get("created_at") else datetime.utcnow(),
        files=files,
        graph_path=meta.get("graph_path"),
    )


@router.get("/cases", response_model=list[CaseMetaResponse])
async def list_cases() -> list[CaseMetaResponse]:
    out = []
    for p in settings.case_data_dir.iterdir():
        if not p.is_dir():
            continue
        meta_path = p / "case_meta.json"
        try:
            import json
            meta = json.loads(meta_path.read_text(encoding='utf-8')) if meta_path.exists() else {}
            files = meta.get("files", [])
            created_at = datetime.fromisoformat(meta.get("created_at")) if meta.get("created_at") else datetime.utcnow()
            out.append(
                CaseMetaResponse(
                    case_id=p.name,
                    title=meta.get("title"),
                    description=meta.get("description"),
                    created_at=created_at,
                    files=files,
                    graph_path=meta.get("graph_path"),
                )
            )
        except Exception:
            continue
    return out


@router.get("/cases/{case_id}", response_model=CaseMetaResponse)
async def get_case(case_id: str) -> CaseMetaResponse:
    case_dir = settings.case_data_dir / case_id
    if not case_dir.exists():
        raise HTTPException(status_code=404, detail="Case not found")
    meta_path = case_dir / "case_meta.json"
    import json
    if not meta_path.exists():
        # Build default metadata
        files = [f.name for f in (case_dir / "raw_files").iterdir() if f.is_file()] if (case_dir / "raw_files").exists() else []
        return CaseMetaResponse(case_id=case_id, title=None, description=None, created_at=datetime.utcnow(), files=files, graph_path=None)
    meta = json.loads(meta_path.read_text(encoding='utf-8'))
    files = meta.get("files", [])
    created_at = datetime.fromisoformat(meta.get("created_at")) if meta.get("created_at") else datetime.utcnow()
    return CaseMetaResponse(
        case_id=case_id,
        title=meta.get("title"),
        description=meta.get("description"),
        created_at=created_at,
        files=files,
        graph_path=meta.get("graph_path"),
    )


@router.get("/cases/{case_id}/graph")
async def get_case_graph(
    case_id: str,
    include_cross_case: bool = Query(False, description="Include entities from other cases"),
):
    # Return persisted per-case graph if exists, otherwise build & persist
    case_dir = settings.case_data_dir / case_id
    if not case_dir.exists():
        raise HTTPException(status_code=404, detail="Case not found")
    graph_path = case_dir / "graphs" / "graph.json"
    if graph_path.exists():
        import json
        try:
            return json.loads(graph_path.read_text(encoding='utf-8'))
        except Exception:
            pass
    # Build and persist
    graph = case_graph_service.build_graph_for_case(case_id, include_cross_case=include_cross_case)
    case_graph_service.persist_case_graph(case_id, graph)
    return graph
