/**
 * Main scan form component - handles both URL and message scanning.
 */
import { useState } from 'react';
import { scanUrl, scanMessage } from '../services/api';
import type { URLScanResponse, MessageScanResponse, RiskLevel } from '../types/api';
import { RiskBadge } from './RiskBadge';
import { RiskFactors } from './RiskFactors';

type ScanMode = 'url' | 'message';
type ScanResult = URLScanResponse | MessageScanResponse | null;

interface ScanFormProps {
  onResult?: (result: ScanResult) => void;
}

export function ScanForm({ onResult }: ScanFormProps) {
  const [mode, setMode] = useState<ScanMode>('url');
  const [input, setInput] = useState('');
  const [result, setResult] = useState<ScanResult>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      let scanResult: ScanResult;
      if (mode === 'url') {
        scanResult = await scanUrl(input);
      } else {
        scanResult = await scanMessage(input);
      }
      setResult(scanResult);
      onResult?.(scanResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (level: RiskLevel) => {
    switch (level) {
      case 'safe': return 'text-green-600 bg-green-50 border-green-200';
      case 'low': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'medium': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'high': return 'text-red-600 bg-red-50 border-red-200';
      case 'critical': return 'text-red-800 bg-red-100 border-red-300';
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Mode Selector */}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => { setMode('url'); setResult(null); setError(null); }}
          className={`flex-1 px-4 py-2 rounded-lg font-medium transition-colors ${
            mode === 'url'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          🔗 Scan URL
        </button>
        <button
          type="button"
          onClick={() => { setMode('message'); setResult(null); setError(null); }}
          className={`flex-1 px-4 py-2 rounded-lg font-medium transition-colors ${
            mode === 'message'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          💬 Scan Message
        </button>
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {mode === 'url' ? (
          <div>
            <label htmlFor="url-input" className="block text-sm font-medium text-gray-700 mb-1">
              Enter URL to scan
            </label>
            <input
              id="url-input"
              type="url"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="https://example.com"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
              required
              disabled={loading}
            />
            <p className="text-xs text-gray-500 mt-1">
              We analyze the URL structure for phishing indicators. We do NOT visit the link.
            </p>
          </div>
        ) : (
          <div>
            <label htmlFor="message-input" className="block text-sm font-medium text-gray-700 mb-1">
              Paste message or text to analyze
            </label>
            <textarea
              id="message-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Paste suspicious email, SMS, or message here..."
              rows={5}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none resize-y"
              required
              disabled={loading}
            />
            <p className="text-xs text-gray-500 mt-1">
              We check for social engineering tactics like urgency, fake prizes, credential requests, etc.
            </p>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
            Error: {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="w-full px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Analyzing...' : mode === 'url' ? 'Scan URL' : 'Analyze Message'}
        </button>
      </form>

      {/* Results */}
      {result && (
        <div
          className={`rounded-xl p-6 border ${getRiskColor(result.risk_level)} animate-fade-in`}
        >
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Assessment Result</h2>
            <RiskBadge level={result.risk_level} size="lg" />
          </div>

          <div className="mb-4">
            <p className="text-gray-700">{result.summary}</p>
          </div>

          <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
            <div>
              <span className="text-gray-500">Risk Score:</span>
              <span className="font-mono font-bold text-lg ml-2">{result.risk_score}/100</span>
            </div>
            <div>
              <span className="text-gray-500">Scanned:</span>
              <span className="font-mono ml-2">{new Date(result.scanned_at).toLocaleString()}</span>
            </div>
          </div>

          <RiskFactors factors={result.risk_factors} />
        </div>
      )}

      {/* Disclaimer */}
      <div className="text-center text-xs text-gray-500 border-t pt-4">
        <p>⚠️ This tool provides risk indicators only, not a guarantee of safety.</p>
        <p>Always verify independently before clicking links or sharing information.</p>
      </div>
    </div>
  );
}