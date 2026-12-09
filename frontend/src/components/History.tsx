/**
 * Scan History component - displays past scans.
 */
import { useEffect, useState } from 'react';
import { getHistory } from '../services/api';
import type { ScanHistoryResponse } from '../types/api';
import { RiskBadge } from './RiskBadge';

export function History() {
  const [history, setHistory] = useState<ScanHistoryResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const data = await getHistory(20);
      setHistory(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load history');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString();
  };

  if (loading) {
    return (
      <div className="mt-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Scan History</h2>
        <div className="text-center py-8 text-gray-500">
          <p>Loading history...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="mt-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Scan History</h2>
        <div className="text-center py-8">
          <p className="text-red-600">{error}</p>
          <button
            onClick={loadHistory}
            className="mt-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="mt-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Scan History</h2>
        <div className="bg-gray-50 rounded-xl p-8 text-center">
          <p className="text-gray-500">No scans yet. Start scanning above to see history here!</p>
        </div>
      </div>
    );
  }

  return (
    <div className="mt-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-4">Scan History</h2>

      <div className="space-y-3">
        {history.map((scan) => (
          <div
            key={scan.id}
            className="border rounded-lg p-4 hover:shadow-sm transition-shadow bg-white"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-xs text-gray-500 font-mono bg-gray-100 px-2 py-0.5 rounded">
                    #{scan.id}
                  </span>
                  <RiskBadge level={scan.risk_level} size="sm" />
                  <span className="text-xs text-gray-500">
                    {scan.scan_type.toUpperCase()}
                  </span>
                </div>
                <p className="text-sm text-gray-700 mb-1 break-all">
                  {scan.scan_type === 'url' ? scan.input_value : scan.input_value.substring(0, 100) + (scan.input_value.length > 100 ? '...' : '')}
                </p>
                {scan.summary && (
                  <p className="text-xs text-gray-500">{scan.summary}</p>
                )}
                <div className="mt-2">
                  <button
                    onClick={() => window.open(`/api/report/${scan.id}`, '_blank')}
                    className="text-sm text-blue-600 underline hover:text-blue-800"
                  >
                    Export Report
                  </button>
                </div>
              </div>
              <span className="text-xs text-gray-400">
                {formatDate(scan.created_at)}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}