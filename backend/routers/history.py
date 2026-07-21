"""
GET /history  — paginated scan history
GET /stats    — aggregate statistics
GET /download-report/{scan_id} — download PDF
"""
from __future__ import annotations
import json
import os
from collections import Counter
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, ScanRecord
from schemas import ScanSummary, StatsResponse
from services.report_generator import generate_pdf_report
from schemas import ScanResult

router = APIRouter(prefix="/api", tags=["history"])
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "../../reports")


@router.get("/history", response_model=list[ScanSummary])
async def get_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ScanRecord).order_by(desc(ScanRecord.created_at)).offset(skip).limit(limit)
    )
    return result.scalars().all()


@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(ScanRecord))).scalars().all()

    total = len(rows)
    phishing = sum(1 for r in rows if r.prediction == "phishing")
    legit = total - phishing
    avg_conf = round(sum(r.confidence for r in rows) / total, 3) if total else 0.0

    risk_dist: dict[str, int] = Counter(r.risk_level for r in rows)

    # Top keywords from raw_result JSON
    keyword_counter: Counter = Counter()
    domain_counter: Counter = Counter()
    for r in rows:
        try:
            data = json.loads(r.raw_result)
            for kw in data.get("content_analysis", {}).get("suspicious_keywords", []):
                keyword_counter[kw] += 1
            for u in data.get("urls", []):
                if u.get("risk") in ("malicious", "suspicious"):
                    domain_counter[u.get("domain", "")] += 1
        except Exception:
            pass

    # Daily scans (last 30 days)
    from datetime import datetime, timedelta
    daily: dict[str, int] = {}
    for r in rows:
        day = r.created_at.strftime("%Y-%m-%d")
        daily[day] = daily.get(day, 0) + 1

    return StatsResponse(
        total_scans=total,
        phishing_count=phishing,
        legitimate_count=legit,
        avg_confidence=avg_conf,
        risk_distribution=dict(risk_dist),
        top_keywords=[{"keyword": k, "count": v} for k, v in keyword_counter.most_common(10)],
        top_domains=[{"domain": d, "count": v} for d, v in domain_counter.most_common(10)],
        daily_scans=[{"date": d, "count": c} for d, c in sorted(daily.items())[-30:]],
    )


@router.get("/download-report/{scan_id}")
async def download_report(scan_id: str, db: AsyncSession = Depends(get_db)):
    row = (await db.execute(
        select(ScanRecord).where(ScanRecord.scan_id == scan_id)
    )).scalar_one_or_none()

    if not row:
        raise HTTPException(404, "Scan not found")

    pdf_path = os.path.join(REPORTS_DIR, f"report_{scan_id}.pdf")
    if not os.path.exists(pdf_path):
        # Regenerate
        result = ScanResult.model_validate_json(row.raw_result)
        pdf_path = generate_pdf_report(result)

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"phishing_report_{scan_id[:8]}.pdf",
    )
