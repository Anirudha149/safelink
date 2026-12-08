import os
os.makedirs('backend/app/services', exist_ok=True)

with open('backend/app/services/risk_analyzer.py', 'w') as f:
    f.write('"""Rule-based risk analyzer for URLs and messages."""')
print("Done")
