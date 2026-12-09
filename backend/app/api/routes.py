"""
API routes for SafeLink risk assessment.
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.models.schemas import (
    URLScanRequest, URLScanResponse,
    MessageScanRequest, MessageScanResponse,
    HealthResponse, ScanHistoryResponse
)
from app.services.risk_analyzer import analyze_url, analyze_message
from app.core.database import get_db
from app.services.scan_repository import (
    save_scan, get_scan_history, get_scan_by_id,
    scan_to_url_response, scan_to_message_response,
    export_scan_report
)
from app.models.database import ScanTypeEnum, RiskLevelEnum

router = APIRouter(prefix="/api/v1", tags=["risk-assessment"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse()


@router.post("/scan/url", response_model=URLScanResponse)
async def scan_url(request: URLScanRequest, db: Session = Depends(get_db)):
    """
    Analyze a URL for phishing, malware, and other risks.

    Returns a risk assessment with plain-language explanations
    of any suspicious characteristics found.
    """
    try:
        result = analyze_url(str(request.url))

        # Save to database
        save_scan(
            db=db,
            scan_type=ScanTypeEnum.URL,
            input_value=str(request.url),
            risk_level=result.risk_level,
            risk_score=result.risk_score,
            risk_factors=result.risk_factors,
            summary=result.summary,
        )

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/scan/message", response_model=MessageScanResponse)
async def scan_message(request: MessageScanRequest, db: Session = Depends(get_db)):
    """
    Analyze a message/text for social engineering indicators.

    Checks for urgency tactics, credential requests, fake prizes,
    and other common scam patterns.
    """
    try:
        result = analyze_message(request.text)

        # Save to database
        save_scan(
            db=db,
            scan_type=ScanTypeEnum.MESSAGE,
            input_value=request.text,
            risk_level=result.risk_level,
            risk_score=result.risk_score,
            risk_factors=result.risk_factors,
            summary=result.summary,
        )

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/history", response_model=List[ScanHistoryResponse])
async def get_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Get scan history.
    """
    scans = get_scan_history(db, limit=limit, offset=offset)
    return [
        ScanHistoryResponse(
            id=s.id,
            scan_type=s.scan_type,
            input_value=s.input_value,
            risk_level=s.risk_level,
            risk_score=s.risk_score,
            summary=s.summary,
            created_at=s.created_at.isoformat() + "Z",
        )
        for s in scans
    ]


@router.get("/history/{scan_id}", response_model=ScanHistoryResponse)
async def get_history_item(scan_id: int, db: Session = Depends(get_db)):
    """
    Get a specific scan by ID.
    """
    scan = get_scan_by_id(db, scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanHistoryResponse(
        id=scan.id,
        scan_type=scan.scan_type,
        input_value=scan.input_value,
        risk_level=scan.risk_level,
        risk_score=scan.risk_score,
        summary=scan.summary,
        created_at=scan.created_at.isoformat() + "Z",
    )


@router.get("/report/{scan_id}")
async def get_scan_report(
    scan_id: int,
    db: Session = Depends(get_db),
):
    """
    Download a detailed scan report as a text file.
    Returns a JSON with the report path for file download.
    """
    try:
        output_path = export_scan_report(db, scan_id, f"/tmp/scan_report_{scan_id}.txt")
        return {
            "scan_id": scan_id,
            "report_path": str(output_path),
            "report_filename": f"safelink_report_{scan_id}.txt",
            "message": "Report generated successfully. Download the file from the path.",
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")