# FairLens — Changes Needed After MVP

> This file tracks every feature, improvement, and fix that is deferred to post-MVP.
> Update as you implement these items.

---

## 🔴 Critical (Must do before product launch)

### Security
- [ ] **Rate limiting** — Add `slowapi` rate limiting to all POST endpoints (especially `/scan` and `/audits`)
- [ ] **File validation** — Add server-side MIME type sniffing (not just extension check) to prevent malicious uploads
- [ ] **Input sanitization** — Sanitize all Gemini prompts to prevent prompt injection with user-controlled data
- [ ] **CORS hardening** — Replace `allow_origins=["*"]` in `main.py` with explicit allowed origin list
- [ ] **Signed URL rotation** — Implement automatic signed-URL refresh when URLs expire (currently 60 min)

### Data Quality
- [ ] **Separate train/test split** — Model auditing currently evaluates on training data; add a dedicated test set upload
- [ ] **Sample size guard** — Reject audits where any sensitive group has < 30 samples (add warning to API response)

---

## 🟡 High Priority (First sprint after MVP)

### Backend Features
- [ ] **User plan enforcement** — Implement `plan` field checks (free: 3 projects, 5 audits/month; pro: unlimited)
- [ ] **Async task queue** — Replace FastAPI `BackgroundTasks` with Celery + Redis or Cloud Tasks for reliability
- [ ] **Webhook support** — Emit webhook events on audit completion (for CI/CD integration)
- [ ] **Model version support** — Handle XGBoost, LightGBM, PyTorch models (not just sklearn)
- [ ] **Intersectional audit** — Extend to 3+ sensitive columns (currently limited to 2 for performance)
- [ ] **PSI monitoring** — Implement Population Stability Index computation in `utils/statistics.py`
- [ ] **Streaming responses** — Use Server-Sent Events (SSE) instead of polling for scan/audit progress

### Frontend Features
- [ ] **Mobile sidebar** — Implement collapsible mobile sidebar (hidden on small screens currently)
- [ ] **Dark mode** — Add dark mode toggle using Tailwind's `dark:` variants
- [ ] **Toast notifications** — Add react-hot-toast for success/error notification system
- [ ] **Report preview** — Add in-app PDF preview before download
- [ ] **Audit history** — Show all past audits for a project with pagination
- [ ] **Column picker UI** — Let users visually select sensitive columns from a column list (not free text)
- [ ] **Progress polling fix** — Replace Firestore listeners with SSE for large dataset scans

---

## 🟢 Nice to Have (v2.0)

### Features
- [ ] **Continuous monitoring dashboard** — Implement PSI charts and automatic re-audit scheduling
- [ ] **Multi-model comparison** — Compare fairness metrics across multiple model versions
- [ ] **Team collaboration** — Multiple owners per project, role-based access (ownerId → members array)
- [ ] **API key management** — Let users generate API keys to trigger audits from CI/CD pipelines
- [ ] **Custom LLM audit templates** — Let users write their own counterfactual prompt templates
- [ ] **Dataset versioning** — Track dataset lineage and compare scans across versions
- [ ] **Batch auditing** — Audit multiple models in a single queue job

### Infrastructure
- [ ] **Cloud Run min-instances** — Set `min-instances=1` to eliminate cold starts
- [ ] **GCS lifecycle rules** — Auto-delete old model/dataset files after 90 days
- [ ] **Cloud Armor** — Add WAF in front of Cloud Run for DDoS protection
- [ ] **Multi-region** — Deploy to `europe-west1` for EU AI Act compliance jurisdiction
- [ ] **VPC connector** — Run Cloud Run in a VPC if Firestore is private

### Integrations
- [ ] **Slack integration** — Send audit completion and alert notifications to Slack channels
- [ ] **GitHub Actions integration** — Provide a GitHub Action that audits a model on every PR
- [ ] **Hugging Face Hub** — Allow direct import of models from Hugging Face
- [ ] **Terraform IaC** — Replace manual GCP setup with Terraform configuration

---

## 🔧 Technical Debt

| Item | Location | Effort |
|------|----------|--------|
| Replace `require()` in `useGetDataset.ts` | `frontend/src/hooks/useDataset.ts` | Small |
| Add pagination to Firestore list queries | `services/firestore_repo.py` | Medium |
| Migrate HTML templates to WeasyPrint | `services/report_generator.py` | Medium |
| Add `httpx.AsyncClient` to all Gemini calls | `core/gemini.py` | Medium |
| Add OpenTelemetry tracing | `main.py` | Large |
| Split monolith into microservices | Entire backend | Very Large |
| Add Redis caching for repeated scans | `services/dataset_scanner.py` | Medium |
| Add Pydantic v2 model serialization | All schemas | Small |

---

## 📝 Known Limitations (Document in README)

1. **SHAP sampling**: SHAP explanations are computed on a 1,000-row sample for performance. Large datasets may show slightly different importance than full-data SHAP.
2. **AIF360 fallback**: If AIF360 mitigation fails (e.g., due to scipy version conflicts), a simple weight-based fallback is used.
3. **TextBlob language**: LLM audit sentiment analysis works best for English text only.
4. **Proxy detection threshold**: Only HIGH (≥0.5) and MEDIUM (≥0.3) proxy scores are reported. LOW-risk correlations are silently dropped.
5. **Model format**: Only scikit-learn pickle models are supported in MVP. XGBoost, LightGBM, and PyTorch are deferred.
6. **Report signed URLs**: Signed URLs expire in 60 minutes. There is auto-refresh on the Reports page but not for emailed links.
7. **Background task reliability**: FastAPI `BackgroundTasks` runs in-process; if the server crashes mid-scan, the task is lost. Use Cloud Tasks in production.

---

*Last updated: April 2026 — FairLens MVP v1.0*
