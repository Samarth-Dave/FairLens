# FairLens Task List — API Keys & Configuration Checklist

> Complete these tasks before deploying or testing FairLens.

---

## 🔑 API Keys & Credentials

### Google Cloud / Firebase
- [ ] **Create GCP Project** — Go to console.cloud.google.com → Create new project
- [ ] **Enable APIs**:
  - [ ] Firebase Admin SDK
  - [ ] Cloud Firestore
  - [ ] Firebase Storage
  - [ ] Cloud Run
  - [ ] Artifact Registry
  - [ ] Cloud Build
- [ ] **Create Firebase project** at console.firebase.google.com (link to GCP project above)
- [ ] **Download Service Account JSON** — IAM & Admin → Service Accounts → Create Key (JSON) → Save as `serviceAccount.json`
- [ ] **Set `GOOGLE_APPLICATION_CREDENTIALS`** in `backend/.env` to the path of `serviceAccount.json`
- [ ] **Configure `GCP_PROJECT_ID`** in `backend/.env` and `infrastructure/cloudbuild.yaml`
- [ ] **Configure `FIREBASE_STORAGE_BUCKET`** in `backend/.env` (format: `your-project-id.appspot.com`)

### Gemini API
- [ ] **Get Gemini API key** at aistudio.google.com → Get API Key
- [ ] **Set `GEMINI_API_KEY`** in `backend/.env`

### Firebase Auth (Frontend)
- [ ] **Copy Firebase config** from Firebase Console → Project Settings → General → Your Apps → Web App
- [ ] **Create `frontend/.env`** from `frontend/.env.example`
- [ ] Fill in all `VITE_FIREBASE_*` values
- [ ] **Enable Auth providers** in Firebase Console → Authentication → Sign-in Method:
  - [ ] Email/Password
  - [ ] Google

### Frontend API URL
- [ ] **Set `VITE_API_BASE_URL`** in `frontend/.env`:
  - Local: `http://localhost:8080/api/v1`
  - Production (Cloud Run): `https://your-cloud-run-url/api/v1`

---

## 🗄️ Firestore Setup
- [ ] **Create Firestore database** — Firebase Console → Firestore → Create in production mode (or test mode for dev)
- [ ] **Deploy Firestore rules**: `firebase deploy --only firestore:rules`
- [ ] **Deploy Firestore indexes**: `firebase deploy --only firestore:indexes`
- [ ] **Deploy Storage rules**: `firebase deploy --only storage`

---

## 🐍 Backend Setup
- [ ] Create Python 3.11+ virtual environment:
  ```
  cd backend
  python -m venv venv
  venv\Scripts\activate  (Windows)
  pip install -r requirements.txt
  ```
- [ ] Copy `.env.example` to `.env`: `copy backend\.env.example backend\.env`
- [ ] Fill in all values in `backend/.env`
- [ ] Test backend: `uvicorn app.main:app --reload --port 8080`
- [ ] Verify health endpoint: `curl http://localhost:8080/api/v1/health`

---

## ⚛️ Frontend Setup
- [ ] Install dependencies: `cd frontend && npm install`
- [ ] Copy `.env.example` to `.env`: `copy frontend\.env.example frontend\.env`
- [ ] Fill in `VITE_FIREBASE_*` values
- [ ] Start dev server: `npm run dev`
- [ ] Verify app loads at http://localhost:5173

---

## 📊 Demo Data
- [ ] Download adult_income.csv (see `backend/demo_data/README.md`)
- [ ] Run seeder: `cd backend && python -m app.scripts.seed_demo`

---

## 🚀 Deployment (Cloud Run)
- [ ] Install Google Cloud CLI: cloud.google.com/sdk
- [ ] `gcloud auth login`
- [ ] `gcloud config set project YOUR_PROJECT_ID`
- [ ] Enable Cloud Build: `gcloud services enable cloudbuild.googleapis.com`
- [ ] Deploy: `gcloud builds submit --config infrastructure/cloudbuild.yaml`
- [ ] Set Cloud Run environment variables via Google Cloud Console or:
  ```
  gcloud run services update fairlens-api \
    --set-env-vars GEMINI_API_KEY=your_key,GCP_PROJECT_ID=your_project \
    --region us-central1
  ```
- [ ] Update `VITE_API_BASE_URL` in frontend `.env` with Cloud Run URL and rebuild

---

## ✅ Testing
- [ ] Run backend tests: `cd backend && pytest tests/ -v`
- [ ] Verify Gemini narration works (requires real `GEMINI_API_KEY`)
- [ ] Upload a CSV dataset and verify scan completes
- [ ] Upload a .pkl model and verify audit completes
- [ ] Generate a PDF report

---

## 📋 Status Tracking

| Task | Status | Notes |
|------|--------|-------|
| GCP Project created | ⬜ Pending | |
| Firebase enabled | ⬜ Pending | |
| Gemini API key | ⬜ Pending | |
| Backend running locally | ⬜ Pending | |
| Frontend running locally | ⬜ Pending | |
| Demo data seeded | ⬜ Pending | |
| Deployed to Cloud Run | ⬜ Pending | |
