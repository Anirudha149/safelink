/**
 * API service for communicating with the SafeLink backend.
 */
import type {
  URLScanRequest,
  URLScanResponse,
  MessageScanRequest,
  MessageScanResponse,
  HealthResponse,
  ScanHistoryResponse,
} from '../types/api';

const API_BASE = '/api/v1';

/**
 * Generic fetch wrapper with error handling.
 */
async function fetchApi<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error ${response.status}`);
  }

  return response.json();
}

/**
 * Check if the backend is healthy.
 */
export async function checkHealth(): Promise<HealthResponse> {
  return fetchApi<HealthResponse>('/health');
}

/**
 * Scan a URL for risks.
 */
export async function scanUrl(url: string): Promise<URLScanResponse> {
  const request: URLScanRequest = { url };
  return fetchApi<URLScanResponse>('/scan/url', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

/**
 * Scan a message/text for social engineering indicators.
 */
export async function scanMessage(text: string): Promise<MessageScanResponse> {
  const request: MessageScanRequest = { text };
  return fetchApi<MessageScanResponse>('/scan/message', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

/**
 * Get scan history.
 */
export async function getHistory(limit?: number): Promise<ScanHistoryResponse[]> {
  const params = limit ? `?limit=${limit}` : '';
  return fetchApi<ScanHistoryResponse[]>(`/history${params}`);
}