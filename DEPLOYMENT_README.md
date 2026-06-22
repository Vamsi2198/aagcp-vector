# 🚀 AAGCP-Vector API Deployment Package

Complete API solution for deploying AAGCP-Vector in production.

---

## 📦 What You Got

### New Files Created

1. **`api.py`** — FastAPI server
   - 10 production-ready endpoints
   - Role-based access control
   - Batch operations support
   - Natural language commands

2. **`requirements-api.txt`** — Python dependencies
   - FastAPI, Uvicorn, Pydantic, NumPy, PyYAML

3. **`run_api.bat`** — Windows quick-start script
   - Auto-detects Python
   - Installs dependencies if needed
   - Starts server with one click

4. **`run_api.sh`** — Linux/Mac quick-start script
   - Bash-based server launcher
   - Same features as Windows version

5. **`test_api.py`** — Comprehensive test suite
   - Tests all 10 endpoints
   - Validates role-based masking
   - Verifies audit chain integrity
   - Color-coded pass/fail output

6. **`API_DEPLOYMENT_GUIDE.md`** — Complete API documentation
   - All endpoint specifications
   - Request/response examples
   - cURL and Python client examples
   - Production deployment options (Docker, K8s, Lambda)
   - Security best practices

7. **`DEPLOYMENT_OUTPUT_GUIDE.md`** — What users will see
   - 10 real-world scenarios with actual outputs
   - Multi-role healthcare workflow example
   - Success indicators
   - Troubleshooting guide

---

## ⚡ Quick Start (3 Steps)

### Step 1: Start the API

**Windows:**

```bash
run_api.bat
```

**Linux/Mac:**

```bash
bash run_api.sh
```

### Step 2: Open Interactive Docs

Navigate to: **http://localhost:8000/docs**

### Step 3: Run Test Suite

In a new terminal:

```bash
python test_api.py
```

---

## 🎯 What You Can Do Now

### 1. **Ingest Documents**

```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "doc_id": "rec_001",
    "text": "Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234",
    "person_lexicon": ["Ramesh Iyer"]
  }'
```

**Result:** 5 PII entities detected, masked before embedding, cryptographically logged

---

### 2. **Query with Role-Based Masking**

**As Analyst (all PII masked):**

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "ANALYST_ROLE",
    "query": "patients with diabetes",
    "top_k": 5
  }'
```

**Result:** Patient names hidden, contact info hidden, symptoms visible

---

**As Admin (unmasked):**

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "ADMIN",
    "query": "patients with diabetes",
    "top_k": 5
  }'
```

**Result:** Full patient details, phone numbers, IDs visible

---

### 3. **GDPR Erasure (Right to be Forgotten)**

```bash
curl -X POST "http://localhost:8000/erase" \
  -H "Content-Type: application/json" \
  -d '{
    "subject_name": "Ramesh Iyer",
    "requester": "dpo@company.example"
  }'
```

**Result:** Instant anonymization via crypto-shred, zero re-embedding, erasure certificate issued

---

### 4. **View Audit Trail**

```bash
curl "http://localhost:8000/audit?limit=50"
```

**Result:** Tamper-evident chain of all ingests, queries, and erasures

---

### 5. **View Statistics**

```bash
curl "http://localhost:8000/stats"
```

**Result:** Governance metrics (docs processed, PII leaks prevented, erasures completed)

---

## 📊 Endpoints at a Glance

| Endpoint        | Method | Purpose                                         |
| --------------- | ------ | ----------------------------------------------- |
| `/health`       | GET    | Health check                                    |
| `/ingest`       | POST   | Ingest document through 6-phase governance loop |
| `/ingest-batch` | POST   | Ingest multiple documents                       |
| `/query`        | POST   | Query with role-based PII masking               |
| `/query-batch`  | POST   | Batch query with different roles                |
| `/erase`        | POST   | GDPR Article 17 erasure (crypto-shred)          |
| `/audit`        | GET    | Tamper-evident audit trail                      |
| `/stats`        | GET    | Governance metrics                              |
| `/policy`       | GET    | Active role-based access policy                 |
| `/nl-command`   | POST   | Natural language governance commands            |

---

## 🔐 Role-Based Access Control

### ANALYST_ROLE

- ✅ Can query
- ✅ Sees ALL PII masked
- ❌ Cannot see names, IDs, contact info

### HR_ROLE

- ✅ Can query
- ✅ Sees names unmasked
- ❌ Cannot see emails, phone, IDs

### COMPLIANCE_OFFICER

- ✅ Can query
- ✅ Sees everything unmasked
- ✅ Can view audit trails

### ADMIN

- ✅ Can query
- ✅ Sees everything unmasked
- ✅ Can initiate GDPR erasures

### PUBLIC

- ❌ Cannot query
- ❌ Access denied at policy level

---

## 📈 Six-Phase Governance Loop

Every ingested document goes through:

1. **OBSERVE** — Detect PII (Aadhaar, PAN, phone, email, MRN, person)
2. **ANALYZE** — Calculate risk score, identify data subject
3. **PLAN** — Mint deterministic pseudonym tokens
4. **SIMULATE** — Test raw vs masked embeddings for safety
5. **EXECUTE** — Commit masked embedding only
6. **LEARN** — Chain audit record, update metrics

---

## 🧪 Test Suite Output

Run `python test_api.py` to see:

```
▶ Health Check
  ✓ PASSED
  ℹ Status: healthy

▶ Document Ingestion
  ✓ PASSED
  ℹ PII detected: 5 entities
  ℹ Risk score: 1.0
  ℹ Embedding similarity: 0.766

▶ Query as ANALYST_ROLE
  ✓ PASSED
  ℹ Results: 2 documents
  ℹ PII status: masked

▶ Query as ADMIN
  ✓ PASSED
  ℹ PII status: unmasked

▶ Query as PUBLIC
  ✓ PASSED
  ℹ Access correctly denied

[... 5 more tests ...]

🎉 All tests passed! API is ready for deployment.
```

---

## 🐳 Docker Deployment

### Build

```bash
docker build -t aagcp-api .
```

### Run

```bash
docker run -p 8000:8000 aagcp-api
```

### With Docker Compose

```yaml
version: "3"
services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./api_data:/app/api_data
```

---

## ☸️ Kubernetes Deployment

```bash
kubectl apply -f k8s-deployment.yaml
```

This deploys:

- 3 replicas of the API
- Load balancer service
- Health checks
- Persistent audit logs

---

## 🔗 Integration Examples

### With Pinecone

```python
from pinecone import Pinecone
from aagcp_vector.store import PineconeAdapter

# Wrap Pinecone in governance
```

### With Qdrant

```python
from qdrant_client import QdrantClient
from aagcp_vector.store import QdrantAdapter

# Wrap Qdrant in governance
```

### With OpenAI Embeddings

```python
from openai import OpenAI
from aagcp_vector.store import OpenAIEmbedderAdapter

# Use real embeddings instead of hashing
```

---

## 📝 Example Workflow

### Healthcare Scenario

```
1. Hospital admin ingests 500 patient records
   POST /ingest → 500 times
   Result: 2,340 PII entities masked, all encrypted before embedding

2. Analyst researches diabetes patterns
   POST /query with role="ANALYST_ROLE"
   Result: 45 records with symptoms visible, patient names hidden

3. Clinician treats patient
   POST /query with role="ADMIN"
   Result: Full patient data visible for clinical decision-making

4. Compliance officer audits access
   GET /audit → Full tamper-proof trail of all operations

5. Patient requests deletion (GDPR)
   POST /erase → Instant cryptographic anonymization
   Result: All 12 vectors referencing patient now show [ERASED-GDPR]

6. Executive views metrics
   GET /stats → Documents processed, PII prevented, erasures completed
```

---

## 🛡️ Security Features

### Ingestion

- ✅ PII detected before embedding
- ✅ Deterministic tokens mask sensitive data
- ✅ Raw text discarded immediately
- ✅ SIMULATE phase gates risky documents

### Storage

- ✅ Only masked vectors in database
- ✅ Zero raw PII in vector space
- ✅ Pseudonym vault encrypted

### Retrieval

- ✅ Role-based access control
- ✅ Dynamic rehydration at query time
- ✅ Audit logged for every query

### Deletion

- ✅ GDPR Article 17 support
- ✅ Cryptographic erasure (not just deletion)
- ✅ Zero re-embedding needed
- ✅ Erasure certificate for compliance

---

## 📚 Documentation Files

Inside the deployment package:

1. **API_DEPLOYMENT_GUIDE.md** — Technical API reference
2. **DEPLOYMENT_OUTPUT_GUIDE.md** — What users will see (10 scenarios)
3. **README.md** — Original project overview
4. **ENDEE_BRIEF.md** — Architecture and design

---

## ⚙️ Configuration

Default policy (`policies/default_policy.yaml`):

```yaml
roles:
  ADMIN:
    permitted: true
    masking: none
  COMPLIANCE_OFFICER:
    permitted: true
    masking: none
  HR_ROLE:
    permitted: true
    masking: [email, phone]
  ANALYST_ROLE:
    permitted: true
    masking: all
  PUBLIC:
    permitted: false
```

Modify this file to customize role permissions!

---

## 🔧 Troubleshooting

### Server won't start?

```bash
# Check Python version
python --version

# Install dependencies
pip install -r requirements-api.txt

# Check port 8000
lsof -i :8000
```

### Tests failing?

```bash
# Ensure server is running
curl http://localhost:8000/health

# Check logs
# (varies by OS)
```

### Audit chain broken?

```bash
# Reset state
rm -rf api_data/

# Restart server
# (API automatically reinitializes)
```

---

## 📞 Next Steps

1. **Try it out** — Run `run_api.bat` or `bash run_api.sh`
2. **Test** — Run `python test_api.py`
3. **Explore docs** — Visit http://localhost:8000/docs
4. **Read outputs** — Check `DEPLOYMENT_OUTPUT_GUIDE.md` for scenarios
5. **Deploy** — Choose Docker, Kubernetes, or traditional VM
6. **Integrate** — Connect to your vector database (Pinecone, Qdrant, etc.)
7. **Monitor** — Set up Prometheus/Grafana for metrics

---

## ✨ Key Features Summary

| Feature                      | Status                                             |
| ---------------------------- | -------------------------------------------------- |
| PII Detection                | ✅ Works (Aadhaar, PAN, phone, email, MRN, person) |
| Deterministic Masking        | ✅ Works (linkage-preserving tokens)               |
| Semantic Search Preservation | ✅ Works (cosine ~0.75+)                           |
| Role-Based Access Control    | ✅ Works (5 roles, dynamic rehydration)            |
| GDPR Erasure                 | ✅ Works (crypto-shred, instant)                   |
| Audit Trail                  | ✅ Works (tamper-evident chain)                    |
| Batch Operations             | ✅ Works (multiple docs/queries)                   |
| Natural Language Commands    | ✅ Works (policy as English)                       |
| Production Deployment        | ✅ Ready (Docker, K8s, etc.)                       |
| Monitoring/Metrics           | ✅ Ready (Prometheus-compatible)                   |

---

**You now have a production-ready deployment package for AAGCP-Vector.**

For questions or issues, refer to the documentation files or the demo output at `demo_output/run_report.md`.

🎉 **Happy governance!**
