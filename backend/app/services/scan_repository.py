"""
Repository for scan history database operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
import json
from datetime import datetime
from pathlib import Path
import os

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


def export_scan_report(
    db: Session,
    scan_id: int,
    output_path: str,
) -> str:
    """
    Export a single scan report to a formatted text file.
    Creates a human-readable report suitable for sharing or records.
    Returns the path where the file was written.
    """
    scan = get_scan_by_id(db, scan_id)
    if not scan:
        raise ValueError(f"Scan with ID {scan_id} not found")

    risk_factors = json.loads(scan.risk_factors) if scan.risk_factors else []

    # Format risk level with description
    risk_level_labels = {
        "safe": ("SAFE", "This URL appears safe based on our checks. No obvious risk factors detected."),
        "low": ("LOW", "This URL has minor risk indicators. Exercise normal caution."),
        "medium": ("MEDIUM", "This URL has several suspicious characteristics. Be cautious and verify independently before proceeding."),
        "high": ("HIGH", "This URL shows strong signs of being malicious. Avoid clicking and do not enter any personal information."),
        "critical": ("CRITICAL", "This URL is highly likely to be a phishing or malware link. Do not click under any circumstances."),
    }

    level_name, level_desc = risk_level_labels.get(
        scan.risk_level, (scan.risk_level, "")
    )

    # Format risk factors for report
    factors_text = "\n".join(
        f"- **{f['name']}** (Severity: {f['severity'].upper()}): {f['description']}"
        for f in risk_factors
    )
    if not factors_text:
        factors_text = "No risk factors detected."

    # Format the report
    report_lines = [
        "=" * 60,
        "Safelink Risk Assessment Report",
        "=" * 60,
        "",
        f"Scan ID: {scan.id}",
        f"Scan Type: {scan.scan_type.upper()}",
        f"Input: {scan.input_value}",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "RISK ASSESSMENT",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        f"Risk Level: {level_name}",
        f"Risk Score: {scan.risk_score}/100",
        "",
        f"{level_desc}",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "RISK FACTORS DETECTED",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        factors_text,
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "ADDITIONAL INFORMATION",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        f"Scanned At: {scan.created_at.isoformat()}",
        "",
        "'This tool provides risk indicators only, not a guarantee of safety.'",
        "Always verify independently before clicking links or sharing information.",
        "",
        "=" * 60,
    ]

    # Write to file - use forward slashes for Windows compatibility
    output_file = Path(output_path.replace("\\", "/"))
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(report_lines))

    return str(output_path)