"""
Repository for scan history database operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
import json

from app.models.database import ScanHistory, ScanTypeEnum, RiskLevelEnum
from app.models.schemas import RiskFactor, URLScanResponse, MessageScanResponse


def save_scan(
    db: Session,
    scan_type: ScanTypeEnum,
    input_value: str,
    risk_level: RiskLevelEnum,
    risk_score: int,
    risk_factors: List[RiskFactor],
    summary: Optional[str] = None,
) -> ScanHistory:
    """Save a scan result to the database."""
    scan = ScanHistory(
        scan_type=scan_type,
        input_value=input_value,
        risk_level=risk_level,
        risk_score=risk_score,
        risk_factors=json.dumps([f.model_dump() for f in risk_factors]),
        summary=summary,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan


def get_scan_history(
    db: Session,
    limit: int = 50,
    offset: int = 0,
) -> List[ScanHistory]:
    """Get recent scan history."""
    return (
        db.query(ScanHistory)
        .order_by(desc(ScanHistory.created_at))
        .limit(limit)
        .offset(offset)
        .all()
    )


def get_scan_by_id(db: Session, scan_id: int) -> Optional[ScanHistory]:
    """Get a specific scan by ID."""
    return db.query(ScanHistory).filter(ScanHistory.id == scan_id).first()


def scan_to_url_response(scan: ScanHistory) -> URLScanResponse:
    """Convert database scan to URLScanResponse."""
    risk_factors = json.loads(scan.risk_factors) if scan.risk_factors else []
    return URLScanResponse(
        url=scan.input_value,
        risk_level=scan.risk_level,
        risk_score=scan.risk_score,
        risk_factors=[RiskFactor(**f) for f in risk_factors],
        summary=scan.summary or "",
        scanned_at=scan.created_at.isoformat() + "Z",
    )


def scan_to_message_response(scan: ScanHistory) -> MessageScanResponse:
    """Convert database scan to MessageScanResponse."""
    risk_factors = json.loads(scan.risk_factors) if scan.risk_factors else []
    return MessageScanResponse(
        risk_level=scan.risk_level,
        risk_score=scan.risk_score,
        risk_factors=[RiskFactor(**f) for f in risk_factors],
        summary=scan.summary or "",
        scanned_at=scan.created_at.isoformat() + "Z",
    )