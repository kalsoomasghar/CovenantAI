"""SME entity profile and vLEI placeholder."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/entity-profile", tags=["entity-profile"])


class EntityProfile(BaseModel):
    document_id: Optional[str] = None
    entity_name: Optional[str] = None
    vlei: Optional[str] = None  # Verifiable Legal Entity Identifier
    vlei_verified: bool = False
    note: str = "vLEI integration placeholder — architecture ready for identity verification"


@router.get("/{document_id}", response_model=EntityProfile)
async def get_entity_profile(document_id: str, user: User = Depends(get_current_user)):
    """Return entity profile with vLEI field. Backend can later resolve document -> entity -> vLEI."""
    return EntityProfile(
        document_id=document_id,
        entity_name=None,
        vlei=None,
        vlei_verified=False,
        note="vLEI integration placeholder — architecture ready for identity verification",
    )


@router.patch("/{document_id}", response_model=EntityProfile)
async def update_entity_profile(
    document_id: str,
    body: EntityProfile,
    user: User = Depends(get_current_user),
):
    """Update entity name and vLEI placeholder (no persistence in MVP)."""
    return EntityProfile(
        document_id=document_id,
        entity_name=body.entity_name,
        vlei=body.vlei,
        vlei_verified=body.vlei_verified,
        note=body.note,
    )
