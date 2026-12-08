/**
 * Risk level badge component - shows color-coded risk level.
 */
import type { RiskLevel } from '../types/api';

interface RiskBadgeProps {
  level: RiskLevel;
  size?: 'sm' | 'md' | 'lg';
}

const riskLevelConfig: Record<RiskLevel, { label: string; color: string; bgColor: string }> = {
  safe: { label: 'Safe', color: 'text-green-800', bgColor: 'bg-green-100' },
  low: { label: 'Low Risk', color: 'text-yellow-800', bgColor: 'bg-yellow-100' },
  medium: { label: 'Medium Risk', color: 'text-orange-800', bgColor: 'bg-orange-100' },
  high: { label: 'High Risk', color: 'text-red-800', bgColor: 'bg-red-100' },
  critical: { label: 'Critical Risk', color: 'text-red-900', bgColor: 'bg-red-200' },
};

const sizeConfig = {
  sm: 'px-2 py-0.5 text-xs',
  md: 'px-3 py-1 text-sm',
  lg: 'px-4 py-2 text-base',
};

export function RiskBadge({ level, size = 'md' }: RiskBadgeProps) {
  const config = riskLevelConfig[level];
  const sizeClass = sizeConfig[size];

  return (
    <span className={`inline-flex items-center font-medium rounded-full ${config.bgColor} ${config.color} ${sizeClass}`}>
      {config.label}
    </span>
  );
}