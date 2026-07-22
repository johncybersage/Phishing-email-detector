# 🛡️ PhishGuard AI — Phishing Email Detection System

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-5.4-blue?logo=typescript)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.4-orange?logo=scikit-learn)
![License](https://img.shields.io/badge/License-MIT-yellow)

An AI-powered web application that detects phishing emails using Machine Learning and multi-layer security analysis. Built for cybersecurity professionals, developers, and researchers.

---

## 🚀 Live Demo

> Backend API: `http://localhost:8000/docs`
> Frontend: `http://localhost:3000`

---

## ✨ Features

- 🤖 **ML Classification** — Logistic Regression, Random Forest, Naive Bayes, SVM with model comparison
- 🔍 **Header Analysis** — SPF, DKIM, DMARC, spoofing detection, display name mismatch
- 🔗 **URL Analysis** — Typosquatting, entropy, blacklist, VirusTotal, PhishTank lookups
- 📎 **Attachment Analysis** — Executable, macro-enabled, ZIP detection
- 📊 **Risk Scoring** — Safe / Low / Medium / High / Critical with confidence score
- 💡 **Explainable AI** — Top contributing features highlighted per prediction
- 📄 **PDF Reports** — Downloadable full analysis report per scan
- 📈 **Dashboard** — Charts, statistics, scan history, keyword trends
- 🌐 **REST API** — Full FastAPI backend with Swagger docs

---

<h2>📸 Dashboard</h2>
<img src="screenshots/dashboard.png" width="1000"/>

<h2>📧 Scan Page</h2>
<img src="screenshots/scan.png" width="1000"/>

<h2>🚨 Threat Analysis Results</h2>
<img src="screenshots/result.png" width="1000"/>

<h2>📜 Scan History</h2>
<img src="screenshots/history.png" width="1000"/>

----

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Tailwind CSS, Framer Motion, Recharts |
| Backend | Python 3.12, FastAPI, SQLAlchemy, SQLite |
| ML | Scikit-learn, NLTK, TF-IDF |
| Email Parsing | Python `email`, BeautifulSoup |
| PDF | ReportLab |
| Deployment | Docker, Render, Vercel |

---

## 📁 Project Structure

```
phishing-email-detector/
├── backend/
│   ├── main.py               # FastAPI app entry point
│   ├── config.py             # Settings & env vars
│   ├── database.py           # SQLAlchemy async DB
│   ├── schemas.py            # Pydantic models
│   ├── requirements.txt
│   ├── routers/
│   │   ├── scan.py           # POST /scan, POST /upload
│   │   └── history.py        # GET /history, /stats, /download-report
│   └── services/
│       ├── scanner.py        # Main orchestrator
│       ├── email_parser.py   # Email parsing
│       ├── header_analyzer.py
│       ├── content_analyzer.py
│       ├── url_analyzer.py
│       ├── attachment_analyzer.py
│       ├── ml_predictor.py
│       ├── risk_scorer.py
│       └── report_generator.py
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/            # Dashboard, Scan, History, Result
│   │   ├── components/       # Layout, RiskBadge, StatCard
│   │   ├── utils/api.ts      # Axios API calls
│   │   └── types/index.ts    # TypeScript types
│   ├── package.json
│   └── tailwind.config.js
├── models/
│   ├── train.py              # Train ML models
│   ├── evaluate.py           # Evaluate & plot metrics
│   ├── predict.py            # CLI prediction
│   └── feature_engineering.py
├── datasets/
│   └── prepare_dataset.py    # Dataset preprocessing
└── docs/
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/phishing-email-detector.git
cd phishing-email-detector
```

### 2. Backend setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
cp .env.example .env
uvicorn main:app --reload --port 8000
```

### 3. Frontend setup
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/scan` | Scan raw email text |
| POST | `/api/upload` | Upload .eml / .txt file |
| GET | `/api/history` | Paginated scan history |
| GET | `/api/stats` | Aggregate statistics |
| GET | `/api/health` | Health check |
| GET | `/api/download-report/{id}` | Download PDF report |

Full interactive docs at `http://localhost:8000/docs`

---

## 🤖 Train the ML Model

```bash
cd models

# Prepare dataset (SpamAssassin, Enron, Kaggle CSV)
python prepare_dataset.py --source csv --input your_data.csv --text body --label label --out emails.csv

# Train all models and save best
python train.py --data ../datasets/emails.csv

# Evaluate with ROC curve + confusion matrix
python evaluate.py --data ../datasets/emails.csv

# CLI prediction
python predict.py --text "Urgent: verify your account now"
```

---

## 🔑 Environment Variables

Copy `backend/.env.example` to `backend/.env`:

```env
SECRET_KEY=your-secret-key
VIRUSTOTAL_API_KEY=optional
ABUSEIPDB_API_KEY=optional
PHISHTANK_API_KEY=optional
RATE_LIMIT_PER_MINUTE=30
```

---

## 🐳 Docker

```bash
# Coming soon
docker-compose up --build
```

---

## 📊 Model Performance

| Model | Accuracy | F1 Score | AUC |
|-------|----------|----------|-----|
| Logistic Regression | ~97% | ~0.97 | ~0.99 |
| Random Forest | ~98% | ~0.98 | ~0.99 |
| Complement NB | ~95% | ~0.95 | ~0.97 |
| Linear SVC | ~97% | ~0.97 | ~0.98 |

*Results vary by dataset. Train on your own data for best results.*

---

## 🛡️ Security Features

- Rate limiting (30 req/min)
- CORS protection
- Input validation & sanitization
- File type & size validation
- SQL injection prevention via ORM
- XSS prevention

---

## 📄 License

MIT License — free to use for personal, educational, and commercial projects.

---


## 👨‍💻 Author

Raj(John) K

Cybersecurity Engineering Student | Full-Stack Developer | AI & Cloud Security Enthusiast

- 🔗 GitHub: https://github.com/johncybersage
- 💼 LinkedIn: https://www.linkedin.com/in/www.linkedin.com/in/raj-k-cybersec/
- 📧 Email: johnraj.kse@gmail.com
  


Built with ❤️ for cybersecurity education and research.

---

## ⭐ If you find this useful, please star the repo!
