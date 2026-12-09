# SafeLink — Personal Digital Safety Assistant

> A rule-based phishing and social engineering detector that explains *why* a link or message is risky — in plain English.

![SafeLink Demo](https://img.shields.io/badge/status-working-brightgreen)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688)
![React](https://img.shields.io/badge/React-18+-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4+-06B6D4)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎯 What It Does

SafeLink helps you assess suspicious URLs and messages before you click. Paste a link or message and get an instant risk assessment with **plain-language explanations** for every warning sign.

### URL Analysis (9 checks)
- IP address instead of domain name
- Suspicious TLDs (.tk, .ml, .xyz, .top, etc.)
- URL shorteners (bit.ly, tinyurl.com, etc.)
- Phishing keywords (login, verify, account, secure, etc.)
- Brand spoofing in subdomains (paypal.phishersite.com)
- Excessive subdomains
- @ symbol in URL (credential disguise)
- Overly long URLs
- HTTP vs HTTPS

### Message Analysis (8 patterns)
- False urgency ("URGENT", "act now", "limited time")
- Credential requests ("verify your account", "confirm identity")
- Click directives ("click here", "tap this link")
- Account threats ("suspended", "locked", "restricted")
- Fake prizes ("congratulations", "you won", "lottery")
- Crypto/financial scams
- Government impersonation (IRS, tax refund)
- Fake delivery notifications

---

## 🖥️ Screenshots

### URL Scan Result
```
https://paypal.phishersite.xyz/login
Risk Level: HIGH (70/100)

Risk Factors:
• Suspicious TLD: .xyz commonly used for phishing
• Suspicious Keywords: login, paypal
• Brand Spoofing: paypal in subdomain
• Insecure HTTP connection

Summary: This URL shows strong signs of being malicious. 
Avoid clicking and do not enter any personal information.
```

### Message Scan Result
```
"URGENT: Your account suspended! Click here to verify!"
Risk Level: MEDIUM (45/100)

Risk Factors:
• Creates false urgency: "URGENT"
• Directs to click a link: "Click here"
• Threatens account action: "suspended"

Summary: This message shows signs of social engineering.
Verify through official channels before acting.
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- **Git**

### Option 1: Run Locally (Development)

```bash
# 1. Clone the repo
git clone https://github.com/Anirudha149/safelink.git
cd safelink

# 2. Start Backend (Terminal 1)
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8001

# 3. Start Frontend (Terminal 2)
cd frontend
npm install
npm run dev
```

**Open:** http://localhost:5173

### Option 2: Run with Docker

```bash
docker-compose up --build
# Frontend: http://localhost:5173
# Backend API: http://localhost:8001
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/scan/url` | Scan a URL |
| `POST` | `/api/v1/scan/message` | Scan a message |
| `GET` | `/api/v1/history` | Get scan history |
| `GET` | `/api/v1/history/{id}` | Get specific scan |
| `GET` | `/api/v1/report/{id}` | Export report (text) |

### Example Request
```bash
# Scan URL
curl -X POST http://localhost:8001/api/v1/scan/url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://suspicious-site.xyz/login"}'

# Scan Message
curl -X POST http://localhost:8001/api/v1/scan/message \
  -H "Content-Type: application/json" \
  -d '{"text": "URGENT: Verify your account now!"}'
```

### Example Response
```json
{
  "url": "https://suspicious-site.xyz/login",
  "risk_level": "high",
  "risk_score": 70,
  "risk_factors": [
    {
      "name": "Suspicious Top-Level Domain",
      "description": "The domain uses '.xyz' which is commonly associated with spam and phishing sites.",
      "severity": "medium"
    },
    {
      "name": "Brand Name in Subdomain",
      "description": "The URL appears to use 'paypal' in a subdomain rather than the actual domain.",
      "severity": "high"
    }
  ],
  "summary": "This URL shows strong signs of being malicious. Avoid clicking and do not enter any personal information.",
  "scanned_at": "2024-01-15T10:30:00Z"
}
```

---

## 🏗️ Project Structure

```
safelink/
├── backend/                    # FastAPI + Python
│   ├── app/
│   │   ├── core/              # Config, DB setup
│   │   ├── models/            # SQLAlchemy + Pydantic models
│   │   ├── api/               # FastAPI routes
│   │   ├── services/          # Risk analyzer + repository
│   │   └── main.py            # Entry point
│   ├── .env                   # DATABASE_URL=sqlite:///./safelink.db
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile
│
├── frontend/                   # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/        # ScanForm, RiskBadge, RiskFactors, History
│   │   ├── types/             # TypeScript interfaces
│   │   ├── services/          # API wrapper
│   │   └── App.tsx            # Main layout
│   ├── vite.config.ts         # Dev server + proxy config
│   ├── tailwind.config.js     # Tailwind CSS config
│   └── package.json
│
├── docker-compose.yml         # Multi-container orchestration
├── Dockerfile                 # Multi-stage build
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend** | FastAPI (Python 3.11) | High-performance async API |
| **ORM** | SQLAlchemy 2.0 | Database abstraction |
| **Database** | SQLite (dev) / PostgreSQL (prod) | Persistent storage |
| **Validation** | Pydantic v2 | Request/response validation |
| **Frontend** | React 18 + TypeScript | Type-safe UI |
| **Build Tool** | Vite 5 | Fast dev server + build |
| **Styling** | Tailwind CSS 3.4 | Utility-first CSS |
| **Container** | Docker | Multi-stage production build |

---

## ⚙️ Configuration

### Environment Variables (`backend/.env`)
```env
# Database
DATABASE_URL=sqlite:///./safelink.db
# For production:
# DATABASE_URL=postgresql://user:pass@localhost:5432/safelink

# CORS (adjust for production)
CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173"]
```

### Frontend Proxy (Development)
The Vite dev server proxies `/api/*` to `http://localhost:8001` automatically.

---

## 🔒 Security Notes

- **No external requests** — SafeLink only analyzes URL structure and message text; it never visits the link
- **No user data stored** — Scans are anonymous; history is local to your instance
- **Rule-based only** — No ML/black-box AI; every finding has a transparent explanation
- **Not a guarantee** — Risk indicators only; always verify independently

---

## 📦 Deployment

### Docker (Recommended)
```bash
docker-compose up -d --build
```

### Manual Production
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm run build
# Serve dist/ with nginx or any static file server
```

### Docker Image
```bash
docker build -t safelink .
docker run -p 8000:8000 safelink
```

---

## 🧪 Testing

```bash
# Backend
cd backend
pip install pytest pytest-asyncio
pytest

# Frontend
cd frontend
npm run lint
npm run typecheck
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **OWASP** for phishing awareness resources
- **FastAPI** team for the excellent framework
- **Tailwind CSS** for the utility-first styling
- **React** team for the component model

---

## 📞 Contact

**Anirudha** — [GitHub](https://github.com/Anirudha149)

Project Link: [https://github.com/Anirudha149/safelink](https://github.com/Anirudha149/safelink)

---

⭐ **Star this repo if you found it useful!**