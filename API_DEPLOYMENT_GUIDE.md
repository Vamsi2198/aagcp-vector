# AAGCP-Vector API Deployment Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements-api.txt
```

### 2. Start the API Server

```bash
cd /path/to/aagcp_vector_pkg
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

Server starts at: **http://localhost:8000**

Interactive docs: **http://localhost:8000/docs**
Alternative docs: **http://localhost:8000/redoc**

---

## API Endpoints

### 1. Health Check

```bash
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "plane": "VectorGovernanceControlPlane",
  "documents_ingested": 0,
  "audit_chain_valid": true
}
```

---

### 2. Ingest Document

```bash
POST /ingest
```

**Request Body:**

```json
{
  "doc_id": "rec_001",
  "text": "Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234, diagnosed with Type 2 Diabetes.",
  "person_lexicon": ["Ramesh Iyer", "Dr. Anil Kumar"]
}
```

**Response:**

```json
{
  "success": true,
  "doc_id": "rec_001",
  "pii_detected": 5,
  "entities": [
    {
      "type": "AADHAAR",
      "value": "4521 8834 9912",
      "confidence": 0.95
    },
    {
      "type": "IN_PHONE",
      "value": "+91 9845012345",
      "confidence": 0.9
    }
  ],
  "risk_score": 1.0,
  "data_subject": "Ramesh Iyer",
  "masked_text": "Patient <PERSON_xyz123>, Aadhaar <AADHAAR_abc456>, phone <IN_PHONE_def789>, MRN <MRN_ghi012>, diagnosed with Type 2 Diabetes.",
  "embedding_similarity": 0.766,
  "executed": true,
  "phases": [
    "OBSERVE: 5 PII entities (AADHAAR, IN_PHONE, MRN, PERSON)",
    "ANALYZE: risk=1.00, subject=Ramesh Iyer",
    "PLAN: 5 tokens minted, strategy=pseudonym_vault",
    "SIMULATE: leaks raw=5 masked=0, similarity=0.766",
    "EXECUTE: masked embedding committed",
    "LEARN: audit chained"
  ]
}
```

---

### 3. Query with Role-Based Masking

```bash
POST /query
```

**Request Body:**

```json
{
  "role": "ANALYST_ROLE",
  "query": "patients diagnosed with type 2 diabetes",
  "top_k": 5,
  "include_scores": true
}
```

**Response:**

```json
{
  "success": true,
  "query": "patients diagnosed with type 2 diabetes",
  "role": "ANALYST_ROLE",
  "total_results": 2,
  "results": [
    {
      "doc_id": "rec_001",
      "score": 0.4646,
      "text": "Patient <PERSON_087e146f>, Aadhaar <AADHAAR_abc456>, phone <IN_PHONE_def789>, MRN <MRN_ghi012>, diagnosed with Type 2 Diabetes.",
      "pii_status": "masked"
    },
    {
      "doc_id": "rec_002",
      "score": 0.4884,
      "text": "Patient <PERSON_088e146f>, PAN <PAN_212f1b90>, email <EMAIL_7de7483f>, MRN <MRN_60fe9d05>, diagnosed with Type 2 Diabetes.",
      "pii_status": "masked"
    }
  ]
}
```

**Same query as ADMIN (highest privilege):**

```json
{
  "role": "ADMIN",
  "query": "patients diagnosed with type 2 diabetes",
  "top_k": 5
}
```

Returns **unmasked** PII (full names, Aadhaar numbers, contact details).

**Access Denied Example:**

```json
{
  "success": false,
  "error": "Access denied: PUBLIC role not permitted for collection"
}
```

---

### 4. GDPR Erasure (Right to be Forgotten)

```bash
POST /erase
```

**Request Body:**

```json
{
  "subject_name": "Ramesh Iyer",
  "requester": "dpo@company.example",
  "reason": "GDPR Article 17 Right to be Forgotten"
}
```

**Response:**

```json
{
  "success": true,
  "subject": "Ramesh Iyer",
  "certificate_id": "18525ed0-32e6-4698-8f59-b76c11037d2d",
  "reason": "GDPR Article 17 Right to be Forgotten",
  "tokens_shredded": 4,
  "vectors_reembedded": 0,
  "vectors_deleted": 0,
  "timestamp": "2026-06-22T14:30:45Z",
  "audit_hash": "257ce3bed073268a...",
  "audit_valid": true,
  "message": "Subject permanently anonymized via crypto-shred. All vectors referencing subject now show [ERASED-GDPR]."
}
```

**After erasure, the same vector still exists but shows:**

```
"Patient [ERASED-GDPR], Aadhaar [ERASED-GDPR], phone [ERASED-GDPR], MRN [ERASED-GDPR], diagnosed with Type 2 Diabetes."
```

---

### 5. Audit Log

```bash
GET /audit?subject=Ramesh+Iyer&action=ingest&limit=50
```

**Response:**

```json
{
  "success": true,
  "total_records": 6,
  "chain_valid": true,
  "records": [
    {
      "phase": "INGEST",
      "doc_id": "rec_001",
      "subject": "Ramesh Iyer",
      "pii_found": 5,
      "timestamp": "2026-06-22T14:20:00Z",
      "hash": "abc123...",
      "prev_hash": "def456..."
    },
    ...
  ]
}
```

---

### 6. Statistics & Metrics

```bash
GET /stats
```

**Response:**

```json
{
  "success": true,
  "documents_ingested": 6,
  "documents_blocked": 0,
  "total_queries": 4,
  "pii_leak_points_prevented": 28,
  "gdpr_erasures": 1,
  "audit_chain_valid": true,
  "policy_version": "2026.06.12",
  "collection": "api_collection",
  "embedder_dim": 512
}
```

---

### 7. Active Policy

```bash
GET /policy
```

**Response:**

```json
{
  "success": true,
  "version": "2026.06.12",
  "policy": {
    "roles": {
      "ADMIN": {
        "permitted": true,
        "masking": "none"
      },
      "COMPLIANCE_OFFICER": {
        "permitted": true,
        "masking": "none"
      },
      "HR_ROLE": {
        "permitted": true,
        "masking": ["email", "phone"]
      },
      "ANALYST_ROLE": {
        "permitted": true,
        "masking": "all"
      },
      "PUBLIC": {
        "permitted": false,
        "reason": "not_authorized"
      }
    }
  }
}
```

---

### 8. Natural Language Commands

```bash
POST /nl-command
```

**Request:**

```json
{
  "command": "mask pii in health_records for analyst roles"
}
```

**Response:**

```json
{
  "success": true,
  "command": "mask pii in health_records for analyst roles",
  "message": "ANALYST_ROLE now sees masked tokens in health_records.",
  "action_taken": "policy_update"
}
```

---

### 9. Batch Ingest

```bash
POST /ingest-batch
```

**Request:**

```json
[
  {
    "doc_id": "rec_001",
    "text": "Patient Ramesh Iyer...",
    "person_lexicon": ["Ramesh Iyer"]
  },
  {
    "doc_id": "rec_002",
    "text": "Patient Priya Sharma...",
    "person_lexicon": ["Priya Sharma"]
  }
]
```

---

### 10. Batch Query

```bash
POST /query-batch
```

**Request:**

```json
[
  {
    "role": "ANALYST_ROLE",
    "query": "patients with diabetes",
    "top_k": 3
  },
  {
    "role": "ADMIN",
    "query": "patients with diabetes",
    "top_k": 3
  }
]
```

---

## Python Client Example

```python
import requests

API_URL = "http://localhost:8000"

# Ingest a document
response = requests.post(f"{API_URL}/ingest", json={
    "doc_id": "rec_001",
    "text": "Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234",
    "person_lexicon": ["Ramesh Iyer"]
})
print(response.json())

# Query as analyst
response = requests.post(f"{API_URL}/query", json={
    "role": "ANALYST_ROLE",
    "query": "patients with diabetes",
    "top_k": 5
})
print(response.json())

# Query as admin (unmasked)
response = requests.post(f"{API_URL}/query", json={
    "role": "ADMIN",
    "query": "patients with diabetes",
    "top_k": 5
})
print(response.json())

# GDPR erasure
response = requests.post(f"{API_URL}/erase", json={
    "subject_name": "Ramesh Iyer",
    "requester": "dpo@company.example"
})
print(response.json())

# Get audit log
response = requests.get(f"{API_URL}/audit?limit=20")
print(response.json())

# Get stats
response = requests.get(f"{API_URL}/stats")
print(response.json())
```

---

## cURL Examples

### Ingest

```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "doc_id": "rec_001",
    "text": "Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234",
    "person_lexicon": ["Ramesh Iyer"]
  }'
```

### Query as Analyst (Masked)

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "ANALYST_ROLE",
    "query": "patients with diabetes",
    "top_k": 5
  }'
```

### Query as Admin (Unmasked)

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "ADMIN",
    "query": "patients with diabetes",
    "top_k": 5
  }'
```

### GDPR Erasure

```bash
curl -X POST "http://localhost:8000/erase" \
  -H "Content-Type: application/json" \
  -d '{
    "subject_name": "Ramesh Iyer",
    "requester": "dpo@company.example"
  }'
```

### Get Statistics

```bash
curl "http://localhost:8000/stats"
```

### Get Audit Log

```bash
curl "http://localhost:8000/audit?limit=50"
```

---

## Production Deployment

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t aagcp-vector-api .
docker run -p 8000:8000 aagcp-vector-api
```

### Kubernetes Deployment

Create `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aagcp-vector-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: aagcp-vector-api
  template:
    metadata:
      labels:
        app: aagcp-vector-api
    spec:
      containers:
        - name: api
          image: aagcp-vector-api:latest
          ports:
            - containerPort: 8000
          env:
            - name: WORKERS
              value: "4"
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: aagcp-vector-api
spec:
  selector:
    app: aagcp-vector-api
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer
```

Deploy:

```bash
kubectl apply -f k8s-deployment.yaml
```

---

## Integration Points

### Pinecone

```python
from pinecone import Pinecone
from aagcp_vector.store import PineconeAdapter

# Wrap Pinecone in governance
```

### Qdrant

```python
from qdrant_client import QdrantClient
from aagcp_vector.store import QdrantAdapter

# Wrap Qdrant in governance
```

### OpenAI Embeddings

```python
from openai import OpenAI
from aagcp_vector.store import OpenAIEmbedderAdapter

# Replace HashingEmbedder with production embeddings
```

---

## Monitoring & Logging

### Prometheus Metrics

Configure with:

```python
from prometheus_client import Counter, Histogram

pii_detections = Counter('aagcp_pii_detected', 'PII entities detected')
query_latency = Histogram('aagcp_query_seconds', 'Query latency')
```

### Audit Trail

Every operation is logged to `api_data/audit.jsonl`
Audit chain is cryptographically verified on every query.

---

## Security Best Practices

1. **API Key Authentication** (add to production):

```python
from fastapi import Depends, Security
from fastapi.security import APIKeyCookie

api_key = APIKeyCookie(name="api_key")
```

2. **TLS/HTTPS**: Deploy behind nginx/load balancer with SSL

3. **Rate Limiting**:

```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
```

4. **CORS Configuration**:

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allowed_origins=["https://trusted-domain.com"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

---

## Troubleshooting

### Port Already in Use

```bash
lsof -i :8000
kill -9 <PID>
# Or use different port:
uvicorn api:app --port 8001
```

### Module Not Found

```bash
pip install -r requirements-api.txt
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Audit Chain Invalid

```bash
# Clean state:
rm -rf api_data/
# Restart server
```

---

## Support

For issues, questions, or feature requests, contact the AAGCP team.
