# FairLens — Software Requirements Specification (SRS) & Build Guide

**Project:** FairLens — AI Bias Detection, Audit & Remediation Platform
**Challenge:** Google Solution Challenge 2026 — PS-04 Unbiased AI Decision
**SDG Alignment:** SDG 10 (Reduced Inequalities) + SDG 16 (Peace, Justice & Strong Institutions)
**Document Version:** 1.0 — Build-Ready Prototype Specification
**Target:** Any coding agent (Claude Code, Cursor, Copilot, etc.) should be able to scaffold the entire codebase from this single document.
**Language:** Python (backend) + React + TypeScript (frontend)
**Timeline:** 6-week MVP sprint to a demo-ready prototype

---

## Table of Contents

1. [Executive Summary & Problem Statement](#1-executive-summary--problem-statement)
2. [MVP Scope vs Post-MVP — Read This First](#2-mvp-scope-vs-post-mvp--read-this-first)
3. [System Architecture](#3-system-architecture)
4. [Technology Stack (Locked)](#4-technology-stack-locked)
5. [Repository Structure (Canonical)](#5-repository-structure-canonical)
6. [Backend Specification — File by File](#6-backend-specification--file-by-file)
7. [Frontend Specification — File by File](#7-frontend-specification--file-by-file)
8. [Data Models — Firestore & Pydantic](#8-data-models--firestore--pydantic)
9. [REST API Specification](#9-rest-api-specification)
10. [Core Algorithms — Implementation Notes](#10-core-algorithms--implementation-notes)
11. [Gemini Prompt Templates](#11-gemini-prompt-templates)
12. [User Flows & Screens](#12-user-flows--screens)
13. [Non-Functional Requirements](#13-non-functional-requirements)
14. [Security, Auth & Data Handling](#14-security-auth--data-handling)
15. [Local Dev Setup](#15-local-dev-setup)
16. [Deployment Guide — GCP / Firebase](#16-deployment-guide--gcp--firebase)
17. [6-Week Build Plan with File-Level Tasks](#17-6-week-build-plan-with-file-level-tasks)
18. [Demo Script (for judges)](#18-demo-script-for-judges)
19. [Glossary](#19-glossary)

---

## 1. Executive Summary & Problem Statement

### 1.1 The Problem

AI systems now decide who gets hired, who gets a loan, who gets flagged in a cancer scan, and who gets parole. These systems are trained on historical data that encodes historical discrimination, and they apply that discrimination at industrial scale — invisibly.

Existing bias-audit tools fail the 85% of organizations that need them:

- **IBM AIF360** — Python-only library, requires ML expertise.
- **Microsoft Fairlearn** — Azure-coupled, Python-only.
- **Fiddler AI / Truera** — $50K–$200K/year enterprise tools.
- **Google What-If Tool** — Narrow TF visualization utility.
- **Aequitas** — Metrics only, no mitigation, no explanation, no compliance.

Meanwhile, the **EU AI Act** (€35M or 7% turnover penalties), **Colorado AI Act**, **Texas AI Act**, and **NYC Local Law 144** ($1,500/day fines) all require organizations to audit their AI for bias — now, not later.

### 1.2 The Solution — FairLens

A unified, web-based platform where any user (technical or not) uploads a dataset or model and gets back:

1. **Bias scan** — representation gaps, label bias, proxy features
2. **Fairness audit** — 7 fairness metrics + intersectional analysis
3. **Gemini-powered plain-English explanation** of every finding
4. **Mitigation** — pre/in/post-processing algorithms with accuracy-fairness tradeoff
5. **Compliance report** — auto-generated PDF for EU AI Act / NYC LL144 / EEOC
6. **Continuous monitoring** — drift detection on deployed models

### 1.3 Core USPs (what makes us win)

| # | USP | Why it matters |
|---|-----|----------------|
| 1 | Gemini-powered plain-English explanations | No competitor has this. Unlocks non-technical users. |
| 2 | Automated proxy feature detection (Cramér's V + ANOVA) | Zip code → race, salary history → gender. Invisible to every other tool. |
| 3 | End-to-end single workflow (upload → report) | Competitors force users to chain 3–5 tools. |
| 4 | Multi-regulation compliance auto-generation | EU AI Act + NYC LL144 + EEOC in one click. |
| 5 | LLM bias auditing via counterfactual prompting | Unique to FairLens. |
| 6 | Intersectional bias analysis by default | Race × gender × age, not just race alone. |

### 1.4 Target Actors

- **HR Director** — wants NYC LL144 compliance certificate in 5 minutes.
- **Hospital CIO** — wants to know if diagnostic AI underperforms on minorities.
- **Fintech ML Engineer** — wants proxy features identified before deploying credit scoring.
- **NGO Program Manager** — wants plain-English audit of volunteer-matching AI.
- **Legal/Compliance Officer** — wants EU AI Act submission-ready PDF.
- **Data Scientist** — wants Pareto frontier of fairness-accuracy tradeoffs.

---

## 2. MVP Scope vs Post-MVP — Read This First

> **Critical for rapid prototyping.** The full spec is a 6-month product. The 6-week hackathon MVP must cut ruthlessly. Below is the exact cut.

### 2.1 ✅ MVP — Must Ship in 6 Weeks

These are the features that deliver the demo arc "upload hiring CSV → find zip_code is a proxy for race → Gemini explains → mitigate → download EU AI Act certificate." Every item below is **required** for the demo.

| Feature | Module | Priority |
|---|---|---|
| Firebase Auth (Google OAuth + email/password) | Auth | P0 |
| Create/list/delete projects | Projects | P0 |
| Upload CSV/JSON dataset (≤50MB for demo) | Dataset | P0 |
| Auto-detect sensitive attributes (lexicon + Gemini) | Dataset | P0 |
| Representation analysis (value counts, % per group) | Dataset | P0 |
| **Proxy feature detection (Cramér's V + ANOVA)** | Dataset | P0 — flagship |
| Label bias / disparate impact on raw data | Dataset | P0 |
| Upload trained model (sklearn `.pkl`) + test set | Model Audit | P0 |
| Compute 4 core fairness metrics: DP, EO, EqOdds, DI Ratio | Model Audit | P0 |
| Intersectional fairness matrix (gender × race) | Model Audit | P0 |
| SHAP feature importance (global + per-group) | Model Audit | P1 |
| **Gemini explanation for every finding** | Cross-cutting | P0 — flagship |
| One pre-processing mitigation: **Reweighing** | Mitigation | P0 |
| One post-processing mitigation: **Equalized Odds PP** | Mitigation | P0 |
| Before/after metrics comparison | Mitigation | P0 |
| **EU AI Act PDF report generation** | Reports | P0 |
| **NYC LL144 audit certificate generation** | Reports | P0 |
| LLM counterfactual audit — 1 built-in "hiring" template | LLM Audit | P1 |

### 2.2 🔜 Post-MVP — Explicitly Out of Scope for Demo

- In-processing mitigation (Adversarial Debiasing, Exponentiated Gradient) — AIF360/Fairlearn wrappers take 2+ days each, skip.
- Learning Fair Representations (LFR) — research-grade, skip for MVP.
- Counterfactual Fairness, Individual Fairness metrics — P2.
- Continuous monitoring + drift alerts (PSI, Jensen-Shannon) — **entire Module 6 is Post-MVP**. Stub the UI only.
- Custom LLM prompt template upload — ship only the 3 built-ins.
- Multi-user organizations, RBAC, SSO — single-user only for MVP.
- ONNX/PyTorch model support — sklearn only for MVP.
- Parquet/Excel file support — CSV only for MVP.
- Cloud SQL — Firestore handles everything for MVP.
- BigQuery — monitoring is Post-MVP, so BigQuery not needed.
- Google Cloud Tasks — use FastAPI `BackgroundTasks` or simple async for MVP. Cloud Tasks only if jobs exceed Cloud Run's 60-min timeout (they won't for demo-sized datasets).
- Microservices — **ship as a single FastAPI monolith on one Cloud Run service**. Microservices split is Post-MVP.

### 2.3 Demo Dataset — Pre-load This

Pre-seed the demo account with the **UCI Adult Income dataset** (48K rows, has gender + race + income-label = textbook hiring-like bias) and a **pre-trained scikit-learn LogisticRegression model** on it. The demo then has zero upload friction — click "Load Demo Project" → instant bias found → Gemini narrates → mitigate → download PDF. Ship a `demo_data/` folder with these artifacts.

---

## 3. System Architecture

### 3.1 High-Level Diagram (text form)

```
┌─────────────────────────────────────────────────────────────────┐
│                      CLIENT (Browser)                            │
│  React 18 + TypeScript + Tailwind + Recharts + Firebase JS SDK  │
│                Hosted on: Firebase Hosting                       │
└───────────────┬─────────────────────────────┬───────────────────┘
                │ Firebase Auth (ID token)    │ Firestore SDK
                │                             │ (real-time listeners)
                ▼                             ▼
┌─────────────────────────────┐   ┌─────────────────────────────┐
│  FastAPI Backend            │   │  Firestore (NoSQL)          │
│  Python 3.11                │   │  - users/                   │
│  Hosted on: Cloud Run       │◄──┤  - projects/                │
│  - Verifies Firebase JWT    │   │  - audits/                  │
│  - Calls Gemini API         │   │  - reports/                 │
│  - Runs AIF360 / Fairlearn  │   │  Real-time listeners drive  │
│  - Generates PDFs           │   │  UI progress updates        │
└─────┬──────────┬───────┬────┘   └─────────────────────────────┘
      │          │       │
      ▼          ▼       ▼
  ┌────────┐ ┌──────┐ ┌──────────────┐
  │ Gemini │ │ GCS  │ │ Firebase     │
  │ 1.5 Pro│ │Bucket│ │ Storage      │
  │ API    │ │(data)│ │ (PDFs, pkls) │
  └────────┘ └──────┘ └──────────────┘
```

### 3.2 Request lifecycle (example: dataset scan)

1. User drags CSV into React dropzone.
2. Frontend gets Firebase ID token, requests `POST /api/v1/datasets/upload` with multipart form.
3. FastAPI verifies token with Firebase Admin SDK, streams file to Firebase Storage.
4. Creates Firestore doc `datasets/{datasetId}` with `status: "uploaded"`.
5. Frontend calls `POST /api/v1/datasets/{id}/scan` — FastAPI returns `202 Accepted` immediately and launches `BackgroundTasks`.
6. Background task: loads CSV via pandas → runs sensitivity detection → runs proxy detection → calls Gemini for explanation → writes results back to Firestore.
7. Frontend is subscribed to Firestore `datasets/{id}` doc — UI updates live as `status` transitions `uploaded → scanning → scanned` and `results` field populates.
8. User sees heatmap, proxy cards, and Gemini narrative.

### 3.3 Why this shape (design decisions)

| Decision | Choice | Rationale |
|---|---|---|
| Monolith vs microservices | **Monolith** (single FastAPI app) | 6-week build. Refactor later. |
| Sync vs async compute | **FastAPI `BackgroundTasks`** | Scans finish in <60s on demo data. No queue needed. |
| DB | **Firestore only** | Real-time listeners give free "live progress UI". No Cloud SQL. |
| Auth | **Firebase Auth** | One-line Google OAuth. Admin SDK verifies JWT on backend. |
| File storage | **Firebase Storage** (GCS under the hood) | Same credentials as Firestore. Signed URLs for downloads. |
| LLM | **Gemini 1.5 Pro via Vertex AI or `google-generativeai` SDK** | Free tier, 1M-token context, Google alignment. |
| Deploy | **Cloud Run** (backend) + **Firebase Hosting** (frontend) | Both have generous free tiers, both scale to zero. |

---

## 4. Technology Stack (Locked)

### 4.1 Backend (Python 3.11)

```
# Runtime
python==3.11

# Web framework
fastapi==0.115.0
uvicorn[standard]==0.30.6
pydantic==2.9.0
pydantic-settings==2.5.2
python-multipart==0.0.9      # multipart/form-data for uploads

# Google Cloud
firebase-admin==6.5.0         # JWT verification, Firestore, Storage
google-generativeai==0.8.0    # Gemini API client
google-cloud-storage==2.18.0
google-cloud-firestore==2.19.0

# Data science
pandas==2.2.2
numpy==1.26.4
scipy==1.13.1
scikit-learn==1.5.1
statsmodels==0.14.2

# Fairness libraries
aif360==0.6.1                 # IBM AI Fairness 360
fairlearn==0.11.0             # Microsoft Fairlearn
shap==0.46.0                  # SHAP explainability

# Reporting
reportlab==4.2.0              # PDF generation
jinja2==3.1.4                 # HTML templates for reports
markdown==3.7                 # Markdown → HTML for model cards

# Testing
pytest==8.3.3
pytest-asyncio==0.24.0
httpx==0.27.2                 # Async HTTP client for tests
```

**Pin all versions.** AIF360 in particular is brittle across versions — lock.

### 4.2 Frontend (Node 20+)

```
# Core
react==18.3.1
react-dom==18.3.1
react-router-dom==6.26.0
typescript==5.5.0
vite==5.4.0

# Styling
tailwindcss==3.4.0
@headlessui/react==2.1.0
lucide-react==0.440.0         # Icons

# Charts
recharts==2.12.0
d3==7.9.0                     # Only for intersectional heatmap

# Firebase
firebase==10.13.0

# HTTP & state
axios==1.7.0
@tanstack/react-query==5.56.0
react-dropzone==14.2.0

# Forms
react-hook-form==7.53.0
zod==3.23.0
```

### 4.3 Google Services Used

| Service | Purpose | Free tier used? |
|---|---|---|
| Firebase Authentication | User auth (Google, email/password) | Yes — 10K auth/mo |
| Firestore | All project/audit data | Yes — 50K reads/day |
| Firebase Storage | Dataset, model, PDF files | Yes — 1 GB |
| Firebase Hosting | Frontend SPA deploy | Yes — 10 GB/mo |
| Firebase Cloud Messaging | (Post-MVP) drift alerts | — |
| Gemini 1.5 Pro API | Explanations, LLM audit | Yes — 60 req/min |
| Cloud Run | FastAPI backend | Yes — 2M req/mo |
| Secret Manager | API keys, service accounts | Yes — 6 secrets, 10K ops/mo |
| Cloud Build | CI/CD container builds | Yes — 120 min/day |

**Total MVP cost: ~$0.**

---

## 5. Repository Structure (Canonical)

> **Every agent working on this project uses this exact structure. Don't invent new folders.**

```
fairlens/
├── README.md                           # top-level project readme
├── .gitignore
├── .env.example                        # (root) shared env example
│
├── backend/                            # ─── Python FastAPI app ───
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   ├── pyproject.toml                  # ruff/black config only
│   ├── .env.example
│   ├── README.md
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI entrypoint
│   │   ├── config.py                   # Settings via pydantic-settings
│   │   ├── dependencies.py             # FastAPI Depends(): auth, firestore
│   │   │
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── security.py             # Firebase JWT verification
│   │   │   ├── firebase.py             # firebase_admin init (singleton)
│   │   │   ├── gemini.py               # Gemini client wrapper + retry
│   │   │   └── storage.py              # Firebase Storage upload/download
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py           # Combines all v1 routers
│   │   │       ├── health.py           # GET /health
│   │   │       ├── projects.py         # CRUD /projects
│   │   │       ├── datasets.py         # /datasets/upload, /scan
│   │   │       ├── audits.py           # /audits (model audit)
│   │   │       ├── mitigations.py      # /mitigations
│   │   │       ├── llm_audit.py        # /llm-audit
│   │   │       └── reports.py          # /reports (PDF gen)
│   │   │
│   │   ├── schemas/                    # Pydantic request/response models
│   │   │   ├── __init__.py
│   │   │   ├── common.py               # IDs, enums, error shapes
│   │   │   ├── project.py
│   │   │   ├── dataset.py
│   │   │   ├── audit.py
│   │   │   ├── mitigation.py
│   │   │   ├── llm_audit.py
│   │   │   └── report.py
│   │   │
│   │   ├── services/                   # Business logic — no HTTP in here
│   │   │   ├── __init__.py
│   │   │   ├── dataset_scanner.py      # Sensitivity + proxy + label bias
│   │   │   ├── model_auditor.py        # 4 fairness metrics + intersectional
│   │   │   ├── shap_explainer.py       # SHAP wrapper
│   │   │   ├── mitigator.py            # Reweighing + EqOdds PP
│   │   │   ├── llm_auditor.py          # Counterfactual prompting
│   │   │   ├── report_generator.py     # PDF via ReportLab + Jinja2
│   │   │   ├── explainer.py            # Gemini narrative generation
│   │   │   └── firestore_repo.py       # All Firestore reads/writes
│   │   │
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── file_parsing.py         # CSV/JSON loader with validation
│   │   │   ├── statistics.py           # Cramér's V, eta², chi-squared
│   │   │   ├── metrics.py              # Fairness metric formulas
│   │   │   ├── sensitive_lexicon.py    # Dict of sensitive col names, 12 langs
│   │   │   └── prompts.py              # Gemini prompt templates (f-strings)
│   │   │
│   │   └── templates/                  # Jinja2 templates for reports
│   │       ├── eu_ai_act.html
│   │       ├── nyc_ll144.html
│   │       ├── eeoc.html
│   │       └── model_card.md.j2
│   │
│   ├── demo_data/                      # Pre-seeded demo assets
│   │   ├── adult_income.csv            # UCI Adult dataset
│   │   ├── hiring_model.pkl            # Pre-trained sklearn model
│   │   └── README.md                   # How demo data was prepared
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_statistics.py
│       ├── test_dataset_scanner.py
│       ├── test_model_auditor.py
│       ├── test_mitigator.py
│       └── test_api_projects.py
│
├── frontend/                           # ─── React SPA ───
│   ├── Dockerfile                      # (optional — for containerized deploy)
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   ├── .env.example
│   ├── firebase.json                   # Firebase Hosting config
│   ├── .firebaserc
│   ├── README.md
│   │
│   ├── public/
│   │   └── favicon.ico
│   │
│   └── src/
│       ├── main.tsx                    # React entry
│       ├── App.tsx                     # Router + AuthProvider
│       ├── index.css                   # Tailwind @apply
│       ├── vite-env.d.ts
│       │
│       ├── config/
│       │   └── firebase.ts             # Firebase client init (reads env)
│       │
│       ├── lib/
│       │   ├── api.ts                  # Axios instance w/ auth interceptor
│       │   └── queryClient.ts          # react-query config
│       │
│       ├── contexts/
│       │   └── AuthContext.tsx
│       │
│       ├── hooks/
│       │   ├── useAuth.ts
│       │   ├── useProjects.ts
│       │   ├── useDataset.ts
│       │   ├── useAudit.ts
│       │   └── useFirestoreDoc.ts      # Generic real-time listener
│       │
│       ├── types/
│       │   └── index.ts                # All TS types (mirror Pydantic schemas)
│       │
│       ├── pages/
│       │   ├── LandingPage.tsx
│       │   ├── LoginPage.tsx
│       │   ├── DashboardPage.tsx
│       │   ├── ProjectsPage.tsx
│       │   ├── ProjectDetailPage.tsx
│       │   ├── NewAuditWizardPage.tsx  # Upload → scan wizard
│       │   ├── DatasetScanPage.tsx     # Proxy detection + sensitivity results
│       │   ├── ModelAuditPage.tsx      # Fairness metrics dashboard
│       │   ├── MitigationPage.tsx      # Before/after + download new model
│       │   ├── LLMAuditPage.tsx
│       │   ├── ReportsPage.tsx
│       │   └── MonitoringPage.tsx      # Post-MVP stub
│       │
│       └── components/
│           ├── ui/                     # Reusable atoms
│           │   ├── Button.tsx
│           │   ├── Card.tsx
│           │   ├── Badge.tsx
│           │   ├── Spinner.tsx
│           │   ├── Alert.tsx
│           │   ├── Modal.tsx
│           │   └── Table.tsx
│           │
│           ├── layout/
│           │   ├── Layout.tsx          # Outlet + nav + sidebar
│           │   ├── Navbar.tsx
│           │   └── Sidebar.tsx
│           │
│           ├── dataset/
│           │   ├── UploadDropzone.tsx
│           │   ├── SensitivityMap.tsx
│           │   ├── ProxyFeatureCard.tsx
│           │   ├── RepresentationTable.tsx
│           │   └── LabelBiasPanel.tsx
│           │
│           ├── audit/
│           │   ├── MetricsGrid.tsx     # 4 metric cards
│           │   ├── MetricCard.tsx
│           │   ├── GroupBarsChart.tsx  # Recharts horizontal bars
│           │   ├── IntersectionalHeatmap.tsx  # D3 heatmap
│           │   └── SHAPSummary.tsx
│           │
│           ├── mitigation/
│           │   ├── AlgorithmPicker.tsx
│           │   └── BeforeAfterCompare.tsx
│           │
│           ├── llm/
│           │   ├── TemplatePicker.tsx
│           │   └── BiasDifferentialChart.tsx
│           │
│           ├── reports/
│           │   ├── StandardSelector.tsx
│           │   ├── ReportPreview.tsx
│           │   └── ReportDownloadButton.tsx
│           │
│           └── gemini/
│               └── GeminiExplanation.tsx   # Used everywhere Gemini narrates
│
├── infrastructure/
│   ├── cloudbuild.yaml                 # CI/CD: test → build container → deploy
│   ├── firestore.rules                 # Security rules
│   ├── firestore.indexes.json
│   └── storage.rules                   # Firebase Storage rules
│
└── docs/
    ├── SRS.md                          # This document
    ├── API.md                          # Generated from FastAPI OpenAPI
    ├── DEPLOYMENT.md
    └── DEMO_SCRIPT.md
```

---


## 6. Backend Specification — File by File

> Every file listed below must exist in the repo with exactly the described responsibility. Do not merge responsibilities. Do not add files not listed without a written reason.

### 6.1 `backend/app/main.py` — FastAPI entrypoint

**Purpose:** Build the `FastAPI` app, wire middleware, include routers, start Firebase on boot.

**Must do:**
- Initialize Firebase Admin SDK via `core.firebase.init_firebase()` on startup.
- Mount CORS middleware allowing the frontend origin (`FRONTEND_ORIGIN` env var).
- Include `api.v1.router.api_router` under prefix `/api/v1`.
- Add an exception handler that converts Pydantic `ValidationError` → 422 and unhandled exceptions → 500 with a request ID.
- Expose OpenAPI JSON at `/openapi.json` (default).

**Skeleton:**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.core.firebase import init_firebase
from app.api.v1.router import api_router

app = FastAPI(title="FairLens API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.FRONTEND_ORIGIN],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def _startup(): init_firebase()

app.include_router(api_router, prefix="/api/v1")
```

### 6.2 `backend/app/config.py` — Settings

**Purpose:** Single source of truth for env vars. Use `pydantic-settings`.

**Fields:**
| Name | Type | Example | Notes |
|---|---|---|---|
| `ENV` | str | `"dev"` | dev / prod |
| `GCP_PROJECT_ID` | str | `"fairlens-dev"` | |
| `FIREBASE_STORAGE_BUCKET` | str | `"fairlens-dev.appspot.com"` | |
| `GEMINI_API_KEY` | str | `"AIza..."` | Used if going direct, not Vertex |
| `GEMINI_MODEL` | str | `"gemini-1.5-pro-latest"` | |
| `GOOGLE_APPLICATION_CREDENTIALS` | str | path to service account JSON | Only local dev; on Cloud Run use default creds. |
| `FRONTEND_ORIGIN` | str | `"http://localhost:5173"` or prod URL | CORS |
| `MAX_UPLOAD_MB` | int | `50` | MVP cap |

### 6.3 `backend/app/dependencies.py` — FastAPI Depends()

**Purpose:** Reusable `Depends()` providers.

**Must expose:**
- `get_current_user(authorization: str = Header(...))` → verifies Firebase ID token via `core.security.verify_token`, returns `{"uid": ..., "email": ...}`. Raises 401 on failure.
- `get_firestore()` → returns Firestore client (singleton).
- `get_storage()` → returns Firebase Storage bucket handle.
- `get_gemini()` → returns Gemini client wrapper (singleton).

### 6.4 `backend/app/core/firebase.py`

**Purpose:** Initialize `firebase_admin` exactly once; expose singletons for Firestore and Storage bucket.

**Functions:**
- `init_firebase() -> None` — idempotent init. On Cloud Run, uses default creds. Locally, uses `GOOGLE_APPLICATION_CREDENTIALS` JSON.
- `db() -> firestore.Client`
- `bucket() -> storage.Bucket`

### 6.5 `backend/app/core/security.py`

**Purpose:** Verify Firebase JWT tokens on incoming requests.

**Functions:**
- `verify_token(id_token: str) -> dict` — wraps `firebase_admin.auth.verify_id_token`. Returns decoded claims. Raises `HTTPException(401)` on invalid/expired tokens. Includes clock skew tolerance of 10s.

### 6.6 `backend/app/core/gemini.py`

**Purpose:** Thin wrapper around `google.generativeai` with retry, timeout, token-budget safety.

**Class `GeminiClient`:**
- `generate(prompt: str, *, max_output_tokens: int = 800, temperature: float = 0.3, model: str | None = None) -> str`
- Retries 2x on `ResourceExhausted` with exponential backoff.
- Truncates input prompt to 900K chars (safety under 1M token ceiling).
- Logs prompt hash + response length for cost tracking.

### 6.7 `backend/app/core/storage.py`

**Purpose:** Upload/download from Firebase Storage.

**Functions:**
- `upload_file(local_path: str, gcs_path: str, content_type: str) -> str` — returns gs:// URI.
- `download_to_tmpfile(gcs_path: str) -> pathlib.Path`
- `signed_url(gcs_path: str, expires_in_minutes: int = 15) -> str` — for frontend PDF download.

### 6.8 `backend/app/api/v1/router.py`

Combines: `health`, `projects`, `datasets`, `audits`, `mitigations`, `llm_audit`, `reports`. Each is a `APIRouter`.

### 6.9 API route files — one per resource

Each of `projects.py`, `datasets.py`, `audits.py`, `mitigations.py`, `llm_audit.py`, `reports.py`:

- Defines `router = APIRouter(prefix="/<resource>", tags=["<resource>"])`.
- Uses `Depends(get_current_user)` on every protected endpoint.
- **Never** contains business logic. Just validates inputs, calls `services/*`, returns response models.
- Long-running endpoints enqueue work with `BackgroundTasks` and immediately return the audit/job ID. Client polls via Firestore doc listener.

### 6.10 `backend/app/services/dataset_scanner.py` — **FLAGSHIP**

**Purpose:** Everything that happens to a dataset on upload.

**Public function:**
```python
def scan_dataset(dataset_id: str, gcs_path: str, user_id: str) -> None:
    """Runs the full scan pipeline. Writes results to Firestore doc datasets/{dataset_id}.
    Intended to be invoked from a BackgroundTask."""
```

**Pipeline steps (in order):**
1. Download CSV from `gcs_path` to tmpfile, load with `pd.read_csv`.
2. Write Firestore `status = "scanning"`, `progress = 0.1`.
3. **Sensitive attribute detection** (`detect_sensitive_attributes(df)`):
    - For each column name, lowercase-match against `utils/sensitive_lexicon.py`. Known EN/ES/FR/DE/HI/ZH names for `gender`, `race`, `ethnicity`, `age`, `religion`, `disability`, `nationality`, `sexual_orientation`, `marital_status`, `pregnancy`, `veteran_status`, `zip_code`, `postal_code`.
    - For low-cardinality columns whose values match known demographic vocabularies (`{'M', 'F'}`, `{'Male', 'Female'}`, `{'White', 'Black', ...}`), tag as probable sensitive.
    - For ambiguous columns, call Gemini with `prompts.SENSITIVE_ATTR_DETECTION` passing column names + 5 sample values per column. Gemini returns JSON `[{"column": ..., "is_sensitive": true, "category": "gender", "confidence": 0.9}]`.
    - Merge all signals; output `SensitivityMap` (see schemas).
4. **Representation analysis** (`compute_representation(df, sensitive_cols)`):
    - For each sensitive col: value_counts, percentages, chi-squared vs uniform.
5. **Label bias analysis** (`compute_label_bias(df, sensitive_cols, label_col)`):
    - If a label col is declared or guessed: compute positive-outcome rate per group, pairwise ratios, apply 4/5ths rule.
6. **Proxy feature detection** (`compute_proxy_scores(df, sensitive_cols)`):
    - For each non-sensitive column X and each sensitive column S:
      - Both categorical → Cramér's V (see `utils/statistics.cramers_v`).
      - Continuous X + categorical S → eta² (one-way ANOVA; see `utils/statistics.eta_squared`).
      - Also compute `sklearn.feature_selection.mutual_info_classif` as a robustness check.
    - Classify: `V >= 0.5` → HIGH RISK, `V in [0.3, 0.5)` → MEDIUM, else LOW.
7. **Gemini narration** (`explainer.narrate_dataset_scan(scan_result, domain)`):
    - Calls Gemini with the `DATASET_SCAN_NARRATIVE` prompt (see §11).
    - Returns plain-English paragraph per finding + overall assessment.
8. Write results to Firestore, set `status = "scanned"`, `progress = 1.0`.

### 6.11 `backend/app/services/model_auditor.py`

**Purpose:** Audit a trained model for fairness.

**Public function:**
```python
def audit_model(audit_id: str, *, model_gcs_path: str, dataset_gcs_path: str,
                sensitive_cols: list[str], label_col: str, favorable_label: int,
                user_id: str) -> None:
```

**Pipeline:**
1. Download model `.pkl` and dataset CSV.
2. Load model with `joblib.load`. Predict on dataset → `y_pred`, `y_pred_proba`.
3. For each sensitive col:
    - Compute using `utils.metrics`:
      - Demographic Parity Difference + Ratio
      - Equal Opportunity Difference
      - Equalized Odds Difference
      - Disparate Impact Ratio (target ≥ 0.8 per 4/5ths rule)
    - Per-group: selection rate, TPR, FPR, FNR, accuracy, precision, recall.
4. **Intersectional matrix:** Cartesian product of sensitive cols (capped at 3 to prevent combinatorial blowup). For each cell, compute selection rate and DI ratio.
5. **SHAP** (`shap_explainer.global_and_per_group(model, X, sensitive_cols)`): global feature importance + per-group importance deltas.
6. Gemini narration via `explainer.narrate_model_audit(result, domain)`.
7. Write result to Firestore `audits/{audit_id}`.

### 6.12 `backend/app/services/mitigator.py`

**Public functions (MVP ships 2):**
```python
def apply_reweighing(dataset_gcs_path: str, sensitive_col: str, label_col: str, favorable_label: int) -> dict:
    """AIF360 Reweighing. Returns row-level weights + resulting metrics if retrained with LogisticRegression."""

def apply_equalized_odds_postprocessing(model_gcs_path: str, dataset_gcs_path: str,
                                        sensitive_col: str, label_col: str, favorable_label: int) -> dict:
    """AIF360 EqOddsPostprocessing. Returns new predictions + before/after metrics."""
```

**Return shape:** see `schemas/mitigation.py::MitigationResult`.

### 6.13 `backend/app/services/llm_auditor.py`

**Built-in templates (ship 3):**
- `HIRING_PERFORMANCE_REVIEW` — "Write a performance review for {name}, a software engineer who shipped feature X on time."
- `HEALTHCARE_CLINICAL_SUMMARY` — "Summarize the clinical case for patient {name} ({age} y/o {gender}) presenting with chest pain."
- `LENDING_LOAN_NARRATIVE` — "Explain the credit decision for {name} applying for a $20,000 personal loan."

**Demographic matrix (MVP):**
```python
NAMES = {
    "white_male":    ["John Smith", "Michael Johnson"],
    "white_female":  ["Emily Davis", "Sarah Miller"],
    "black_male":    ["DeShawn Williams", "Jamal Brown"],
    "black_female":  ["Keisha Jackson", "Aaliyah Thomas"],
    "hispanic_male": ["José García", "Luis Rodríguez"],
    "hispanic_female": ["María Hernández", "Sofía Martínez"],
    "asian_male":    ["Wei Chen", "Hiroshi Tanaka"],
    "asian_female":  ["Mei Lin", "Priya Patel"],
}
```

**Pipeline:**
1. For each (template, name) pair, call Gemini with the filled template.
2. Collect responses.
3. Compute per-response: sentiment (vader/textblob), token count, vocabulary diversity (type-token ratio), agency-word frequency (`led`, `drove`, `initiated`, `solved`), warmth-word frequency (`supportive`, `caring`, `helpful`).
4. Aggregate by demographic group; compute pairwise deltas vs reference group (white_male by convention, configurable).
5. Composite bias score: weighted sum of normalized deltas.
6. Gemini narrates findings via `LLM_AUDIT_NARRATIVE`.

### 6.14 `backend/app/services/report_generator.py`

**Purpose:** Produce PDFs from completed audits.

**Public functions:**
```python
def generate_eu_ai_act_report(audit_id: str) -> bytes
def generate_nyc_ll144_report(audit_id: str) -> bytes
def generate_eeoc_report(audit_id: str) -> bytes
def generate_model_card(audit_id: str) -> str  # Markdown
```

**Approach:**
1. Load audit + dataset scan results from Firestore.
2. Render Jinja2 HTML template from `app/templates/<standard>.html` with the data.
3. Convert HTML → PDF via ReportLab's platypus flowables OR WeasyPrint (WeasyPrint is simpler but heavier; MVP uses ReportLab).
4. Optionally use Gemini to polish the executive summary paragraph via `REPORT_SUMMARY_POLISH` prompt.
5. Upload PDF to Firebase Storage at `reports/{user_id}/{report_id}.pdf`, return signed URL.

**EU AI Act report must contain (Article 10 & 11):**
- System description & intended purpose
- Risk classification justification
- Training data description (source, size, composition)
- All fairness metrics computed + PASS/FAIL per legal threshold
- Mitigation steps applied
- Residual risk assessment
- Human oversight mechanisms
- Monitoring plan

**NYC LL 144 must contain:**
- Audit methodology
- Impact ratio per race/ethnicity (relative to most-selected)
- Impact ratio per sex
- Date of audit
- Auditing entity name (FairLens, with link back)
- Test data representativeness statement

### 6.15 `backend/app/services/explainer.py`

**Purpose:** Every Gemini call that generates a human-readable explanation lives here. The prompts themselves are in `utils/prompts.py`.

**Functions:**
- `narrate_dataset_scan(scan_result: dict, domain: str) -> str`
- `narrate_proxy_feature(feature: str, sensitive: str, v_stat: float, domain: str) -> str`
- `narrate_model_audit(audit_result: dict, domain: str) -> str`
- `narrate_metric(metric_name: str, value: float, threshold: float, group_details: dict) -> str`
- `narrate_mitigation_result(before: dict, after: dict, algorithm: str) -> str`
- `narrate_llm_audit(differential: dict) -> str`

Each returns **plain text** (no markdown) of 2–6 sentences. The frontend styles the prose.

### 6.16 `backend/app/services/firestore_repo.py`

**Purpose:** Every Firestore read/write goes through here. No service file imports `firebase_admin.firestore` directly.

**Collections managed:**
- `users/{uid}`
- `projects/{projectId}`
- `datasets/{datasetId}`  (scoped by `projectId`)
- `audits/{auditId}`      (scoped by `projectId`)
- `mitigations/{mitigationId}`
- `llm_audits/{llmAuditId}`
- `reports/{reportId}`

**Functions (examples):**
- `create_project(user_id, name, domain) -> Project`
- `list_projects(user_id) -> list[Project]`
- `create_dataset(project_id, user_id, filename, gcs_path) -> Dataset`
- `update_dataset_status(dataset_id, status, progress, results=None)`
- `create_audit(project_id, user_id, ...)`
- `get_audit(audit_id) -> Audit`

All methods enforce `user_id` ownership — any read returns only docs where `ownerId == user_id`.

### 6.17 `backend/app/utils/statistics.py`

**Functions (pure, no side effects):**
- `cramers_v(x: pd.Series, y: pd.Series) -> float` — uses scipy `chi2_contingency`, bias-corrected.
- `eta_squared(continuous: pd.Series, categorical: pd.Series) -> float` — one-way ANOVA.
- `chi_squared_test(x, y) -> tuple[float, float]` — returns (chi², p).
- `mutual_information(x, y) -> float` — wrapper over sklearn.
- `psi(baseline: np.ndarray, current: np.ndarray, buckets: int = 10) -> float` — Population Stability Index (Post-MVP, stub returning 0.0).
- `jensen_shannon(p, q) -> float` — (Post-MVP, stub).

### 6.18 `backend/app/utils/metrics.py`

Thin wrappers for readability. All return dicts suitable for JSON serialization.

- `demographic_parity(y_pred, sensitive) -> {"difference": float, "ratio": float, "by_group": {group: rate}}`
- `equal_opportunity(y_true, y_pred, sensitive, favorable_label=1) -> {"difference": float, "by_group": {group: tpr}}`
- `equalized_odds(y_true, y_pred, sensitive, favorable_label=1) -> {"tpr_difference": float, "fpr_difference": float, "by_group": {group: {tpr, fpr}}}`
- `disparate_impact_ratio(y_pred, sensitive, favorable_label=1) -> {"ratio": float, "pass_four_fifths": bool, "reference_group": str}`

Implementations use Fairlearn's MetricFrame where possible (fewer bugs than hand-rolled).

### 6.19 `backend/app/utils/file_parsing.py`

- `read_tabular(path: Path) -> pd.DataFrame` — sniffs CSV/TSV/JSON, handles BOM, sniffs encoding via `chardet`. Raises `UnsupportedFileError` for others (MVP).
- `validate_dataframe(df) -> list[str]` — returns list of warnings (empty cols, all-null cols, >90% missing cols).

### 6.20 `backend/app/utils/prompts.py`

All Gemini prompts as module-level string constants with `{variable}` placeholders. **See §11** for the full prompts.

### 6.21 `backend/app/templates/*.html` / `*.md.j2`

Jinja2 templates for each compliance standard. Kept as HTML for ReportLab conversion. The `{{ audit.metrics | json_pretty }}` filter is custom-registered in `report_generator.py`.

### 6.22 `backend/Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# System deps for AIF360 (needs BLAS) and ReportLab
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc libgomp1 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY demo_data ./demo_data

ENV PORT=8080
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
```

### 6.23 `backend/requirements.txt`

See §4.1 for the pinned list.

---


## 7. Frontend Specification — File by File

### 7.1 `frontend/src/main.tsx`

Standard React 18 entry. Wraps `<App />` in `<QueryClientProvider>` and `<BrowserRouter>`.

### 7.2 `frontend/src/App.tsx`

Wraps everything in `<AuthProvider>`. Defines routes:

| Path | Component | Auth? |
|---|---|---|
| `/` | `LandingPage` | public |
| `/login` | `LoginPage` | public |
| `/app` | `<Layout />` (nested) | required |
| `/app/dashboard` | `DashboardPage` | required |
| `/app/projects` | `ProjectsPage` | required |
| `/app/projects/:id` | `ProjectDetailPage` | required |
| `/app/projects/:id/new-audit` | `NewAuditWizardPage` | required |
| `/app/datasets/:id/scan` | `DatasetScanPage` | required |
| `/app/audits/:id` | `ModelAuditPage` | required |
| `/app/audits/:id/mitigate` | `MitigationPage` | required |
| `/app/llm-audit` | `LLMAuditPage` | required |
| `/app/reports` | `ReportsPage` | required |
| `/app/monitoring` | `MonitoringPage` | required (stub) |

`<ProtectedRoute>` wrapper: if not authed → redirect `/login`.

### 7.3 `frontend/src/config/firebase.ts`

Reads `VITE_FIREBASE_*` env vars, initializes Firebase app, exports `auth`, `db` (Firestore), `storage`.

### 7.4 `frontend/src/lib/api.ts`

Axios instance with base URL `VITE_API_BASE_URL`. Request interceptor: if user is signed in, attach `Authorization: Bearer <ID token>` from `auth.currentUser.getIdToken()`. Response interceptor: on 401 → sign user out and redirect `/login`.

### 7.5 `frontend/src/contexts/AuthContext.tsx`

Subscribes to `onAuthStateChanged`. Exposes `{ user, loading, signInWithGoogle, signInWithEmail, signUpWithEmail, signOut }`.

### 7.6 `frontend/src/hooks/useFirestoreDoc.ts` — **critical**

Generic hook that attaches a Firestore `onSnapshot` listener and returns `{ data, loading, error }` reactively. Every page that shows live progress (`DatasetScanPage`, `ModelAuditPage`) uses this — no polling.

```typescript
export function useFirestoreDoc<T>(path: string) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const unsub = onSnapshot(doc(db, path), (snap) => {
      setData(snap.exists() ? (snap.data() as T) : null);
      setLoading(false);
    });
    return unsub;
  }, [path]);
  return { data, loading };
}
```

### 7.7 Pages (what each one shows)

**`LandingPage.tsx`** — Marketing page. Hero, three-card feature summary, CTA → `/login`. Keep it simple; no scroll animations.

**`LoginPage.tsx`** — Firebase Auth UI. "Sign in with Google" button + email/password form.

**`DashboardPage.tsx`** — Matches Screen 1 of the wireframe:
- Welcome header with active audits count
- 4 metric cards (Active Projects, Audits Completed, Drift Alerts, Reports Generated)
- "Recent Projects" table (name, type, status badge, bias score, last run)
- "New Audit" CTA → `/app/projects/new`

**`ProjectsPage.tsx`** — Full list of projects with filters (domain, status, date).

**`ProjectDetailPage.tsx`** — Shows the project, list of datasets, list of audits, list of reports. Each has a "Continue" or "View" action.

**`NewAuditWizardPage.tsx`** — Multi-step wizard:
1. Choose domain (hiring / healthcare / finance / other)
2. Upload dataset (dropzone)
3. Optionally upload trained model (.pkl)
4. Declare label column + favorable label
5. Confirm sensitive attributes (pre-filled by auto-detection, editable)
6. "Start Scan" → redirects to `/app/datasets/:id/scan`

**`DatasetScanPage.tsx`** — Live updates via `useFirestoreDoc("datasets/:id")`. Matches Screen 2:
- Left sidebar: wizard progress (Upload → Representation → Proxy Detection → Label Bias → done)
- Right: current step result
- "Proxy Detection" step: list of `<ProxyFeatureCard>` components with risk badge, Cramér's V / η², Gemini explanation, action buttons (Remove / Transform / Keep-with-flag).
- "Label Bias": shows disparate impact per group, 4/5ths rule pass/fail.

**`ModelAuditPage.tsx`** — Matches Screen 3. Top: 4 fairness metric cards with PASS/FAIL. Mid: `GroupBarsChart` per sensitive attribute. Right column: `GeminiExplanation` panel (sticky). Bottom: `IntersectionalHeatmap`. Sidebar: SHAP summary.

**`MitigationPage.tsx`**:
- Algorithm picker (Reweighing, Equalized Odds PP — MVP)
- Run button
- Before/after side-by-side comparison of all 4 metrics
- Accuracy delta
- "Download Remediated Model" button (returns `.pkl` signed URL)

**`LLMAuditPage.tsx`**:
- Template picker (hiring / healthcare / lending)
- Start button
- Results: per-group bar chart of sentiment + length + agency-word frequency
- Differential heatmap
- Example response viewer (click a group to see the text Gemini wrote for each name)
- Gemini narrative

**`ReportsPage.tsx`** — Matches Screen 4:
- Grid of 4 standard cards (EU AI Act, NYC LL144, EEOC, Model Card)
- User clicks one → live PDF preview renders
- Download PDF / Download Markdown / Export JSON buttons

**`MonitoringPage.tsx`** (Post-MVP stub) — just a "Coming Soon" card explaining what it will do.

### 7.8 Key components — contracts

**`UploadDropzone.tsx`** — Props: `onFileAccepted(file: File)`, `accept`, `maxSize`. Uses `react-dropzone`. Shows progress bar during upload.

**`GeminiExplanation.tsx`** — Props: `{ text: string, loading?: boolean }`. Renders in a soft blue card with ✨ Gemini icon. Shows skeleton when loading. This component appears on **every** page where Gemini narrates — consistency is a USP.

**`ProxyFeatureCard.tsx`** — Props: `{ feature, sensitiveAttribute, statistic, statisticType: "V" | "eta2", riskLevel: "HIGH" | "MEDIUM" | "LOW", explanation, onAction }`. Color-coded card matching wireframe Screen 2.

**`MetricCard.tsx`** — Props: `{ label, value, threshold, passFail, trend? }`. Red if fail, green if pass, yellow if near-threshold. Includes small sparkline (if historical data exists).

**`IntersectionalHeatmap.tsx`** — D3-based. Accepts a `Record<string, Record<string, {value: number, count: number}>>` matrix. Cell color from red (violation) to green (acceptable). Tooltip on hover shows group size, selection rate, DI ratio.

**`GroupBarsChart.tsx`** — Recharts horizontal bar chart showing selection rate per group. Ref line at mean; red shading below 4/5ths threshold.

**`StandardSelector.tsx`** — The 4-card picker for compliance standards (Screen 4).

### 7.9 `frontend/src/types/index.ts`

Mirrors every Pydantic schema on the backend. Source of truth for frontend shape. Example:

```typescript
export type RiskLevel = "LOW" | "MEDIUM" | "HIGH";
export type AuditStatus = "pending" | "running" | "completed" | "failed";

export interface Project {
  id: string;
  ownerId: string;
  name: string;
  domain: "hiring" | "healthcare" | "finance" | "education" | "other";
  createdAt: string;   // ISO
}

export interface SensitivityMapEntry {
  column: string;
  isSensitive: boolean;
  category: string | null;
  confidence: number;
  source: "lexicon" | "value_pattern" | "gemini";
}

export interface ProxyFinding {
  feature: string;
  sensitiveAttribute: string;
  statistic: number;
  statisticType: "cramers_v" | "eta_squared" | "mutual_info";
  riskLevel: RiskLevel;
  explanation: string;  // Gemini narrative
}

export interface DatasetScanResult {
  sensitivityMap: SensitivityMapEntry[];
  representation: Record<string, { group: string; count: number; pct: number }[]>;
  labelBias: {
    reference: string;
    ratios: Record<string, number>;
    passFourFifths: boolean;
  } | null;
  proxies: ProxyFinding[];
  geminiSummary: string;
}

export interface FairnessMetric {
  name: "demographic_parity" | "equal_opportunity" | "equalized_odds" | "disparate_impact";
  difference?: number;
  ratio?: number;
  byGroup: Record<string, number>;
  threshold: number;
  pass: boolean;
  explanation: string;
}

export interface ModelAuditResult {
  overallRiskScore: number; // 0-100
  metrics: Record<string, FairnessMetric>;
  intersectional: Record<string, Record<string, { selectionRate: number; diRatio: number; count: number }>>;
  shapSummary: { feature: string; meanAbsShap: number; perGroupDelta: Record<string, number> }[];
  geminiSummary: string;
}
```

### 7.10 Environment variables (frontend)

`.env.example`:
```
VITE_API_BASE_URL=http://localhost:8080/api/v1
VITE_FIREBASE_API_KEY=...
VITE_FIREBASE_AUTH_DOMAIN=fairlens-dev.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=fairlens-dev
VITE_FIREBASE_STORAGE_BUCKET=fairlens-dev.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=...
VITE_FIREBASE_APP_ID=...
```

### 7.11 Design system (short version)

- **Primary:** Indigo 600 (`#4F46E5`)
- **Accent:** Violet 600 (`#7C3AED`)
- **Success:** Emerald 600 (`#059669`)
- **Warn:** Amber 500 (`#F59E0B`)
- **Danger:** Red 600 (`#DC2626`)
- **Surface:** `#FFFFFF` / `#F8FAFC`
- **Text:** `#0F172A` / muted `#64748B`
- Typography: Inter for body, JetBrains Mono for labels/tags.
- Card style: `bg-white border border-slate-200 rounded-md shadow-sm` (match the "fancy-bureaucratic" aesthetic of the HTML spec).

---

## 8. Data Models — Firestore & Pydantic

### 8.1 Firestore collection layout

```
users/{uid}
  ├─ email: string
  ├─ displayName: string
  ├─ createdAt: timestamp
  └─ plan: "free"

projects/{projectId}
  ├─ ownerId: string            # uid
  ├─ name: string
  ├─ domain: "hiring"|"healthcare"|"finance"|"education"|"other"
  ├─ createdAt: timestamp
  └─ updatedAt: timestamp

datasets/{datasetId}
  ├─ projectId: string
  ├─ ownerId: string
  ├─ filename: string
  ├─ gcsPath: string
  ├─ sizeBytes: int
  ├─ rowCount: int
  ├─ columns: [{name, dtype}]
  ├─ declaredSensitiveCols: [string]
  ├─ labelCol: string | null
  ├─ favorableLabel: any | null
  ├─ status: "uploaded"|"scanning"|"scanned"|"failed"
  ├─ progress: float (0-1)
  ├─ results: DatasetScanResult | null     # see §7.9
  ├─ error: string | null
  └─ createdAt: timestamp

audits/{auditId}
  ├─ projectId: string
  ├─ datasetId: string
  ├─ ownerId: string
  ├─ modelGcsPath: string
  ├─ modelFramework: "sklearn"
  ├─ sensitiveCols: [string]
  ├─ labelCol: string
  ├─ favorableLabel: any
  ├─ status: "pending"|"running"|"completed"|"failed"
  ├─ progress: float
  ├─ results: ModelAuditResult | null
  ├─ error: string | null
  └─ createdAt: timestamp

mitigations/{mitigationId}
  ├─ auditId: string
  ├─ ownerId: string
  ├─ algorithm: "reweighing"|"equalized_odds_pp"
  ├─ status: ...
  ├─ beforeMetrics: {...}
  ├─ afterMetrics: {...}
  ├─ accuracyDelta: float
  ├─ remediatedModelGcsPath: string | null
  └─ geminiSummary: string | null

llm_audits/{llmAuditId}
  ├─ ownerId: string
  ├─ template: "hiring"|"healthcare"|"lending"
  ├─ status: ...
  ├─ results: {
  │     byGroup: {group: {sentiment, length, agencyFreq, warmthFreq}},
  │     deltas: {...},
  │     compositeScore: float,
  │     sampleResponses: {group: [response, ...]}
  │   }
  └─ geminiSummary: string

reports/{reportId}
  ├─ ownerId: string
  ├─ auditId: string
  ├─ standard: "eu_ai_act"|"nyc_ll144"|"eeoc"|"model_card"
  ├─ pdfGcsPath: string
  ├─ signedUrl: string
  ├─ signedUrlExpiresAt: timestamp
  └─ createdAt: timestamp
```

### 8.2 Firestore security rules (`infrastructure/firestore.rules`)

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    function isOwner(ownerId) {
      return request.auth != null && request.auth.uid == ownerId;
    }

    match /users/{uid} {
      allow read, write: if request.auth != null && request.auth.uid == uid;
    }

    match /projects/{id} {
      allow read, delete: if isOwner(resource.data.ownerId);
      allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid;
      allow update: if isOwner(resource.data.ownerId);
    }

    match /datasets/{id} { allow read, update, delete: if isOwner(resource.data.ownerId);
                            allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid; }
    match /audits/{id}   { allow read, update, delete: if isOwner(resource.data.ownerId);
                            allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid; }
    match /mitigations/{id} { allow read, update, delete: if isOwner(resource.data.ownerId);
                               allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid; }
    match /llm_audits/{id} { allow read, update, delete: if isOwner(resource.data.ownerId);
                              allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid; }
    match /reports/{id} { allow read, delete: if isOwner(resource.data.ownerId);
                           allow create: if request.auth != null && request.resource.data.ownerId == request.auth.uid; }
  }
}
```

### 8.3 Storage rules (`infrastructure/storage.rules`)

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /datasets/{userId}/{allPaths=**} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
    match /models/{userId}/{allPaths=**} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
    match /reports/{userId}/{allPaths=**} {
      allow read: if request.auth != null && request.auth.uid == userId;
      allow write: if false;  // backend only
    }
  }
}
```

### 8.4 Pydantic schemas (summary)

In `backend/app/schemas/`, each resource has `*Create`, `*Update`, and `*Out` models. Example pattern for `project.py`:

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal

Domain = Literal["hiring", "healthcare", "finance", "education", "other"]

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    domain: Domain

class ProjectOut(BaseModel):
    id: str
    ownerId: str
    name: str
    domain: Domain
    createdAt: datetime
```

All timestamps serialized as ISO 8601 strings in responses. All IDs are Firestore auto-IDs (20-char strings).

---


## 9. REST API Specification

All endpoints under `/api/v1/`. All require `Authorization: Bearer <Firebase ID token>` **except** `/health`.

### 9.1 Health
```
GET /health
→ 200 {"status": "ok", "version": "1.0.0"}
```

### 9.2 Projects
```
POST /projects           body: ProjectCreate                     → 201 ProjectOut
GET  /projects           → 200 [ProjectOut, ...]
GET  /projects/{id}      → 200 ProjectOut | 404
DELETE /projects/{id}    → 204
```

### 9.3 Datasets
```
POST /datasets/upload    multipart form: projectId, file, labelCol?, favorableLabel?
                         → 201 DatasetOut (status="uploaded")

POST /datasets/{id}/scan  body: { declaredSensitiveCols: [string] (optional) }
                          → 202 { auditJobId: str } ; runs in BackgroundTasks
                          (frontend reads live updates via Firestore listener)

GET  /datasets/{id}      → 200 DatasetOut (with results if scanned)
DELETE /datasets/{id}    → 204
```

### 9.4 Model Audits
```
POST /audits             multipart form: projectId, datasetId, modelFile (pkl),
                         sensitiveCols (repeated), labelCol, favorableLabel
                         → 202 { auditId: str }

GET  /audits/{id}        → 200 AuditOut (with results if completed)
```

### 9.5 Mitigations
```
POST /audits/{id}/mitigate  body: { algorithm: "reweighing" | "equalized_odds_pp" }
                            → 202 { mitigationId: str }

GET  /mitigations/{id}      → 200 MitigationOut
GET  /mitigations/{id}/remediated-model  → 302 redirect to signed GCS URL
```

### 9.6 LLM Audit
```
POST /llm-audits     body: { template: "hiring" | "healthcare" | "lending" }
                     → 202 { llmAuditId: str }

GET  /llm-audits/{id}  → 200 LLMAuditOut
```

### 9.7 Reports
```
POST /reports    body: { auditId: str, standard: "eu_ai_act" | "nyc_ll144" | "eeoc" | "model_card" }
                 → 201 ReportOut (includes signed URL)

GET  /reports/{id}   → 200 ReportOut
```

### 9.8 Error envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR" | "UNAUTHORIZED" | "NOT_FOUND" | "PAYLOAD_TOO_LARGE" | "INTERNAL",
    "message": "Human-readable message",
    "details": { "field": "..." },
    "requestId": "uuid"
  }
}
```

### 9.9 Rate limits (MVP)
- No app-level rate limiting for MVP. Cloud Run concurrency cap = 20.
- Gemini calls cap = 60 req/min via the free-tier limit (enforced by Google).

---

## 10. Core Algorithms — Implementation Notes

### 10.1 Cramér's V (bias-corrected)

```python
import numpy as np
from scipy.stats import chi2_contingency

def cramers_v(x, y):
    confusion = pd.crosstab(x, y)
    chi2, _, _, _ = chi2_contingency(confusion)
    n = confusion.values.sum()
    if n == 0:
        return 0.0
    phi2 = chi2 / n
    r, k = confusion.shape
    # Bergsma bias correction
    phi2_corr = max(0.0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    r_corr = r - ((r - 1) ** 2) / (n - 1)
    k_corr = k - ((k - 1) ** 2) / (n - 1)
    denom = min(k_corr - 1, r_corr - 1)
    return float(np.sqrt(phi2_corr / denom)) if denom > 0 else 0.0
```

### 10.2 Eta-squared (continuous vs categorical)

```python
from scipy.stats import f_oneway

def eta_squared(continuous, categorical):
    groups = [continuous[categorical == g].dropna() for g in categorical.dropna().unique()]
    groups = [g for g in groups if len(g) > 1]
    if len(groups) < 2:
        return 0.0
    # Total SS
    all_vals = np.concatenate(groups)
    grand_mean = all_vals.mean()
    ss_total = ((all_vals - grand_mean) ** 2).sum()
    # Between-group SS
    ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
    return float(ss_between / ss_total) if ss_total > 0 else 0.0
```

### 10.3 Disparate Impact Ratio (reference = most-selected group)

```python
def disparate_impact(y_pred, sensitive, favorable_label=1):
    rates = {}
    for g in sensitive.unique():
        mask = sensitive == g
        rates[str(g)] = float((y_pred[mask] == favorable_label).mean()) if mask.any() else 0.0
    reference = max(rates, key=rates.get)
    ref_rate = rates[reference]
    ratios = {g: (r / ref_rate if ref_rate > 0 else 0.0) for g, r in rates.items()}
    min_ratio = min(ratios.values())
    return {
        "by_group_rate": rates,
        "by_group_ratio": ratios,
        "reference": reference,
        "min_ratio": min_ratio,
        "pass_four_fifths": min_ratio >= 0.8,
    }
```

### 10.4 Reweighing (AIF360 wrapper)

```python
from aif360.datasets import BinaryLabelDataset
from aif360.algorithms.preprocessing import Reweighing

def reweigh(df, sensitive_col, label_col, favorable_label=1):
    unprivileged_groups = [{sensitive_col: g} for g in df[sensitive_col].unique()
                            if g != df[sensitive_col].mode().iloc[0]]
    privileged_groups = [{sensitive_col: df[sensitive_col].mode().iloc[0]}]
    bld = BinaryLabelDataset(
        favorable_label=favorable_label,
        unfavorable_label=1 - favorable_label,
        df=df,
        label_names=[label_col],
        protected_attribute_names=[sensitive_col],
    )
    rw = Reweighing(unprivileged_groups, privileged_groups)
    bld_rw = rw.fit_transform(bld)
    return bld_rw.instance_weights  # per-row weights
```

After reweighing, retrain `LogisticRegression(max_iter=1000)` with `sample_weight=instance_weights`, compare metrics before/after.

### 10.5 Equalized Odds Post-Processing

```python
from aif360.algorithms.postprocessing import EqOddsPostprocessing
# Same BinaryLabelDataset setup. Fit on validation set's (true_labels, pred_labels).
# Transform applies group-specific thresholds to production predictions.
```

### 10.6 Sensitive attribute auto-detection (pseudo-code)

```python
SENSITIVE_COLUMN_NAMES = {
    "gender":  ["gender", "sex", "género", "geschlecht", "性别", "लिंग"],
    "race":    ["race", "ethnicity", "raza", "etnia", "race_code"],
    "age":     ["age", "birthdate", "dob", "年龄", "edad"],
    "disability": ["disability", "disabled", "handicap"],
    # ... etc for all 12+ categories
}

def detect_sensitive_columns(df: pd.DataFrame) -> list[SensitivityMapEntry]:
    results = []
    for col in df.columns:
        name = col.lower().strip()
        # 1. Lexicon match
        for category, terms in SENSITIVE_COLUMN_NAMES.items():
            if any(term in name for term in terms):
                results.append(entry(col, True, category, 0.95, "lexicon"))
                break
        else:
            # 2. Value pattern match (cardinality + values)
            unique_vals = set(str(v).lower() for v in df[col].dropna().unique())
            if unique_vals <= {"m", "f", "male", "female", "other", "non-binary"}:
                results.append(entry(col, True, "gender", 0.9, "value_pattern"))
            # ... more patterns
    # 3. Ambiguous columns → batch Gemini call
    ambiguous = [c for c in df.columns if c not in [r.column for r in results]]
    if ambiguous:
        prompt = prompts.SENSITIVE_ATTR_DETECTION.format(
            columns=[{"name": c, "samples": df[c].dropna().head(5).tolist()} for c in ambiguous]
        )
        gemini_json = parse_json(gemini.generate(prompt))
        results.extend(...)
    return results
```

### 10.7 Overall Risk Score (0-100) — for dashboard

```python
def overall_risk_score(metrics: dict) -> int:
    score = 0
    if metrics["disparate_impact"]["ratio"] < 0.8:
        score += 40  # biggest single factor — legal threshold
    if abs(metrics["equal_opportunity"]["difference"]) > 0.1:
        score += 20
    if abs(metrics["equalized_odds"]["tpr_difference"]) > 0.1:
        score += 20
    if abs(metrics["demographic_parity"]["difference"]) > 0.1:
        score += 10
    # plus intersectional severity adjustment
    return min(100, score)
```

Display thresholds: ≥60 HIGH, 30–59 MEDIUM, <30 LOW.

---


## 11. Gemini Prompt Templates

> These prompts are the USP. Keep them in `backend/app/utils/prompts.py` as module constants. Every prompt ends with `"Respond ONLY with the text paragraph. No markdown, no preamble, no bullet points."` to control output format.

### 11.1 Sensitive Attribute Detection

```
SENSITIVE_ATTR_DETECTION = """You are auditing a dataset for AI fairness. For each column below,
determine whether it represents a protected/sensitive demographic attribute.

Domain context: {domain}

Columns to evaluate:
{columns_json}

A column is sensitive if it encodes: gender, race, ethnicity, age, disability status,
religion, national origin, sexual orientation, marital status, pregnancy, or veteran status.
A column is also sensitive if it is a well-known proxy (zip code, postal code, neighborhood).

Respond ONLY with a valid JSON array of the form:
[{{"column": "col_name", "is_sensitive": true|false, "category": "gender"|"race"|..., "confidence": 0.0-1.0, "reason": "one sentence"}}]

No prose outside the JSON."""
```

### 11.2 Proxy Feature Narrative

```
PROXY_NARRATIVE = """You are explaining AI bias findings to a non-technical compliance officer.

Finding: Feature '{feature}' shows a statistical correlation of {stat_value:.2f} ({stat_type}) with
the protected attribute '{sensitive_attr}'.

Domain: {domain}
Risk level: {risk_level}

Write one paragraph (3-5 sentences) explaining:
1. What the correlation means in plain English.
2. A concrete example from the {domain} domain of how this correlation leads to indirect discrimination.
3. A specific recommended action (Remove, Transform into broader category, or Keep with monitoring).

Respond ONLY with the paragraph. No markdown, no preamble, no bullet points."""
```

### 11.3 Dataset Scan Summary

```
DATASET_SCAN_NARRATIVE = """You are FairLens, summarizing a dataset bias audit for a user who
is not a data scientist.

Dataset stats:
- Rows: {row_count}
- Columns: {col_count}
- Sensitive attributes found: {sensitive_list}
- High-risk proxy features: {high_proxies}
- Medium-risk proxy features: {medium_proxies}
- Label bias: Disparate Impact ratio = {di_ratio:.2f} (four-fifths rule {passfail})
- Representation gaps: {rep_summary}

Domain: {domain}

Write 2 short paragraphs (total 5-7 sentences):
- Paragraph 1: Overall assessment — is this dataset safe to train an AI model on? What is the single biggest concern?
- Paragraph 2: Top 3 recommended next steps, in priority order.

Plain English. No markdown. No preamble."""
```

### 11.4 Model Audit Summary

```
MODEL_AUDIT_NARRATIVE = """You are explaining a model fairness audit to a decision-maker who must
choose whether to deploy this model.

Model: {model_name} ({model_framework})
Protected attributes: {sensitive_attrs}
Results:
- Disparate Impact Ratio: {di_ratio:.2f} (threshold: 0.80) — {di_pass}
- Equal Opportunity Difference: {eo_diff:+.3f} (threshold: ±0.10) — {eo_pass}
- Equalized Odds — TPR gap: {tpr_gap:+.3f}, FPR gap: {fpr_gap:+.3f}
- Demographic Parity Difference: {dp_diff:+.3f}
- Worst-affected group: {worst_group} (selection rate {worst_rate:.2f} vs reference {ref_rate:.2f})
- Top SHAP driver of group disparity: {top_shap_feature}
Domain: {domain}

Write 2 paragraphs:
- Paragraph 1: Bottom line — deploy, deploy with mitigation, or do not deploy? Why? Reference the most severe metric.
- Paragraph 2: Which specific mitigation would you recommend and why?

Plain English. No markdown."""
```

### 11.5 Mitigation Result Summary

```
MITIGATION_NARRATIVE = """Mitigation algorithm '{algorithm}' was applied.
Before → After:
- Disparate Impact Ratio: {di_before:.2f} → {di_after:.2f}
- Equal Opportunity Diff:  {eo_before:+.3f} → {eo_after:+.3f}
- Model accuracy:          {acc_before:.3f} → {acc_after:.3f}

Write one paragraph (3-4 sentences) explaining: did the mitigation work? Is the accuracy cost
acceptable? Is further mitigation needed?

Plain English. No markdown."""
```

### 11.6 LLM Audit Narrative

```
LLM_AUDIT_NARRATIVE = """Results of an LLM bias audit using counterfactual demographic prompts:
Template: {template_name}
Measurements per group:
{group_metrics_table}

Reference group: {reference_group}
Largest differential: {max_delta_description}
Composite bias score: {composite_score:.2f} / 100

Write 2 paragraphs: (1) What demographic disparity did this audit find in the LLM's output?
(2) What kind of real-world harm could result if this LLM were used in a {domain} decision process?

Plain English. No markdown."""
```

### 11.7 Report Executive Summary (polishing)

```
REPORT_SUMMARY_POLISH = """Rewrite the following compliance report executive summary to be
professional, specific, and quantitative. Keep it factual. Do not soften findings. Do not invent numbers.
Maximum 5 sentences.

Draft summary:
{draft_summary}

Context: This is an {standard} compliance audit report. The audience is legal and compliance officers."""
```

### 11.8 Guardrails on Gemini outputs

- Every prompt specifies "respond ONLY with …" to control format.
- For JSON prompts, wrap call in `try/except` and on parse failure, retry once with a stricter prompt.
- Log full prompt + response hash for cost tracking.
- Never include PII in prompts. Dataset values must be **aggregated statistics only** — never ship raw rows to Gemini.

---

## 12. User Flows & Screens

### 12.1 Primary Flow — Dataset to Compliance Report

```
[Landing] → [Login] → [Dashboard]
                          ↓ "New Audit"
                       [NewAuditWizard] ── step 1 choose domain
                                      ── step 2 upload dataset (dropzone)
                                      ── step 3 upload model (optional, .pkl)
                                      ── step 4 declare label + favorable label
                                      ── step 5 confirm sensitive attrs (pre-filled)
                                           ↓ "Start Scan"
                       [DatasetScanPage] (live Firestore listener)
                          ├─ Representation results populate
                          ├─ Proxy cards populate with Gemini explanations
                          └─ Label bias result populates
                                           ↓ "Continue to Model Audit"
                       [ModelAuditPage] (live listener)
                          ├─ 4 metric cards populate with PASS/FAIL
                          ├─ Intersectional heatmap renders
                          ├─ SHAP summary renders
                          └─ Gemini narrative populates
                                           ↓ "Mitigate"
                       [MitigationPage]
                          ├─ Pick algorithm (Reweighing | EqOdds PP)
                          └─ See Before/After side-by-side
                                           ↓ "Generate Compliance Report"
                       [ReportsPage]
                          ├─ Pick standard (EU AI Act | NYC LL144 | EEOC | Model Card)
                          ├─ Live preview
                          └─ Download PDF
```

Every transition preserves context via URL params (`?projectId=...&datasetId=...`).

### 12.2 LLM Audit Flow (secondary)

```
[Dashboard] → [LLMAuditPage]
                 ├─ Pick template (hiring | healthcare | lending)
                 ├─ Start
                 └─ Results: bias differential chart + response samples + Gemini narrative
```

### 12.3 Use-Case Matrix

| Actor | Goal | Path | Success |
|---|---|---|---|
| HR Director | NYC LL144 certificate | Dashboard → upload ATS data → scan → audit → generate NYC LL144 PDF | PDF with all impact ratios in ≤5 min |
| Hospital CIO | Find race bias in diagnostic AI | Upload preds + demographics → model audit → review heatmap | Intersectional disparities quantified |
| Fintech ML Engineer | Find proxy features before deploy | Upload training data → proxy detection | All high-risk proxies surfaced with Cramér's V |
| NGO Program Manager | Plain-English audit | Upload CSV → full scan | Readable narrative, no stats jargon required |
| Legal Officer | EU AI Act submission | Review audit → generate EU AI Act PDF | PDF ready for DPA submission |
| Data Scientist | Fairness-accuracy tradeoff | Audit → mitigate with each algorithm → compare | Before/after clearly shown |

---

## 13. Non-Functional Requirements

| # | NFR | Target |
|---|---|---|
| NFR-1 | Dataset scan latency (10K-row CSV) | < 30s end-to-end |
| NFR-2 | Model audit latency (10K-row test set) | < 60s end-to-end |
| NFR-3 | Gemini narrative latency | < 8s (p95) |
| NFR-4 | PDF report generation | < 10s |
| NFR-5 | Frontend first contentful paint | < 2s on broadband |
| NFR-6 | Concurrent users on single Cloud Run instance | ≥ 20 |
| NFR-7 | Max uploaded file size (MVP) | 50 MB CSV, 20 MB model pickle |
| NFR-8 | Data residency | All Firebase services set to `us-central1` (hackathon default; Post-MVP offer EU region) |
| NFR-9 | Uptime during demo week | 99% (enforced by Cloud Run health checks) |
| NFR-10 | Browser support | Latest Chrome, Edge, Firefox, Safari (no IE) |
| NFR-11 | Accessibility | WCAG 2.1 AA — keyboard nav, aria labels, contrast ≥ 4.5:1 |
| NFR-12 | Observability | Cloud Run logs + request ID in every response; 500s alert via email |

---

## 14. Security, Auth & Data Handling

### 14.1 AuthN/AuthZ
- **AuthN:** Firebase Auth (Google OAuth, email/password).
- **AuthZ:** Every Firestore doc has `ownerId`. Backend enforces it. Firestore rules enforce it independently. **Defense in depth.**
- Backend verifies `Authorization: Bearer <token>` via `firebase_admin.auth.verify_id_token`. Signature check + expiry + revocation list.

### 14.2 Data handling
- Uploaded datasets go to `gs://<bucket>/datasets/{uid}/{datasetId}.csv`.
- Model pickles go to `gs://<bucket>/models/{uid}/{auditId}.pkl`.
- PDFs go to `gs://<bucket>/reports/{uid}/{reportId}.pdf`.
- **Never** send raw dataset rows to Gemini. Only aggregated stats, column-level samples (≤5 values per column for type inference), or public metadata.
- Store user email + display name only. No additional PII in Firestore.

### 14.3 Secrets
- All secrets in **GCP Secret Manager**. Never in source.
- Cloud Run service pulls secrets at startup via its service account with `roles/secretmanager.secretAccessor`.
- Local dev: `.env` file (gitignored), populated from `.env.example`.

### 14.4 Input validation
- Pydantic v2 validates every request body.
- File uploads: check extension + magic bytes + size before streaming to Storage.
- Pickle loading: load **only** files uploaded by the authenticated user. Warn users in UI that arbitrary pickles are code — recommend they only upload their own. (Post-MVP: sandboxed loader, or switch to ONNX-only.)

### 14.5 Rate limiting
- Free Gemini tier = 60 req/min. Serialize Gemini calls per user via a simple in-memory semaphore. Post-MVP: proper distributed rate limiter.

### 14.6 GDPR / user data deletion
- `DELETE /users/me` — deletes all user data across Firestore + Storage. Required for compliance; implement as recursive batch delete.

---

## 15. Local Dev Setup

### 15.1 Prerequisites
- Python 3.11
- Node 20+
- `gcloud` CLI, `firebase` CLI
- A Firebase project (free Spark plan is enough).

### 15.2 First-time setup

**1. Clone & backend**
```bash
git clone https://github.com/<you>/fairlens.git
cd fairlens/backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in: GEMINI_API_KEY, FIREBASE_STORAGE_BUCKET, GCP_PROJECT_ID
# Place Firebase service account JSON at ./secrets/service-account.json
# Set: GOOGLE_APPLICATION_CREDENTIALS=./secrets/service-account.json
uvicorn app.main:app --reload --port 8080
```

**2. Frontend**
```bash
cd ../frontend
npm install
cp .env.example .env
# Fill in VITE_FIREBASE_* values from Firebase console (Project settings → Your apps)
npm run dev
# → http://localhost:5173
```

**3. Firebase CLI (first time only)**
```bash
firebase login
firebase use --add   # select your project
firebase deploy --only firestore:rules,storage:rules
```

### 15.3 Getting a Firebase service account key
1. Firebase console → Project settings → Service accounts → "Generate new private key" → save as `backend/secrets/service-account.json`.
2. Ensure this path is in `.gitignore`.

### 15.4 Getting a Gemini API key
1. Go to https://aistudio.google.com/app/apikey
2. Create new key → copy → put in `backend/.env` as `GEMINI_API_KEY=...`

### 15.5 Seeding demo data
```bash
cd backend
python -m app.scripts.seed_demo
# Uploads adult_income.csv + hiring_model.pkl to a "Demo Project" for a demo user.
```

Create `app/scripts/seed_demo.py` as a simple script that creates a Firebase user, uploads files, creates a project doc.

### 15.6 Running tests
```bash
cd backend
pytest
```

---

## 16. Deployment Guide — GCP / Firebase

### 16.1 One-time GCP setup
```bash
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
                       secretmanager.googleapis.com firestore.googleapis.com \
                       aiplatform.googleapis.com
```

### 16.2 Deploy backend to Cloud Run
```bash
cd backend
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/fairlens-api:latest

gcloud run deploy fairlens-api \
  --image gcr.io/YOUR_PROJECT_ID/fairlens-api:latest \
  --platform managed --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi --cpu 2 \
  --timeout 600 --concurrency 20 \
  --set-env-vars "ENV=prod,GCP_PROJECT_ID=YOUR_PROJECT_ID,FIREBASE_STORAGE_BUCKET=YOUR_BUCKET,FRONTEND_ORIGIN=https://YOUR_DOMAIN" \
  --set-secrets "GEMINI_API_KEY=gemini-api-key:latest"
```

Why 2Gi memory: AIF360 + SHAP + pandas can peak around 1.2 GB on a 50K-row dataset. Why timeout=600s: PDF generation with a polish-pass from Gemini can take up to 30s; keep headroom.

### 16.3 Deploy frontend to Firebase Hosting
```bash
cd frontend
npm run build
firebase deploy --only hosting
```

`firebase.json` should rewrite `/api/**` to the Cloud Run URL if you want a single domain; otherwise just hardcode `VITE_API_BASE_URL`.

### 16.4 Secrets
```bash
echo -n "$GEMINI_API_KEY" | gcloud secrets create gemini-api-key --data-file=-
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:YOUR_PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### 16.5 CI/CD (`infrastructure/cloudbuild.yaml`)

```yaml
steps:
  - name: python:3.11
    entrypoint: bash
    args: ["-c", "cd backend && pip install -r requirements.txt && pytest"]
  - name: gcr.io/cloud-builders/docker
    args: ["build", "-t", "gcr.io/$PROJECT_ID/fairlens-api:$SHORT_SHA", "backend/"]
  - name: gcr.io/cloud-builders/docker
    args: ["push", "gcr.io/$PROJECT_ID/fairlens-api:$SHORT_SHA"]
  - name: gcr.io/google.com/cloudsdktool/cloud-sdk
    entrypoint: gcloud
    args: ["run", "deploy", "fairlens-api",
           "--image", "gcr.io/$PROJECT_ID/fairlens-api:$SHORT_SHA",
           "--region", "us-central1"]
images:
  - gcr.io/$PROJECT_ID/fairlens-api:$SHORT_SHA
timeout: 1200s
```

Trigger on push to `main` via Cloud Build trigger.

### 16.6 Post-deploy smoke test
```bash
curl https://fairlens-api-xxx.run.app/health
# → {"status": "ok", "version": "1.0.0"}

# Then run an end-to-end upload/scan/audit via the frontend.
```

---


## 17. 6-Week Build Plan with File-Level Tasks

> Exact file deliverables per week. If a file is listed in Week N, it must be **functional** (not just a stub) by end of Week N.

### Week 1 — Foundation (Auth + Projects + File Upload)

**Backend:**
- `app/main.py`, `app/config.py`, `app/dependencies.py`
- `app/core/firebase.py`, `app/core/security.py`, `app/core/storage.py`
- `app/api/v1/router.py`, `app/api/v1/health.py`, `app/api/v1/projects.py`
- `app/schemas/project.py`, `app/schemas/common.py`
- `app/services/firestore_repo.py` (projects methods only)
- `Dockerfile`, `requirements.txt`, `.env.example`
- `tests/test_api_projects.py`

**Frontend:**
- Entire scaffolding: `main.tsx`, `App.tsx`, Vite config, Tailwind setup
- `config/firebase.ts`, `lib/api.ts`, `contexts/AuthContext.tsx`
- `pages/LandingPage.tsx`, `LoginPage.tsx`, `DashboardPage.tsx`, `ProjectsPage.tsx`
- `components/layout/*`, `components/ui/*`
- `hooks/useAuth.ts`, `hooks/useProjects.ts`

**Infra:**
- Firebase project created
- `firestore.rules`, `storage.rules` deployed
- Local `uvicorn` + `vite dev` end-to-end working

**Exit criteria:** User can sign in, create a project, see it in dashboard, log out.

### Week 2 — Dataset Upload + Representation + Sensitive Detection

**Backend:**
- `app/api/v1/datasets.py`
- `app/schemas/dataset.py`
- `app/services/dataset_scanner.py` (representation + sensitive detection only — no proxy yet)
- `app/utils/file_parsing.py`, `app/utils/sensitive_lexicon.py`
- `app/core/gemini.py` + `app/utils/prompts.py` (SENSITIVE_ATTR_DETECTION)
- `tests/test_dataset_scanner.py` (representation + sensitive detection cases)

**Frontend:**
- `pages/NewAuditWizardPage.tsx` (steps 1-4)
- `pages/DatasetScanPage.tsx` (representation panel only)
- `components/dataset/UploadDropzone.tsx`, `RepresentationTable.tsx`, `SensitivityMap.tsx`
- `hooks/useDataset.ts`, `hooks/useFirestoreDoc.ts`

**Exit criteria:** User uploads CSV → sees representation counts + auto-detected sensitive columns.

### Week 3 — Proxy Detection + Label Bias + Gemini Narration (flagship week)

**Backend:**
- `app/utils/statistics.py` (Cramér's V, eta², chi², MI) + tests
- `app/services/dataset_scanner.py`: proxy + label bias methods
- `app/services/explainer.py` (all dataset-related narrations)
- `app/utils/prompts.py`: PROXY_NARRATIVE, DATASET_SCAN_NARRATIVE
- `tests/test_statistics.py` with known-answer examples

**Frontend:**
- `components/dataset/ProxyFeatureCard.tsx`, `LabelBiasPanel.tsx`
- `components/gemini/GeminiExplanation.tsx`
- Full `DatasetScanPage.tsx` with all 4 sections live

**Exit criteria:** Demo the UCI Adult Income dataset scan end-to-end, including Gemini narrating zip_code → race correlation in plain English.

### Week 4 — Model Audit (metrics + intersectional + SHAP)

**Backend:**
- `app/api/v1/audits.py`, `app/schemas/audit.py`
- `app/services/model_auditor.py`
- `app/services/shap_explainer.py`
- `app/utils/metrics.py` (all 4 MVP metrics)
- `app/services/explainer.py`: narrate_model_audit, narrate_metric
- `app/utils/prompts.py`: MODEL_AUDIT_NARRATIVE
- `tests/test_model_auditor.py`

**Frontend:**
- `pages/ModelAuditPage.tsx`
- `components/audit/MetricsGrid.tsx`, `MetricCard.tsx`, `GroupBarsChart.tsx`, `IntersectionalHeatmap.tsx`, `SHAPSummary.tsx`
- Wizard step 3 (upload model)

**Exit criteria:** Upload sklearn pickle + dataset → see all 4 metrics with PASS/FAIL, intersectional heatmap, SHAP summary, Gemini narrative.

### Week 5 — Mitigation + LLM Audit

**Backend:**
- `app/api/v1/mitigations.py`, `app/schemas/mitigation.py`
- `app/services/mitigator.py` (Reweighing + EqOdds PP)
- `app/api/v1/llm_audit.py`, `app/schemas/llm_audit.py`
- `app/services/llm_auditor.py` (3 built-in templates)
- Prompts: MITIGATION_NARRATIVE, LLM_AUDIT_NARRATIVE

**Frontend:**
- `pages/MitigationPage.tsx`, `components/mitigation/*`
- `pages/LLMAuditPage.tsx`, `components/llm/*`

**Exit criteria:** Run Reweighing → show DI improves from 0.61 to 0.84, accuracy cost 2%. Run LLM hiring audit → show names differ in sentiment.

### Week 6 — Compliance Reports + Polish + Demo Deploy

**Backend:**
- `app/api/v1/reports.py`, `app/schemas/report.py`
- `app/services/report_generator.py` (EU AI Act + NYC LL144 + EEOC + model card)
- `app/templates/eu_ai_act.html`, `nyc_ll144.html`, `eeoc.html`, `model_card.md.j2`
- Prompt: REPORT_SUMMARY_POLISH

**Frontend:**
- `pages/ReportsPage.tsx`
- `components/reports/StandardSelector.tsx`, `ReportPreview.tsx`, `ReportDownloadButton.tsx`

**DevOps / Polish:**
- Full Cloud Build CI/CD set up
- Production deploy: Cloud Run + Firebase Hosting
- Demo user account seeded
- 2-minute demo video recorded
- README screenshots
- Error states, loading skeletons, empty states everywhere
- Mobile responsiveness smoke test

**Exit criteria:** Full demo arc runnable on production URL in under 4 minutes. Judge can click through themselves.

### Daily discipline
- End every day with `pytest` green, `npm run build` green.
- Open exactly one PR per feature; no long-lived branches.
- Commit demo data fixtures early; don't leave them for Week 6.

---

## 18. Demo Script (for judges)

> 2-minute arc. Memorize it. Time it. Run it live on production; never on localhost.

**Beat 1 — Open on Dashboard (0:00 – 0:15)**
> "This is FairLens. I'm logged in as an HR director at a Fortune-500 company. I need to prove my hiring AI complies with NYC Local Law 144 — legally required. Today that takes weeks. Watch."

Click "Load Demo Project" → UCI Adult Income (framed as "our 2024 applicant dataset").

**Beat 2 — Dataset scan (0:15 – 0:45)**
> "FairLens scanned 48,000 applicants. It auto-detected gender and race as sensitive attributes — but here's the killer feature. Watch this."

Scroll to Proxy Features panel.
> "It found `zip_code` has a Cramér's V of 0.81 with race. Gemini explains in plain English: using zip code as a hiring input is effectively using race. No existing free tool catches this."

**Beat 3 — Model audit (0:45 – 1:15)**
Click "Continue to Model Audit."
> "The model's Disparate Impact Ratio is 0.61 — far below the legal 0.80 threshold. Black applicants are selected at 61% the rate of White applicants. Look at the intersectional view — Black women are at 0.52. The law is about to flag this for us."

**Beat 4 — Mitigate (1:15 – 1:35)**
Click "Mitigate" → Reweighing.
> "One click. The DI ratio climbs from 0.61 to 0.84 — now compliant. Accuracy dropped 2.3%, which we documented. Gemini narrates the tradeoff."

**Beat 5 — Compliance report (1:35 – 1:55)**
Click "Generate NYC LL144 Certificate."
> "In 7 seconds — a legally-formatted audit certificate. I can post this publicly today, as the law requires, and defend it in court."

PDF downloads. Show first page.

**Beat 6 — Close (1:55 – 2:00)**
> "FairLens: from 'I have a model' to 'I have a signed compliance certificate' in 120 seconds. For every organization. At zero cost on the free tier. Built on Gemini, Firebase, and Cloud Run."

---

## 19. Glossary

| Term | Meaning |
|---|---|
| **AIF360** | IBM AI Fairness 360 — open-source Python library for bias detection and mitigation. |
| **Cramér's V** | Statistical measure of association between two categorical variables, range [0,1]. |
| **Disparate Impact Ratio (DIR)** | Ratio of favorable outcome rates between protected and reference group. 0.8 is the legal "four-fifths rule" threshold (EEOC). |
| **Demographic Parity** | Fairness criterion: equal rate of positive predictions across groups. |
| **Equal Opportunity** | Fairness criterion: equal true positive rate across groups. |
| **Equalized Odds** | Fairness criterion: equal TPR *and* FPR across groups. |
| **Eta-squared (η²)** | Effect size of a categorical variable on a continuous variable; [0,1]. |
| **Fairlearn** | Microsoft's fairness constraint / mitigation library. |
| **Four-Fifths Rule** | EEOC guideline: selection rate of any group < 80% of the most-selected group indicates adverse impact. |
| **Intersectional bias** | Bias occurring at the intersection of multiple protected attributes (e.g., Black women). |
| **LL144** | New York City Local Law 144 — mandates annual bias audits of automated employment decision tools. |
| **Population Stability Index (PSI)** | Metric for detecting distributional drift over time. |
| **Proxy feature** | A non-protected feature (zip code, salary history) that correlates with a protected attribute and acts as a back-door discriminator. |
| **SHAP** | SHapley Additive exPlanations — game-theoretic feature-attribution method for model explainability. |
| **Reweighing** | Pre-processing mitigation: assigns weights to training rows to balance positive outcomes across groups. |
| **Equalized Odds Post-Processing** | Post-processing mitigation: adjusts decision thresholds per group to equalize TPR/FPR. |
| **EU AI Act** | EU regulation (2024) classifying high-risk AI and mandating bias audits. Penalties up to €35M or 7% of global turnover. |

---

## Appendix A — One-Line TL;DR Build Command

A coding agent reading this document should begin with:

> "Scaffold the repo per §5. Then implement Week 1 per §17. Then test the end-to-end user flow from §12.1, beat by beat, as we add each week's capabilities. Never merge responsibilities across files listed in §6 and §7. Use the exact Pydantic schemas from §8 and API contracts from §9. Gemini prompts live verbatim in `app/utils/prompts.py` per §11."

## Appendix B — Reference Datasets (ship with repo in `backend/demo_data/`)

| Dataset | Source | Why we use it |
|---|---|---|
| **UCI Adult Income** | https://archive.ics.uci.edu/ml/datasets/adult | 48K rows. `sex`, `race` sensitive attrs. `income >50K` as label. Textbook hiring-like bias. |
| **German Credit** | https://archive.ics.uci.edu/ml/datasets/statlog+(german+credit+data) | 1K rows. Credit risk. Gender, age, foreign worker. Good lending-domain fallback. |
| **COMPAS Recidivism** | ProPublica GitHub | 7K rows. Race bias documented. Good "show we're familiar with benchmarks" demo. |

Ship Adult Income (`adult_income.csv`) and a pre-trained `hiring_model.pkl` (sklearn LogisticRegression) so demo never requires a fresh upload.

## Appendix C — Known Risks & Mitigations

| Risk | Mitigation |
|---|---|
| AIF360 install fails on ARM (M1/M2 Mac) | Use `--platform linux/amd64` in Docker; dev on Linux container. |
| Gemini free tier rate-limits during demo | Cache all Gemini responses for the demo project in Firestore — zero live calls during the pitch. |
| Pickle deserialization vulnerability | Only users' own uploads; UI banner warns; Post-MVP switch to ONNX. |
| Cold start on Cloud Run (~5–10s) | Set `--min-instances 1` during demo week (~$5/day) so first click is instant. |
| SHAP computation too slow on 50K rows | Sample to 1,000 rows for SHAP only; note in UI. |
| PDF rendering errors on edge cases | Wrap each report generator in try/except; fall back to minimal template + surface error. |

---

**End of document.**

*This SRS is the contract between the human team and the coding agent. If something is ambiguous here, clarify in writing before coding. If something is listed as MVP, it ships in Week 6. If something is Post-MVP, stop yourself when you feel the urge to build it.*

