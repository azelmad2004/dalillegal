from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.exceptions import NotFoundException
from app.database.connection import get_db
from app.models.admin_log import AdminLog
from app.models.conversation import Conversation
from app.models.document import LegalDocument
from app.models.guide import Guide
from app.models.legal_source import LegalSource
from app.models.user import Profile
from app.schemas.auth import MessageResponse
from app.schemas.guide import GuideCreate, GuideOut, GuideUpdate
from app.schemas.legal import LegalSourceCreate, LegalSourceOut, LegalSourceUpdate
from app.schemas.user import UserProfileResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


def _log_admin_action(db: Session, admin_id: UUID, action: str, target_type: str, target_id: str):
    db.add(
        AdminLog(
            admin_id=admin_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
        )
    )


@router.get("/dashboard")
def admin_dashboard(
    _: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return {
        "users_count": db.query(Profile).count(),
        "conversations_count": db.query(Conversation).count(),
        "documents_count": db.query(LegalDocument).count(),
        "legal_sources_count": db.query(LegalSource).count(),
        "guides_count": db.query(Guide).count(),
    }


@router.get("/users", response_model=List[UserProfileResponse])
def admin_list_users(
    _: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(Profile).order_by(Profile.created_at.desc()).limit(100).all()


@router.post("/legal-sources", response_model=LegalSourceOut)
def admin_create_legal_source(
    payload: LegalSourceCreate,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    source = LegalSource(**payload.model_dump())
    db.add(source)
    db.flush()
    _log_admin_action(db, admin.id, "create_legal_source", "legal_source", str(source.id))
    db.commit()
    db.refresh(source)
    return source


@router.put("/legal-sources/{source_id}", response_model=LegalSourceOut)
def admin_update_legal_source(
    source_id: UUID,
    payload: LegalSourceUpdate,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    source = db.query(LegalSource).filter(LegalSource.id == source_id).first()
    if not source:
        raise NotFoundException("Legal source not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(source, k, v)
    _log_admin_action(db, admin.id, "update_legal_source", "legal_source", str(source.id))
    db.commit()
    db.refresh(source)
    return source


@router.delete("/legal-sources/{source_id}", response_model=MessageResponse)
def admin_delete_legal_source(
    source_id: UUID,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    source = db.query(LegalSource).filter(LegalSource.id == source_id).first()
    if not source:
        raise NotFoundException("Legal source not found.")
    db.delete(source)
    _log_admin_action(db, admin.id, "delete_legal_source", "legal_source", str(source_id))
    db.commit()
    return MessageResponse(ok=True, message="Legal source deleted.")


@router.post("/guides", response_model=GuideOut)
def admin_create_guide(
    payload: GuideCreate,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    guide = Guide(**payload.model_dump())
    db.add(guide)
    db.flush()
    _log_admin_action(db, admin.id, "create_guide", "guide", str(guide.id))
    db.commit()
    db.refresh(guide)
    return guide


@router.put("/guides/{guide_id}", response_model=GuideOut)
def admin_update_guide(
    guide_id: UUID,
    payload: GuideUpdate,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    guide = db.query(Guide).filter(Guide.id == guide_id).first()
    if not guide:
        raise NotFoundException("Guide not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(guide, k, v)
    _log_admin_action(db, admin.id, "update_guide", "guide", str(guide.id))
    db.commit()
    db.refresh(guide)
    return guide


@router.delete("/guides/{guide_id}", response_model=MessageResponse)
def admin_delete_guide(
    guide_id: UUID,
    admin: Profile = Depends(require_admin),
    db: Session = Depends(get_db),
):
    guide = db.query(Guide).filter(Guide.id == guide_id).first()
    if not guide:
        raise NotFoundException("Guide not found.")
    db.delete(guide)
    _log_admin_action(db, admin.id, "delete_guide", "guide", str(guide_id))
    db.commit()
    return MessageResponse(ok=True, message="Guide deleted.")
