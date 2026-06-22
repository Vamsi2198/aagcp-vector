# AAGCP-Vector API Deployment Summary

## 🚀 Quick Start

### Windows

```bash
run_api.bat
```

### Linux / Mac

```bash
bash run_api.sh
```

Then navigate to: **http://localhost:8000/docs**

---

## 📊 What You'll See in Deployment

### 1. **API Server Starting**

```
Starting AAGCP-Vector API Server...

API will be available at: http://localhost:8000
Interactive Docs: http://localhost:8000/docs
```

### 2. **Interactive API Explorer** (at http://localhost:8000/docs)

- Real-time API documentation
- Try-it-out functionality for every endpoint
- Automatic request/response validation
- Beautiful Swagger UI interface

---

## 📋 The 10 Deployment Scenarios

When you deploy AAGCP-Vector, users will encounter these core scenarios:

### **Scenario 1: Ingest a Health Record**

**Input:**

```json
POST /ingest
{
  "doc_id": "patient_2024_001",
  "text": "Patient Priya Sharma, PAN ABCDE1234F, email priya.sharma@gmail.com, MRN-100871, diagnosed with Type 2 Diabetes with early nephropathy. Dr. Anil Kumar recommends SGLT2 inhibitor.",
  "person_lexicon": ["Priya Sharma", "Dr. Anil Kumar"]
}
```

**Output:**

```json
{
  "success": true,
  "doc_id": "patient_2024_001",
  "pii_detected": 5,
  "entities": [
    {
      "type": "PERSON",
      "value": "Priya Sharma",
      "confidence": 0.99
    },
    {
      "type": "PAN",
      "value": "ABCDE1234F",
      "confidence": 0.97
    },
    {
      "type": "EMAIL",
      "value": "priya.sharma@gmail.com",
      "confidence": 0.98
    },
    {
      "type": "MRN",
      "value": "100871",
      "confidence": 0.95
    }
  ],
  "risk_score": 1.0,
  "data_subject": "Priya Sharma",
  "masked_text": "Patient <PERSON_abc123>, PAN <PAN_def456>, email <EMAIL_ghi789>, MRN <MRN_jkl012>, diagnosed with Type 2 Diabetes with early nephropathy. Dr. <PERSON_xyz789> recommends SGLT2 inhibitor.",
  "embedding_similarity": 0.768,
  "executed": true,
  "phases": [
    "OBSERVE: 5 PII entities (PERSON, PAN, EMAIL, MRN)",
    "ANALYZE: risk=1.00, subject=Priya Sharma",
    "PLAN: 5 tokens minted, strategy=pseudonym_vault",
    "SIMULATE: leaks raw=5 masked=0, similarity=0.768",
    "EXECUTE: masked embedding committed",
    "LEARN: audit chained"
  ]
}
```

**What Happened:**

- ✅ 5 PII entities automatically detected
- ✅ Deterministic tokens assigned (`<PERSON_abc123>`, `<PAN_def456>`, etc.)
- ✅ Raw embedding simulated vs masked embedding compared (76.8% semantic similarity preserved)
- ✅ Document committed to vector space **in masked form only**
- ✅ Raw text discarded permanently
- ✅ Audit record chained cryptographically

---

### **Scenario 2: Query as Analyst (All PII Masked)**

**Input:**

```json
POST /query
{
  "role": "ANALYST_ROLE",
  "query": "patients diagnosed with diabetes",
  "top_k": 5
}
```

**Output:**

```json
{
  "success": true,
  "query": "patients diagnosed with diabetes",
  "role": "ANALYST_ROLE",
  "total_results": 2,
  "results": [
    {
      "doc_id": "patient_2024_001",
      "score": 0.4884,
      "text": "Patient <PERSON_abc123>, PAN <PAN_def456>, email <EMAIL_ghi789>, MRN <MRN_jkl012>, diagnosed with Type 2 Diabetes with early nephropathy. Dr. <PERSON_xyz789> recommends SGLT2 inhibitor.",
      "pii_status": "masked"
    }
  ]
}
```

**What the Analyst Sees:**

- ✅ Search results they can use for research
- ✅ ALL PII completely hidden (names, emails, IDs masked with tokens)
- ✅ Semantic search still works (same document found by query meaning)
- ❌ Cannot see patient names, contact info, or identifiers

**Example Use Case:**

> Data analyst queries: "Which patients have early nephropathy?"
> Results show symptoms and treatments (visible) but hide patient identities (masked)

---

### **Scenario 3: Query as HR Role (Names Unmasked, IDs Masked)**

**Input:**

```json
POST /query
{
  "role": "HR_ROLE",
  "query": "patients diagnosed with diabetes",
  "top_k": 5
}
```

**Output:**

```json
{
  "results": [
    {
      "doc_id": "patient_2024_001",
      "text": "Patient Priya Sharma, PAN <PAN_def456>, email <EMAIL_ghi789>, MRN <MRN_jkl012>, diagnosed with Type 2 Diabetes with early nephropathy. Dr. Anil Kumar recommends SGLT2 inhibitor.",
      "pii_status": "partially_masked"
    }
  ]
}
```

**What HR Sees:**

- ✅ Patient names (for contact/benefits purposes)
- ✅ Doctor names (for insurance claims)
- ❌ PAN numbers, emails, MRN still masked (not needed for HR)

---

### **Scenario 4: Query as Admin (Full Access, Unmasked)**

**Input:**

```json
POST /query
{
  "role": "ADMIN",
  "query": "patients diagnosed with diabetes",
  "top_k": 5
}
```

**Output:**

```json
{
  "results": [
    {
      "doc_id": "patient_2024_001",
      "text": "Patient Priya Sharma, PAN ABCDE1234F, email priya.sharma@gmail.com, MRN-100871, diagnosed with Type 2 Diabetes with early nephropathy. Dr. Anil Kumar recommends SGLT2 inhibitor.",
      "pii_status": "unmasked"
    }
  ]
}
```

**What Admin Sees:**

- ✅ Complete original data
- ✅ All PII visible (names, IDs, emails, phone numbers)
- ✅ Full audit trail showing who accessed what

**Example Use Case:**

> Database administrator debugging a patient record issue
> Compliance officer generating a full audit report

---

### **Scenario 5: Query as Public (Access Denied)**

**Input:**

```json
POST /query
{
  "role": "PUBLIC",
  "query": "patients diagnosed with diabetes",
  "top_k": 5
}
```

**Output:**

```json
{
  "success": false,
  "error": "HTTP 403 Forbidden",
  "message": "Access denied: PUBLIC role not permitted for collection"
}
```

**What Public Gets:**

- ❌ No results
- ❌ No error messages revealing data
- ✅ Clean access denial

---

### **Scenario 6: GDPR Erasure (Right to be Forgotten)**

**Input:**

```json
POST /erase
{
  "subject_name": "Priya Sharma",
  "requester": "dpo@hospital.example",
  "reason": "GDPR Article 17 Right to be Forgotten"
}
```

**Output:**

```json
{
  "success": true,
  "subject": "Priya Sharma",
  "certificate_id": "18525ed0-32e6-4698-8f59-b76c11037d2d",
  "reason": "GDPR Article 17 Right to be Forgotten",
  "tokens_shredded": 5,
  "vectors_reembedded": 0,
  "vectors_deleted": 0,
  "timestamp": "2026-06-22T14:30:45Z",
  "audit_hash": "257ce3bed073268a...",
  "audit_valid": true,
  "message": "Subject permanently anonymized via crypto-shred. All vectors referencing subject now show [ERASED-GDPR]."
}
```

**What Happened:**

- ✅ All 5 pseudonym tokens for Priya Sharma deleted from vault
- ✅ INSTANT anonymization of ALL vectors referencing her
- ✅ Zero vectors re-embedded (efficient!)
- ✅ Zero vectors deleted (no gaps in vector space)
- ✅ Erasure certificate issued for legal compliance
- ✅ Audit hash cryptographically chained

**After Erasure:**

```
Query "patients diagnosed with diabetes" as ADMIN returns:
"Patient [ERASED-GDPR], PAN [ERASED-GDPR], email [ERASED-GDPR], MRN [ERASED-GDPR], diagnosed with Type 2 Diabetes..."
```

**Even admins cannot recover the original data — it's permanently anonymized.**

---

### **Scenario 7: View Governance Statistics**

**Input:**

```
GET /stats
```

**Output:**

```json
{
  "success": true,
  "documents_ingested": 125,
  "documents_blocked": 3,
  "total_queries": 1847,
  "pii_leak_points_prevented": 2340,
  "gdpr_erasures": 2,
  "audit_chain_valid": true,
  "policy_version": "2026.06.12",
  "collection": "healthcare_records",
  "embedder_dim": 512
}
```

**Metrics Visible:**

- How many documents processed
- How many PII leak points were prevented
- Number of GDPR erasures completed
- Audit integrity status
- Embedding quality (dimension)

---

### **Scenario 8: View Active Policy**

**Input:**

```
GET /policy
```

**Output:**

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
        "reason": "unauthorized"
      }
    }
  }
}
```

**Policy Enforcement:**

- Define which roles can access vectors
- Define what PII each role sees
- Enforcement happens at **query time** (not ingest time)
- Can be updated without re-ingesting data

---

### **Scenario 9: Audit Trail (Cryptographically Chained)**

**Input:**

```
GET /audit?limit=20
```

**Output:**

```json
{
  "success": true,
  "total_records": 847,
  "chain_valid": true,
  "records": [
    {
      "timestamp": "2026-06-22T14:20:00Z",
      "action": "INGEST",
      "doc_id": "patient_2024_001",
      "subject": "Priya Sharma",
      "pii_entities": 5,
      "risk": 1.0,
      "executed": true,
      "record_hash": "abc123def456...",
      "prev_hash": "def456ghi789...",
      "tamper_proof": true
    },
    {
      "timestamp": "2026-06-22T14:22:30Z",
      "action": "QUERY",
      "query": "patients with diabetes",
      "role": "ANALYST_ROLE",
      "results_returned": 2,
      "record_hash": "def456ghi789...",
      "prev_hash": "abc123def456...",
      "tamper_proof": true
    },
    {
      "timestamp": "2026-06-22T14:30:45Z",
      "action": "ERASE",
      "subject": "Priya Sharma",
      "tokens_shredded": 5,
      "requester": "dpo@hospital.example",
      "certificate_id": "18525ed0-32e6-4698-8f59-b76c11037d2d",
      "record_hash": "ghi789jkl012...",
      "prev_hash": "def456ghi789...",
      "tamper_proof": true
    }
  ]
}
```

**Audit Features:**

- Every operation logged (ingest, query, erase)
- Cryptographic chain prevents tampering
- `tamper_proof: true` on every record = chain is valid
- Can detect modifications (chain breaks if record altered)

---

### **Scenario 10: Natural Language Commands**

**Input:**

```json
POST /nl-command
{
  "command": "mask pii in health_records for analyst roles"
}
```

**Output:**

```json
{
  "success": true,
  "command": "mask pii in health_records for analyst roles",
  "message": "ANALYST_ROLE now sees masked tokens in health_records.",
  "action_taken": "policy_update"
}
```

**Commands Supported:**

- `"mask pii in health_records for analyst roles"`
- `"unmask pii in health_records for compliance roles"`
- `"as ANALYST_ROLE: patients with diabetes"` (query as specific role)
- `"verify audit"` (check audit chain integrity)

---

## 🎯 Example Workflow: Multi-Role Healthcare System

### Day 1: Ingest Phase

```
Hospital admin ingests 500 patient records.
- 2,340 PII entities detected
- All masked before embedding
- 500 vectors in database, 0 raw PII in vector space
```

### Day 2: Research

```
Analyst queries: "patients with early nephropathy"
- Sees 45 results with symptoms, treatments
- Cannot see patient names, contact info, IDs
- Can publish research without privacy concerns
```

### Day 3: Clinical Care

```
Clinician queries: "Patient Priya Sharma's records"
- Has ADMIN role (treating physician)
- Sees full unmasked data
- Can provide continuity of care
- Query logged in audit trail
```

### Day 4: Compliance Audit

```
Compliance officer queries: "All ANALYST_ROLE access"
- Reviews audit trail
- Confirms chain integrity
- Generates compliance report
- Shows what data each role accessed
```

### Day 5: GDPR Erasure

```
Patient Priya Sharma requests deletion.
- DPO executes: erase "Priya Sharma"
- 5 tokens cryptographically shredded
- All 12 vectors referencing her instantly anonymized
- Zero re-embedding, zero vector deletion
- Erasure certificate issued
- Compliance documented
```

---

## 📈 Deployment Success Indicators

Run `test_api.py` to see these:

```
✓ Health Check — API responding
✓ Document Ingestion — PII detection working
✓ Query as ANALYST_ROLE — Masked results returned
✓ Query as ADMIN — Unmasked results returned
✓ Query as PUBLIC — Access correctly denied
✓ Statistics — Governance metrics displayed
✓ Active Policy — Role policy retrieved
✓ Audit Trail — Chain integrity verified
✓ Batch Ingestion — 2 documents processed
✓ NL Commands — Governance commands working

🎉 All tests passed! API is ready for deployment.
```

---

## 🔐 Security Model

### What's Protected:

1. **In Ingestion:**
   - Raw PII replaced with tokens before embedding
   - Raw text discarded immediately
   - Simulation pre-gates every document

2. **In Storage:**
   - Vectors contain only masked tokens
   - No raw PII in vector database
   - Pseudonym vault stores token ↔ value mappings

3. **In Retrieval:**
   - Role policy decides what gets unmasked
   - ANALYST sees tokens
   - ADMIN sees original values
   - PUBLIC gets nothing

4. **In Deletion:**
   - GDPR erasure = vault key deletion
   - No vector operations needed
   - Instant anonymization
   - Cryptographic proof

---

## 🚀 Production Deployment Options

### Option 1: Docker

```bash
docker build -t aagcp-api .
docker run -p 8000:8000 aagcp-api
```

### Option 2: Kubernetes

```bash
kubectl apply -f k8s-deployment.yaml
```

### Option 3: AWS Lambda (Serverless)

```bash
sam build
sam deploy
```

### Option 4: Traditional VM

```bash
pip install -r requirements-api.txt
nohup uvicorn api:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &
```

---

## 📞 Support & Troubleshooting

### API won't start?

1. Check Python 3.9+ installed: `python --version`
2. Install dependencies: `pip install -r requirements-api.txt`
3. Check port 8000 is free: `lsof -i :8000`

### Tests failing?

1. Ensure API is running: `GET /health` returns 200
2. Check network connectivity
3. Verify request JSON format

### Audit chain broken?

1. Clean state: `rm -rf api_data/`
2. Restart server
3. Re-ingest documents

---

## 📚 Next Steps

1. **Explore API Docs** → http://localhost:8000/docs
2. **Run Test Suite** → `python test_api.py`
3. **Deploy to Production** → Choose deployment option above
4. **Integrate with Your Vector DB** → Swap adapter (Pinecone/Qdrant/etc.)
5. **Enable TLS & Auth** → Add SSL + API keys for security
6. **Monitor Metrics** → Set up Prometheus/Grafana

---

**AAGCP-Vector API: PII Governance for Vector Databases** ✅
