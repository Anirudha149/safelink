"""
Data models for SafeLink API.
These define the shape of requests and responses.
"""
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional
from enum import Enum


class RiskLevel(str, Enum):
    """Risk assessment levels."""
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScanType(str, Enum):
    """Type of scan performed."""
    URL = "url"
    MESSAGE = "message"


class RiskFactor(BaseModel):
    """A single risk factor found during analysis."""
    name: str = Field(..., description="Name of the risk factor")
    description: str = Field(..., description="Plain-language explanation")
    severity: str = Field(..., description="Severity: low, medium, high, critical")


class URLScanRequest(BaseModel):
    """Request model for URL scanning."""
    url: HttpUrl = Field(..., description="The URL to analyze")
    # In the future we could add: deep_scan, follow_redirects, etc.


class URLScanResponse(BaseModel):
    """Response model for URL scan results."""
    url: str
    risk_level: RiskLevel
    risk_score: int = Field(..., ge=0, le=100, description="Risk score 0-100")
    risk_factors: List[RiskFactor] = Field(default_factory=list)
    summary: str = Field(..., description="Plain-language summary")
    scanned_at: str = Field(..., description="ISO timestamp of scan")


class MessageScanRequest(BaseModel):
    """Request model for message/text scanning."""
    text: str = Field(..., min_length=1, max_length=5000, description="Message text to analyze")


class MessageScanResponse(BaseModel):
    """Response model for message scan results."""
    risk_level: RiskLevel
    risk_score: int = Field(..., ge=0, le=100)
    risk_factors: List[RiskFactor] = Field(default_factory=list)
    summary: str
    scanned_at: str


class ScanHistoryResponse(BaseModel):
    """Response model for scan history items."""
    id: int
    scan_type: ScanType
    input_value: str
    risk_level: RiskLevel
    risk_score: int
    summary: Optional[str] = None
    created_at: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str = "0.1.0"