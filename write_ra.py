import os
os.makedirs('backend/app/services', exist_ok=True)

lines = []
lines.append('"""Rule-based risk analyzer for URLs and messages."""')
lines.append('import re')
lines.append('from datetime import datetime')
lines.append('from urllib.parse import urlparse')
lines.append('from typing import List')
lines.append('')
lines.append('from app.models.schemas import RiskLevel, RiskFactor, URLScanResponse, MessageScanResponse')
lines.append('')

with open('backend/app/services/risk_analyzer.py', 'w') as f:
    f.write('\n'.join(lines))
print('header ok')
