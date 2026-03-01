"""
Extraction pipeline: mock implementation + hooks for Unstructured/LlamaParse and RAG.
Modular separation: parsing -> retrieval -> validation.
"""
import uuid
import re
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.document import Document
from app.models.extracted_clause import ExtractedClause
from app.models.financial_metric import FinancialMetric
from app.models.audit_log import AuditLog
from app.models.embedding import Embedding

settings = get_settings()

# Clause types the agent must search for (agentic RAG targets)
TARGET_CLAUSE_TYPES = [
    "Negative Covenants",
    "EBITDA Definition",
    "Total Debt",
    "Interest Coverage Ratio",
    "Lien Restrictions",
]

# Mock snippets for demo when no real OCR/LLM available
MOCK_CLAUSE_SNIPPETS = {
    "Negative Covenants": "The Borrower shall not, and shall not permit any Subsidiary to, incur any Indebtedness except...",
    "EBITDA Definition": "EBITDA means, for any period, net income plus interest, taxes, depreciation and amortization, and add-backs for one-time restructuring costs and permitted acquisitions.",
    "Total Debt": "Total Debt as of the Measurement Date was $125,000,000.",
    "Interest Coverage Ratio": "The Interest Coverage Ratio shall not be less than 3.00 to 1.00.",
    "Lien Restrictions": "No Subsidiary may create or permit any Lien on its assets except Liens securing the Obligations and customary exceptions.",
}


def _confidence_from_mock() -> int:
    import random
    return random.randint(65, 98)


def _bbox_mock(page: int):
    import random
    return (
        random.uniform(50, 400),
        random.uniform(50, 700),
        random.uniform(200, 350),
        random.uniform(20, 80),
    )


async def run_ocr_and_layout_parsing(file_path: str) -> list[dict]:
    """
    Placeholder: Unstructured.io or LlamaParse.
    Returns list of elements with text, page, bbox.
    """
    # Mock: return fake elements so pipeline can run without API keys
    elements = []
    for p in range(1, 4):
        for i, (ctype, text) in enumerate(MOCK_CLAUSE_SNIPPETS.items()):
            x, y, w, h = _bbox_mock(p)
            elements.append({
                "text": text,
                "page": p,
                "bbox": {"x": x, "y": y, "width": w, "height": h},
                "type": "narrative",
            })
    return elements


async def agentic_retrieval_for_clauses(elements: list[dict]) -> list[dict]:
    """
    Agentic RAG: search for Negative Covenants, EBITDA Definition, etc.
    Returns list of { clause_type, text, page, bbox }.
    """
    results = []
    for ctype in TARGET_CLAUSE_TYPES:
        for el in elements:
            if ctype.lower() in el.get("text", "").lower() or ctype in MOCK_CLAUSE_SNIPPETS:
                results.append({
                    "clause_type": ctype,
                    "text": MOCK_CLAUSE_SNIPPETS.get(ctype, el["text"]),
                    "page": el["page"],
                    "bbox": el.get("bbox", {}),
                })
                break
        else:
            results.append({
                "clause_type": ctype,
                "text": MOCK_CLAUSE_SNIPPETS.get(ctype, f"Sample text for {ctype}"),
                "page": 1,
                "bbox": {"x": 100, "y": 200, "width": 300, "height": 40},
            })
    return results


def run_financial_validation(clauses: list[dict], metrics: list[dict]) -> list[dict]:
    """
    Verify Debt/EBITDA, ratio consistency; flag mismatches.
    Returns list of validation results per metric/clause.
    """
    validated = []
    for m in metrics:
        status = "passed"
        msg = None
        if "Debt" in m.get("metric_name", "") and "EBITDA" in str(m.get("extracted_value", "")):
            # Mock check
            status = "passed"
            msg = "Debt/EBITDA consistent with covenant."
        validated.append({**m, "validation_passed": status, "validation_message": msg})
    return validated


async def run_full_extraction_pipeline(db: AsyncSession, document: Document) -> None:
    """
    Run OCR -> agentic clause extraction -> financial validation -> persist.
    """
    file_path = document.file_path
    if not Path(file_path).exists():
        # Still create mock data for demo
        elements = []
        for p in range(1, 4):
            for ctype, text in MOCK_CLAUSE_SNIPPETS.items():
                x, y, w, h = _bbox_mock(p)
                elements.append({"text": text, "page": p, "bbox": {"x": x, "y": y, "width": w, "height": h}, "type": "narrative"})
    else:
        elements = await run_ocr_and_layout_parsing(file_path)

    clause_results = await agentic_retrieval_for_clauses(elements)
    doc_id = document.id

    # Build mock financial metrics
    mock_metrics = [
        {"metric_name": "Total Debt", "extracted_value": "$125,000,000", "numeric_value": 125_000_000, "unit": "USD", "page_number": 2},
        {"metric_name": "EBITDA", "extracted_value": "$41,500,000", "numeric_value": 41_500_000, "unit": "USD", "page_number": 3},
        {"metric_name": "Interest Coverage Ratio", "extracted_value": "3.00x", "numeric_value": 3.0, "unit": "ratio", "page_number": 2},
    ]
    validated_metrics = run_financial_validation(clause_results, mock_metrics)

    # Persist clauses
    for cr in clause_results:
        conf = _confidence_from_mock()
        bbox = cr.get("bbox", {})
        clause = ExtractedClause(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            clause_type=cr["clause_type"],
            extracted_value=cr["text"],
            original_paragraph=cr["text"],
            page_number=cr["page"],
            bbox_x=bbox.get("x"),
            bbox_y=bbox.get("y"),
            bbox_width=bbox.get("width"),
            bbox_height=bbox.get("height"),
            confidence_score=conf,
            validation_status="passed",
        )
        db.add(clause)
        # Audit
        audit = AuditLog(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            action="extraction",
            entity_type="clause",
            entity_id=clause.id,
            source_paragraph=cr["text"],
            extracted_value=cr["text"],
            model_used="mock_extractor_v1",
        )
        db.add(audit)

    # Persist financial metrics
    for vm in validated_metrics:
        fm = FinancialMetric(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            metric_name=vm["metric_name"],
            extracted_value=vm.get("extracted_value"),
            numeric_value=vm.get("numeric_value"),
            unit=vm.get("unit"),
            page_number=vm.get("page_number"),
            validation_passed=vm.get("validation_passed", "true"),
            validation_message=vm.get("validation_message"),
            confidence_score=_confidence_from_mock(),
        )
        db.add(fm)

    # Mock embeddings for RAG (store as empty or simple hash for demo)
    for i, cr in enumerate(clause_results):
        emb = Embedding(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            chunk_index=i,
            page_number=cr["page"],
            content=cr["text"],
            clause_type=cr["clause_type"],
            embedding_vector="",  # pgvector would store real vector
        )
        db.add(emb)

    document.status = "completed"
    document.page_count = max((e.get("page", 1) for e in elements), default=3)
    await db.flush()


async def get_structured_data(db: AsyncSession, document_id: str) -> dict:
    """GET /documents/{id}/structured-data: clauses + financial metrics."""
    from sqlalchemy import select
    from app.models.extracted_clause import ExtractedClause
    from app.models.financial_metric import FinancialMetric

    r = await db.execute(select(ExtractedClause).where(ExtractedClause.document_id == document_id).order_by(ExtractedClause.page_number))
    clauses = r.scalars().all()
    r2 = await db.execute(select(FinancialMetric).where(FinancialMetric.document_id == document_id))
    metrics = r2.scalars().all()

    return {
        "document_id": document_id,
        "clauses": [
            {
                "id": c.id,
                "clause_type": c.clause_type,
                "extracted_value": c.edited_value or c.extracted_value,
                "page_number": c.page_number,
                "confidence_score": c.confidence_score,
                "validation_status": c.validation_status,
                "bbox": {"x": c.bbox_x, "y": c.bbox_y, "width": c.bbox_width, "height": c.bbox_height} if c.bbox_x else None,
            }
            for c in clauses
        ],
        "financial_metrics": [
            {
                "id": m.id,
                "metric_name": m.metric_name,
                "extracted_value": m.extracted_value,
                "numeric_value": m.numeric_value,
                "unit": m.unit,
                "validation_passed": m.validation_passed,
            }
            for m in metrics
        ],
    }
