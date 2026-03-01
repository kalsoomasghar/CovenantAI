"""Seed database with demo user and one sample document + extracted clauses."""
import asyncio
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from app.config import get_settings
from app.database import Base
from app.models import User, Document, ExtractedClause, FinancialMetric, AuditLog, Embedding
from app.models.user import UserRole
from app.auth import get_password_hash

settings = get_settings()


async def run():
    engine = create_async_engine(settings.database_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as db:
        r = await db.execute(select(User).where(User.email == "demo@covenantai.com"))
        if r.scalar_one_or_none():
            print("Demo user already exists. Skip seed.")
            return

        user_id = str(uuid.uuid4())
        user = User(
            id=user_id,
            email="demo@covenantai.com",
            hashed_password=get_password_hash("demo1234"),
            full_name="Demo User",
            role=UserRole.analyst,
        )
        db.add(user)
        await db.flush()

        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)
        doc_id = str(uuid.uuid4())
        sample_path = upload_dir / f"{doc_id}.pdf"
        # Create a minimal PDF placeholder (binary placeholder so file exists)
        sample_path.write_bytes(b"%PDF-1.4 minimal\n%EOF\n")

        doc = Document(
            id=doc_id,
            filename="sample_credit_agreement.pdf",
            file_path=str(sample_path),
            file_size_bytes=len(sample_path.read_bytes()),
            entity_name="Acme Corp",
            status="completed",
            page_count=3,
            uploader_id=user_id,
        )
        db.add(doc)
        await db.flush()

        clauses_data = [
            ("Negative Covenants", "The Borrower shall not, and shall not permit any Subsidiary to, incur any Indebtedness except...", 1, 85),
            ("EBITDA Definition", "EBITDA means, for any period, net income plus interest, taxes, depreciation and amortization, and add-backs for one-time restructuring costs.", 2, 92),
            ("Total Debt", "Total Debt as of the Measurement Date was $125,000,000.", 2, 88),
            ("Interest Coverage Ratio", "The Interest Coverage Ratio shall not be less than 3.00 to 1.00.", 2, 90),
            ("Lien Restrictions", "No Subsidiary may create or permit any Lien on its assets except Liens securing the Obligations.", 3, 87),
        ]
        for ctype, text, page, conf in clauses_data:
            cid = str(uuid.uuid4())
            clause = ExtractedClause(
                id=cid,
                document_id=doc_id,
                clause_type=ctype,
                extracted_value=text,
                original_paragraph=text,
                page_number=page,
                bbox_x=100,
                bbox_y=200,
                bbox_width=300,
                bbox_height=40,
                confidence_score=conf,
                validation_status="passed",
            )
            db.add(clause)
            audit = AuditLog(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                action="extraction",
                entity_type="clause",
                entity_id=cid,
                source_paragraph=text,
                extracted_value=text,
                model_used="seed_mock_v1",
            )
            db.add(audit)

        for name, val, num, unit, page in [
            ("Total Debt", "$125,000,000", 125_000_000, "USD", 2),
            ("EBITDA", "$41,500,000", 41_500_000, "USD", 3),
            ("Interest Coverage Ratio", "3.00x", 3.0, "ratio", 2),
        ]:
            fm = FinancialMetric(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                metric_name=name,
                extracted_value=val,
                numeric_value=num,
                unit=unit,
                page_number=page,
                validation_passed="true",
                confidence_score=88,
            )
            db.add(fm)

        for i, (ctype, text, page, _) in enumerate(clauses_data):
            emb = Embedding(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                chunk_index=i,
                page_number=page,
                content=text,
                clause_type=ctype,
            )
            db.add(emb)

        await db.commit()
        print("Seed done. Demo user: demo@covenantai.com / demo1234")
        print("Sample document ID:", doc_id)


if __name__ == "__main__":
    asyncio.run(run())
