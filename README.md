# FairLens — AI Bias Detection, Audit & Remediation Platform

> **Google Solution Challenge 2026 — PS-04 Unbiased AI Decision**  
> SDG 10 (Reduced Inequalities) + SDG 16 (Peace, Justice & Strong Institutions)

FairLens is a unified, web-based platform where any user (technical or not) uploads a dataset or model and gets back a full bias scan, fairness audit, plain-English Gemini-powered explanations, mitigation options, and compliance-ready PDF reports.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11
- Node 20+
- `gcloud` CLI + `firebase` CLI
- A Firebase project (free Spark plan)

### Backend
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Fill in GEMINI_API_KEY, FIREBASE_STORAGE_BUCKET, GCP_PROJECT_ID
# Place Firebase service-account JSON at ./secrets/service-account.json
uvicorn app.main:app --reload --port 8080
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
# Fill in VITE_FIREBASE_* from Firebase console
npm run dev
# → http://localhost:5173
```

### Firebase rules (first time)
```bash
firebase login
firebase use --add
firebase deploy --only firestore:rules,storage:rules
```

---

## 🏗️ Architecture

```
React SPA (Firebase Hosting)
    │  Firebase Auth + Firestore real-time
    ▼
FastAPI (Cloud Run) ──► Gemini 1.5 Pro API
    │                ──► Firebase Storage (GCS)
    ▼
Firestore (NoSQL)
```

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full deployment guide.

---

## 🎯 Key Features (MVP)

| Feature | Status |
|---------|--------|
| Firebase Auth (Google OAuth + email/password) | ✅ |
| Dataset upload + auto-sensitive attribute detection | ✅ |
| Proxy feature detection (Cramér's V + ANOVA) | ✅ |
| 4 fairness metrics (DP, EO, EqOdds, DI Ratio) | ✅ |
| Intersectional fairness matrix | ✅ |
| Gemini-powered plain-English explanations | ✅ |
| Pre-processing mitigation: Reweighing | ✅ |
| Post-processing mitigation: Equalized Odds PP | ✅ |
| EU AI Act PDF report | ✅ |
| NYC LL144 audit certificate | ✅ |
| LLM counterfactual bias audit | ✅ |

---

## 📁 Repository Structure

```
fairlens/
├── backend/          # FastAPI Python app
├── frontend/         # React + TypeScript SPA
├── infrastructure/   # Firebase rules, Cloud Build
├── docs/             # SRS, API docs, deployment guide
├── CHANGES_NEEDED.md # Post-build changes required
└── TASK_LIST.md      # Pending setup items (API keys, etc.)
```

---

## 📋 Demo Dataset

The `backend/demo_data/` folder contains:
- `adult_income.csv` — UCI Adult Income dataset (48K rows)
- `hiring_model.pkl` — Pre-trained sklearn LogisticRegression

Load it via: `python -m app.scripts.seed_demo`

---

## 🛡️ Tech Stack

- **Backend:** FastAPI · Python 3.11 · AIF360 · Fairlearn · SHAP · ReportLab
- **Frontend:** React 18 · TypeScript · Tailwind CSS · Recharts · D3
- **Google Cloud:** Gemini 1.5 Pro · Firebase Auth · Firestore · Firebase Storage · Cloud Run · Firebase Hosting

---

## 📄 License

MIT — See LICENSE for details.
