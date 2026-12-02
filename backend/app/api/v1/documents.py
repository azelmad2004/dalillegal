from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.connection import get_db
from app.models.document import LegalDocument
from app.models.user import Profile
from app.schemas.document import DocumentGenerateRequest, DocumentOut, DocumentTemplateOut
from app.services.document_service import document_service

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("/templates", response_model=List[DocumentTemplateOut])
def list_templates():
    return document_service.list_templates()


@router.post("/generate", response_model=DocumentOut)
def generate_document(
    payload: DocumentGenerateRequest,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return document_service.generate_document(
        db=db,
        user=current_user,
        template_slug=payload.template_slug,
        title=payload.title,
        fields=payload.fields,
    )


@router.get("", response_model=List[DocumentOut])
def list_my_documents(
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(LegalDocument)
        .filter(LegalDocument.user_id == current_user.id)
        .order_by(LegalDocument.created_at.desc())
        .all()
    )


@router.get("/{doc_id}/pdf")
def download_document_pdf(
    doc_id: UUID,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = document_service.get_user_document(db=db, doc_id=doc_id, user=current_user)
    pdf_buffer = document_service.render_pdf_bytes(doc)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="dalil-{doc.template_slug}.pdf"'},
    )
