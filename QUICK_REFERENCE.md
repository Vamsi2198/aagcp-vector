# AAGCP-Vector API — Quick Reference Card

## 🚀 Start API (Choose One)

### Windows

```bash
run_api.bat
```

### Linux/Mac

```bash
bash run_api.sh
```

Then: **http://localhost:8000/docs**

---

## 🔌 Core Operations

### 1️⃣ Ingest Document

```bash
POST /ingest
{
  "doc_id": "rec_001",
  "text": "Patient name, Aadhaar 1234 5678 9012, phone +91 9876543210",
  "person_lexicon": ["Patient Name"]
}
```

**Result:** PII detected, masked, embedded

---

### 2️⃣ Query (Choose Role)

**Analyst (masked PII):**

```bash
POST /query
{
  "role": "ANALYST_ROLE",
  "query": "patients with diabetes",
  "top_k": 5
}
```

**Admin (full access):**

```bash
POST /query
{
  "role": "ADMIN",
  "query": "patients with diabetes",
  "top_k": 5
}
```

---

### 3️⃣ GDPR Erasure

```bash
POST /erase
{
  "subject_name": "John Doe",
  "requester": "dpo@company.example"
}
```

**Result:** Instant cryptographic anonymization

---

### 4️⃣ View Audit

```bash
GET /audit?limit=50
```

**Result:** Tamper-proof chain of all operations

---

### 5️⃣ View Stats

```bash
GET /stats
```

**Result:** Governance metrics

---

## 👥 Role Access Matrix

| Role               | Names | IDs | Phone | Email | Notes        |
| ------------------ | ----- | --- | ----- | ----- | ------------ |
| ADMIN              | ✅    | ✅  | ✅    | ✅    | Full access  |
| COMPLIANCE_OFFICER | ✅    | ✅  | ✅    | ✅    | Audit access |
| HR_ROLE            | ✅    | ❌  | ❌    | ❌    | Names only   |
| ANALYST_ROLE       | ❌    | ❌  | ❌    | ❌    | All masked   |
| PUBLIC             | ❌    | ❌  | ❌    | ❌    | Denied       |

---

## 📡 API Endpoints (10 Total)

```
GET  /health              → Server status
POST /ingest              → Ingest 1 document
POST /ingest-batch        → Ingest multiple
POST /query               → Query with role
POST /query-batch         → Batch query
POST /erase               → GDPR erasure
GET  /audit               → Audit log
GET  /stats               → Metrics
GET  /policy              → Active policy
POST /nl-command          → Natural language
```

---

## 🧪 Test Everything

```bash
python test_api.py
```

**Output:** ✓ Pass/Fail for all 10 endpoints

---

## 🔐 Six-Phase Loop

Every document:

1. **OBSERVE** — Detect PII
2. **ANALYZE** — Calculate risk
3. **PLAN** — Mint tokens
4. **SIMULATE** — Test safety
5. **EXECUTE** — Embed masked
6. **LEARN** — Audit log

---

## 🐍 Python Client Example

```python
import requests

api = "http://localhost:8000"

# Ingest
requests.post(f"{api}/ingest", json={
    "doc_id": "rec_001",
    "text": "Patient name, Aadhaar 1234 5678 9012",
    "person_lexicon": ["Patient name"]
})

# Query as analyst (masked)
requests.post(f"{api}/query", json={
    "role": "ANALYST_ROLE",
    "query": "patients with diabetes"
})

# Query as admin (unmasked)
requests.post(f"{api}/query", json={
    "role": "ADMIN",
    "query": "patients with diabetes"
})

# GDPR erasure
requests.post(f"{api}/erase", json={
    "subject_name": "John Doe",
    "requester": "dpo@example.com"
})
```

---

## 📊 Key Metrics

```
GET /stats shows:
- documents_ingested      → Total docs processed
- pii_leak_points_prevented → PII leaks blocked
- total_queries           → Queries executed
- gdpr_erasures           → Subjects erased
- audit_chain_valid       → Chain integrity
```

---

## ⚙️ Config: Role Permissions

Edit: `policies/default_policy.yaml`

```yaml
roles:
  ANALYST_ROLE:
    permitted: true
    masking: all # All PII masked
  HR_ROLE:
    permitted: true
    masking: [email, phone] # Only these masked
  ADMIN:
    permitted: true
    masking: none # Nothing masked
```

---

## 🚑 Emergency Fixes

### Port in use?

```bash
# Windows: Kill on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :8000
kill -9 <PID>
```

### Module not found?

```bash
pip install -r requirements-api.txt
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Audit chain broken?

```bash
rm -rf api_data/
# Restart API (reinitializes)
```

---

## 📡 Real-World Example

```
Step 1: INGEST
  POST /ingest
  → 5 PII entities detected
  → Masked before embedding
  → Audit logged

Step 2: QUERY as ANALYST
  POST /query (role=ANALYST_ROLE)
  → Sees symptoms, treatments
  → Names/IDs hidden

Step 3: QUERY as ADMIN
  POST /query (role=ADMIN)
  → Sees full patient details
  → All IDs visible
  → Query logged

Step 4: GDPR REQUEST
  POST /erase (subject=John Doe)
  → Instant anonymization
  → Certificate issued
  → No re-embedding needed

Step 5: AUDIT CHECK
  GET /audit
  → Chain intact, no tampering
  → GDPR compliance verified
```

---

## 🎯 Common Workflows

### For Data Scientists

```
1. POST /ingest (multiple records)
2. POST /query as ANALYST_ROLE
3. GET /stats (for paper)
```

### For Clinicians

```
1. POST /query as ADMIN
   (role='ADMIN' → full patient data)
2. GET /audit (compliance)
```

### For Compliance

```
1. GET /audit (all operations)
2. GET /stats (metrics)
3. POST /erase (GDPR requests)
```

---

## 📱 Quick Test

### Terminal 1: Start API

```bash
run_api.bat  # or bash run_api.sh
```

### Terminal 2: Run Tests

```bash
python test_api.py
```

### Terminal 3: Try It

```bash
curl http://localhost:8000/health
curl http://localhost:8000/stats
```

---

## 🚀 Deploy to Production

### Docker

```bash
docker build -t aagcp-api .
docker run -p 8000:8000 aagcp-api
```

### Kubernetes

```bash
kubectl apply -f k8s-deployment.yaml
```

### Traditional Server

```bash
pip install -r requirements-api.txt
uvicorn api:app --host 0.0.0.0 --port 8000
```

---

## 📚 Documentation

- **API_DEPLOYMENT_GUIDE.md** — Full API reference
- **DEPLOYMENT_OUTPUT_GUIDE.md** — What users see
- **DEPLOYMENT_README.md** — This package overview
- **README.md** — Project background

---

## ❓ Quick Help

**Q: Which role should a researcher use?**
A: `ANALYST_ROLE` (all PII masked)

**Q: How do I give a clinician patient data?**
A: Use `ADMIN` role (full access)

**Q: Can I GDPR erase a patient?**
A: Yes, `POST /erase` (instant, no re-embedding)

**Q: Is audit trail tamper-proof?**
A: Yes, cryptographic chain verified on every query

**Q: Can I change role permissions?**
A: Yes, edit `policies/default_policy.yaml`, restart API

---

## ✅ Deployment Checklist

- [ ] Install Python 3.9+
- [ ] Run `pip install -r requirements-api.txt`
- [ ] Start API (`run_api.bat` or `bash run_api.sh`)
- [ ] Open http://localhost:8000/docs
- [ ] Run `python test_api.py` (all tests pass)
- [ ] Read `DEPLOYMENT_OUTPUT_GUIDE.md` (understand outputs)
- [ ] Test one POST /ingest, GET /stats
- [ ] Deploy to production (Docker/K8s/VM)

---

**You're ready to deploy AAGCP-Vector! 🎉**

For full details, see: `DEPLOYMENT_README.md`
