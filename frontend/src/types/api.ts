/**
 * TypeScript types matching the backend API schemas.
 * Keep these in sync with backend/app/models/schemas.py
 */

export type RiskLevel = 'safe' | 'low' | 'medium' | 'high' | 'critical';

export type ScanType = 'url' | 'message';

export interface RiskFactor {
  name: string;
  description: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
}

export interface URLScanRequest {
  url: string;
}

export interface URLScanResponse {
  url: string;
  risk_level: RiskLevel;
  risk_score: number;
  risk_factors: RiskFactor[];
  summary: string;
  scanned_at: string;
}

export interface MessageScanRequest {
  text: string;
}

export interface MessageScanResponse {
  risk_level: RiskLevel;
  risk_score: number;
  risk_factors: RiskFactor[];
  summary: string;
  scanned_at: string;
}

export interface ScanHistoryResponse {
  id: number;
  scan_type: ScanType;
  input_value: string;
  risk_level: RiskLevel;
  risk_score: number;
  summary?: string;
  created_at: string;
}

export interface HealthResponse {
  status: string;
  version: string;
}