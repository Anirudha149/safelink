/**
 * Risk factors list component - displays each risk factor with its explanation.
 */
import type { RiskFactor } from '../types/api';

interface RiskFactorsProps {
  factors: RiskFactor[];
}

const severityConfig: Record<RiskFactor['severity'], { color: string; icon: string }> = {
  low: { color: 'text-yellow-700', icon: '⚠️' },
  medium: { color: 'text-orange-700', icon: '⚠️' },
  high: { color: 'text-red-700', icon: '🔴' },
  critical: { color: 'text-red-900', icon: '🚨' },
};

export function RiskFactors({ factors }: RiskFactorsProps) {
  if (factors.length === 0) {
    return (
      <div className="text-center py-6 text-gray-500">
        <p>✅ No risk factors detected</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <h3 className="font-semibold text-gray-800">Risk Factors Found:</h3>
      <ul className="space-y-3">
        {factors.map((factor, index) => {
          const config = severityConfig[factor.severity];
          return (
            <li key={index} className="bg-gray-50 rounded-lg p-4 border-l-4 border-gray-200">
              <div className="flex items-start gap-3">
                <span className="text-lg">{config.icon}</span>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-900">{factor.name}</span>
                    <span className={`text-xs font-medium px-2 py-0.5 rounded ${config.color} bg-opacity-10`}>
                      {factor.severity.toUpperCase()}
                    </span>
                  </div>
                  <p className="mt-1 text-gray-700 text-sm">{factor.description}</p>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}