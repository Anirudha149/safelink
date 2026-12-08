"""
API routes for SafeLink risk assessment.
"""
from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    URLScanRequest, URLScanResponse,
    MessageScanRequest, MessageScanResponse,
    HealthResponse
)
from app.services.risk_analyzer import analyze_url, analyze_message

router = APIRouter(prefix="/api/v1", tags=["risk-assessment"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse()


@router.post("/scan/url", response_model=URLScanResponse)
async def scan_url(request: URLScanRequest):
    """
    Analyze a URL for phishing, malware, and other risks.

    Returns a risk assessment with plain-language explanations
    of any suspicious characteristics found.
    """
    try:
        result = analyze_url(str(request.url))
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/scan/message", response_model=MessageScanResponse)
async def scan_message(request: MessageScanRequest):
    """
    Analyze a message/text for social engineering indicators.

    Checks for urgency tactics, credential requests, fake prizes,
    and other common scam patterns.
    """
    try:
        result = analyze_message(request.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")