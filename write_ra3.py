lines = []
lines.append('def calculate_risk_level(score: int) -> RiskLevel:')
lines.append('    """Convert numeric score to risk level."""')
lines.append('    if score >= 80:')
lines.append('        return RiskLevel.CRITICAL')
lines.append('    elif score >= 60:')
lines.append('        return RiskLevel.HIGH')
lines.append('    elif score >= 40:')
lines.append('        return RiskLevel.MEDIUM')
lines.append('    elif score >= 20:')
lines.append('        return RiskLevel.LOW')
lines.append('    return RiskLevel.SAFE')
lines.append('')

with open('backend/app/services/risk_analyzer.py', 'a') as f:
    f.write('\n'.join(lines))
print('calculate_risk_level ok')
