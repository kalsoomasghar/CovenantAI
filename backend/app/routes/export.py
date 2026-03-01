"""Export: Excel and JSON."""
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.document import Document
from app.models.extracted_clause import ExtractedClause
from app.models.financial_metric import FinancialMetric
from app.services.document_service import get_document

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/documents/{document_id}/excel")
async def export_excel(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    doc = await get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    r = await db.execute(select(ExtractedClause).where(ExtractedClause.document_id == document_id).order_by(ExtractedClause.page_number))
    clauses = r.scalars().all()
    r2 = await db.execute(select(FinancialMetric).where(FinancialMetric.document_id == document_id))
    metrics = r2.scalars().all()

    try:
        from openpyxl import Workbook
    except ImportError:
        raise HTTPException(status_code=500, detail="openpyxl not installed")
    wb = Workbook()
    # Covenants sheet
    ws = wb.active
    ws.title = "Covenants"
    ws.append(["Covenant Type", "Extracted Value", "Page", "Confidence", "Validation Status"])
    for c in clauses:
        ws.append([
            c.clause_type,
            c.edited_value or c.extracted_value,
            c.page_number,
            c.confidence_score,
            c.validation_status or "",
        ])
    # Financial metrics sheet
    ws2 = wb.create_sheet("Financial Metrics")
    ws2.append(["Metric", "Value", "Numeric", "Unit", "Page", "Validation"])
    for m in metrics:
        ws2.append([
            m.metric_name,
            m.extracted_value,
            m.numeric_value,
            m.unit,
            m.page_number,
            m.validation_passed or "",
        ])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    filename = (doc.filename or "export").replace(".pdf", "_covenants.xlsx")
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename={filename}"})


@router.get("/documents/{document_id}/json")
async def export_json(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    from app.services.extraction_service import get_structured_data
    doc = await get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    data = await get_structured_data(db, document_id)
    import json
    return data  # FastAPI will JSON-serialize
