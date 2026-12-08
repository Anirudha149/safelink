"""
SQLAlchemy database models for scan history.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum
from app.core.database import Base
import enum


class RiskLevelEnum(str, enum.Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScanTypeEnum(str, enum.Enum):
    URL = "url"
    MESSAGE = "message"


class ScanHistory(Base):
    """Model for storing scan history."""
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    scan_type = Column(SQLEnum(ScanTypeEnum), nullable=False, index=True)
    input_value = Column(Text, nullable=False)  # URL or message text
    risk_level = Column(SQLEnum(RiskLevelEnum), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False)
    risk_factors = Column(Text, nullable=True)  # JSON string of risk factors
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<ScanHistory(id={self.id}, type={self.scan_type}, risk={self.risk_level})>"