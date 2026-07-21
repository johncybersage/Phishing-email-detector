"""
POST /scan  — scan raw email text
POST /upload — scan uploaded .eml / .txt file
"""
from __future__ import annotations
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, ScanRecord
from schemas import EmailScanRequest, ScanResult
from services.scanner import run_scan
from config import get_settings

router = APIRouter(prefix="/api", tags=["scan"])
settings = get_settings()

MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


async def _persist(result: ScanResult, db: AsyncSession):
    record = ScanRecord(
        scan_id=result.scan_id,
        subject=result.subject,
        sender=result.sender,
        prediction=result.prediction,
        confidence=result.confidence,
        risk_score=result.risk_score,
        risk_level=result.risk_level,
        threats_found=len(result.threats),
        urls_found=len(result.urls),
        raw_result=result.model_dump_json(),
    )
    db.add(record)
    await db.commit()


@router.post("/scan", response_model=ScanResult)
async def scan_email(req: EmailScanRequest, db: AsyncSession = Depends(get_db)):
    result = await run_scan(req.raw_email)
    await _persist(result, db)
    return result


@router.post("/upload", response_model=ScanResult)
async def upload_email(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    allowed = {".eml", ".txt", ".msg"}
    import os
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(400, f"Unsupported file type '{ext}'. Allowed: {allowed}")

    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(413, f"File exceeds {settings.MAX_FILE_SIZE_MB} MB limit")

    raw = content.decode("utf-8", errors="replace")
    result = await run_scan(raw)
    await _persist(result, db)
    return result
