import json
from io import BytesIO
from typing import Any, Dict, List
from uuid import UUID

from fastapi import HTTPException, status
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.document import LegalDocument
from app.models.user import Profile

TEMPLATE_CATALOG: Dict[str, Dict[str, Any]] = {
    "bail-habitation": {
        "slug": "bail-habitation",
        "title": "Modèle de contrat de bail d'habitation (Loi 67-12)",
        "category": "Immobilier",
        "description": "Modèle indicatif de bail à usage d'habitation à adapter et faire relire.",
        "required_fields": ["bailleur_nom", "locataire_nom", "adresse_bien", "loyer_mensuel"],
        "template": (
            "CONTRAT DE BAIL D'HABITATION (MODÈLE INDICATIF - LOI 67-12)\n\n"
            "Entre le Bailleur : {bailleur_nom}\n"
            "Et le Locataire : {locataire_nom}\n"
            "Bien loué : {adresse_bien}\n"
            "Loyer mensuel convenu : {loyer_mensuel} MAD\n\n"
            "Avertissement : Modèle générique nécessitant une relecture juridique avant signature."
        ),
    },
    "mise-en-demeure": {
        "slug": "mise-en-demeure",
        "title": "Modèle de mise en demeure",
        "category": "Contentieux",
        "description": "Courrier formel de mise en demeure à adapter selon la nature de l'obligation.",
        "required_fields": ["expediteur_nom", "destinataire_nom", "objet", "delai_jours"],
        "template": (
            "LETTRE DE MISE EN DEMEURE (MODÈLE INDICATIF)\n\n"
            "Expéditeur : {expediteur_nom}\n"
            "Destinataire : {destinataire_nom}\n"
            "Objet : {objet}\n\n"
            "Par la présente, je vous mets en demeure de régulariser la situation susvisée "
            "dans un délai de {delai_jours} jours à compter de la réception.\n\n"
            "Avertissement : Modèle générique nécessitant une relecture juridique."
        ),
    },
    "convocation-ecoute-travail": {
        "slug": "convocation-ecoute-travail",
        "title": "Modèle de convocation à entretien préalable (Art. 62 Code du Travail)",
        "category": "Travail",
        "description": "Modèle indicatif de convocation à l'entretien d'écoute préalable.",
        "required_fields": ["employeur_nom", "salarie_nom", "date_entretien", "lieu"],
        "template": (
            "CONVOCATION À L'ENTRETIEN PRÉALABLE (MODÈLE INDICATIF - ART. 62)\n\n"
            "Employeur : {employeur_nom}\n"
            "Salarié : {salarie_nom}\n"
            "Date et heure : {date_entretien}\n"
            "Lieu : {lieu}\n\n"
            "Conformément à l'article 62 du Code du Travail, vous êtes convié(e) à un entretien "
            "préalable et pouvez vous faire assister par un délégué des salariés ou représentant syndical."
        ),
    },
    "demande-administrative": {
        "slug": "demande-administrative",
        "title": "Modèle de demande administrative écrite",
        "category": "Administration",
        "description": "Modèle de demande écrite adressée à une administration publique.",
        "required_fields": ["demandeur_nom", "administration", "objet"],
        "template": (
            "DEMANDE ADMINISTRATIVE (MODÈLE INDICATIF)\n\n"
            "Demandeur : {demandeur_nom}\n"
            "À l'attention de : {administration}\n"
            "Objet : {objet}\n\n"
            "Avertissement : Modèle générique à compléter et vérifier avant dépôt."
        ),
    },
    "pv-ag-sarl": {
        "slug": "pv-ag-sarl",
        "title": "Modèle de procès-verbal d'assemblée générale (SARL)",
        "category": "Entreprise",
        "description": "Modèle indicatif de PV d'assemblée générale pour société SARL.",
        "required_fields": ["societe_nom", "date_ag", "ordre_du_jour"],
        "template": (
            "PROCÈS-VERBAL D'ASSEMBLÉE GÉNÉRALE — {societe_nom} (MODÈLE INDICATIF)\n\n"
            "Date : {date_ag}\n"
            "Ordre du jour : {ordre_du_jour}\n\n"
            "Avertissement : Modèle générique à valider par un professionnel avant dépôt."
        ),
    },
}

TEMPLATE_DISCLAIMER = (
    "Ce document est un modèle générique généré automatiquement à titre indicatif. "
    "Il ne constitue pas un document officiel certifié et doit être relu par un professionnel du droit."
)


class DocumentService:
    def list_templates(self) -> List[Dict[str, Any]]:
        return [
            {
                "slug": t["slug"],
                "title": t["title"],
                "category": t["category"],
                "description": t["description"],
                "required_fields": t["required_fields"],
                "disclaimer": TEMPLATE_DISCLAIMER,
            }
            for t in TEMPLATE_CATALOG.values()
        ]

    def generate_document(
        self,
        db: Session,
        user: Profile,
        template_slug: str,
        title: str,
        fields: Dict[str, Any],
    ) -> LegalDocument:
        tpl = TEMPLATE_CATALOG.get(template_slug)
        if not tpl:
            raise NotFoundException(f"Template '{template_slug}' not found.")

        missing = [f for f in tpl["required_fields"] if not str(fields.get(f, "")).strip()]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Missing required template fields: {', '.join(missing)}",
            )

        safe_fields = {k: str(v).strip() for k, v in fields.items()}
        rendered_text = tpl["template"].format(**safe_fields)

        doc = LegalDocument(
            user_id=user.id,
            template_slug=template_slug,
            title=title.strip(),
            payload_json=json.dumps(safe_fields, ensure_ascii=False),
            rendered_text=rendered_text,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc

    def get_user_document(self, db: Session, doc_id: UUID, user: Profile) -> LegalDocument:
        doc = db.query(LegalDocument).filter(LegalDocument.id == doc_id).first()
        if not doc:
            raise NotFoundException("Document not found.")
        if doc.user_id != user.id:
            raise ForbiddenException("You do not have access to this document.")
        return doc

    def render_pdf_bytes(self, doc: LegalDocument) -> BytesIO:
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        y = height - 60
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(50, y, doc.title[:90])
        y -= 24

        pdf.setFont("Helvetica", 9)
        pdf.drawString(50, y, TEMPLATE_DISCLAIMER[:105])
        y -= 28

        pdf.setFont("Helvetica", 10)
        for line in doc.rendered_text.splitlines():
            if y < 60:
                pdf.showPage()
                pdf.setFont("Helvetica", 10)
                y = height - 60
            pdf.drawString(50, y, line[:100])
            y -= 16

        pdf.save()
        buffer.seek(0)
        return buffer


document_service = DocumentService()
