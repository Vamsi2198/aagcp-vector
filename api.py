#!/usr/bin/env python3
"""
AAGCP-Vector API Server

Deployment-ready FastAPI endpoints for PII governance in vector space.
Run: uvicorn api:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional, List
from pathlib import Path
import sys
import json
import os

sys.path.insert(0, str(Path(__file__).parent))

from aagcp_vector.pii import PIIDetector
from aagcp_vector.vault import PseudonymVault
from aagcp_vector.store import HashingEmbedder, InMemoryVectorStore
from aagcp_vector.policy import PolicyEngine, AuditChain
from aagcp_vector.control_plane import VectorGovernanceControlPlane

# ── Initialize FastAPI ────────────────────────────────────────────────

app = FastAPI(
    title="AAGCP-Vector API",
    description="PII Governance for Vector Databases",
    version="1.0.0"
)

# ── Initialize AAGCP Control Plane ────────────────────────────────────

DATA_DIR = Path(__file__).parent / "api_data"
DATA_DIR.mkdir(exist_ok=True)

# Clean up old state if needed
for f in ["vault.json", "audit.jsonl"]:
    p = DATA_DIR / f
    if p.exists():
        p.unlink()

plane = VectorGovernanceControlPlane(
    embedder=HashingEmbedder(dim=512),
    store=InMemoryVectorStore(),
    vault=PseudonymVault(str(DATA_DIR / "vault.json")),
    policy=PolicyEngine(str(Path(__file__).parent / "policies" / "default_policy.yaml")),
    audit=AuditChain(str(DATA_DIR / "audit.jsonl")),
    collection="api_collection",
)

# ── Request/Response Models ───────────────────────────────────────────

class IngestRequest(BaseModel):
    doc_id: str
    text: str
    person_lexicon: Optional[List[str]] = None

class QueryRequest(BaseModel):
    role: str
    query: str
    top_k: int = 5
    include_scores: bool = True

class EraseRequest(BaseModel):
    subject_name: str
    requester: str
    reason: Optional[str] = None

class PolicyCommandRequest(BaseModel):
    command: str

# ── Health Check ──────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "plane": "VectorGovernanceControlPlane",
        "documents_ingested": plane.stats["ingested"],
        "audit_chain_valid": plane.audit.verify()
    }

# ── INGEST ENDPOINT ───────────────────────────────────────────────────

@app.post("/ingest")
async def ingest_document(request: IngestRequest):
    """
    Ingest a document through the six-phase governance loop.
    
    Returns:
    - doc_id: Document ID
    - findings: Detected PII entities
    - risk_score: Governance risk score
    - subject: Identified data subject
    - masked_text: PII-masked version
    - sim_rank_overlap: Raw↔masked embedding similarity
    - executed: Whether document was committed
    - phases: Trace through all six phases
    """
    try:
        report = plane.ingest(
            request.doc_id,
            request.text,
            person_lexicon=request.person_lexicon
        )
        
        return {
            "success": True,
            "doc_id": report.doc_id,
            "pii_detected": len(report.findings),
            "entities": [
                {
                    "type": f.entity_type,
                    "value": f.value,
                    "confidence": f.confidence
                }
                for f in report.findings
            ],
            "risk_score": report.risk_score,
            "data_subject": report.subject,
            "masked_text": report.masked_text,
            "embedding_similarity": report.sim_rank_overlap,
            "executed": report.executed,
            "phases": report.phase_trace
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── QUERY ENDPOINT ────────────────────────────────────────────────────

@app.post("/query")
async def query_with_role_policy(request: QueryRequest):
    """
    Query vectors with role-based PII masking/unmasking.
    
    Role policy determines what PII is rehydrated:
    - ADMIN: Full unmasked data
    - COMPLIANCE_OFFICER: Full unmasked data
    - HR_ROLE: Names unmasked, identifiers masked
    - ANALYST_ROLE: All PII masked
    - PUBLIC: Access denied
    """
    try:
        result = plane.query(request.role, request.query, top_k=request.top_k)
        
        if not result["permitted"]:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied: {result['reason']}"
            )
        
        return {
            "success": True,
            "query": request.query,
            "role": request.role,
            "total_results": len(result["results"]),
            "results": [
                {
                    "doc_id": hit["id"],
                    "score": hit["score"] if request.include_scores else None,
                    "text": hit["text"],
                    "pii_status": "masked" if "<" in hit["text"] and "_" in hit["text"] else "unmasked"
                }
                for hit in result["results"]
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── GDPR ERASURE ENDPOINT ─────────────────────────────────────────────

@app.post("/erase")
async def erase_subject(request: EraseRequest):
    """
    GDPR Article 17: Right to be Forgotten
    
    Crypto-shred all vault keys for a subject.
    Instantly anonymizes every vector referencing them.
    No re-embedding. No vector operations.
    
    Returns:
    - certificate_id: Erasure certificate
    - tokens_shredded: Count of destroyed pseudonym tokens
    - audit_hash: Tamper-evident audit record hash
    """
    try:
        cert = plane.erase_subject(request.subject_name, requester=request.requester)
        
        return {
            "success": True,
            "subject": request.subject_name,
            "certificate_id": cert["certificate_id"],
            "reason": request.reason or "GDPR Art. 17 Right to be Forgotten",
            "tokens_shredded": len(cert["tokens_shredded"]),
            "vectors_reembedded": cert["vectors_reembedded"],
            "vectors_deleted": cert["vectors_deleted"],
            "timestamp": cert["timestamp"],
            "audit_hash": cert["audit"]["record_hash"],
            "audit_valid": plane.audit.verify(),
            "message": "Subject permanently anonymized via crypto-shred. "
                      "All vectors referencing subject now show [ERASED-GDPR]."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── AUDIT ENDPOINT ────────────────────────────────────────────────────

@app.get("/audit")
async def get_audit_log(
    subject: Optional[str] = Query(None, description="Filter by data subject"),
    action: Optional[str] = Query(None, description="Filter by action (ingest/query/erase)"),
    limit: int = Query(100, le=1000, description="Max records to return")
):
    """
    Retrieve tamper-evident audit chain.
    
    Every ingest, query, and erasure is cryptographically chained.
    Chain is only valid if unbroken.
    """
    try:
        audit_records = plane.audit.get_recent(limit)
        
        # Simple filter
        if subject:
            audit_records = [r for r in audit_records if subject in str(r)]
        if action:
            audit_records = [r for r in audit_records if action in str(r)]
        
        return {
            "success": True,
            "total_records": len(audit_records),
            "chain_valid": plane.audit.verify(),
            "records": audit_records[-limit:]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── STATISTICS ENDPOINT ───────────────────────────────────────────────

@app.get("/stats")
async def get_statistics():
    """
    Governance metrics and performance indicators.
    """
    return {
        "success": True,
        "documents_ingested": plane.stats["ingested"],
        "documents_blocked": plane.stats["blocked"],
        "total_queries": plane.stats["queries"],
        "pii_leak_points_prevented": plane.stats["leaks_prevented"],
        "gdpr_erasures": plane.stats["erasures"],
        "audit_chain_valid": plane.audit.verify(),
        "policy_version": plane.policy.version,
        "collection": plane.collection,
        "embedder_dim": plane.embedder.dim
    }

# ── POLICY ENDPOINT ───────────────────────────────────────────────────

@app.get("/policy")
async def get_active_policy():
    """
    Retrieve currently active role-based access policy.
    """
    try:
        policy_doc = plane.policy.get_policy_doc()
        return {
            "success": True,
            "version": plane.policy.version,
            "policy": policy_doc
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── NATURAL LANGUAGE COMMANDS ─────────────────────────────────────────

@app.post("/nl-command")
async def execute_nl_command(request: PolicyCommandRequest):
    """
    Execute natural language governance commands.
    Same grammar as AAGCP's Snowflake plane.
    
    Examples:
    - "mask pii in health_records for analyst roles"
    - "unmask pii in health_records for compliance roles"
    - "verify audit"
    """
    try:
        from aagcp_vector.nl_bridge import NLGovernanceBridge
        bridge = NLGovernanceBridge(plane)
        result = bridge.execute(request.command)
        
        return {
            "success": True,
            "command": request.command,
            "message": result["message"],
            "action_taken": result.get("action", "policy_query")
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ── BATCH INGEST ENDPOINT ─────────────────────────────────────────────

@app.post("/ingest-batch")
async def ingest_batch(documents: List[IngestRequest]):
    """
    Ingest multiple documents in a single request.
    """
    results = []
    for doc in documents:
        try:
            result = await ingest_document(doc)
            results.append(result)
        except Exception as e:
            results.append({"doc_id": doc.doc_id, "error": str(e)})
    
    return {
        "success": True,
        "total_processed": len(documents),
        "results": results
    }

# ── BULK QUERY ENDPOINT ───────────────────────────────────────────────

@app.post("/query-batch")
async def query_batch(queries: List[QueryRequest]):
    """
    Execute multiple queries with potentially different roles.
    """
    results = []
    for q in queries:
        try:
            result = await query_with_role_policy(q)
            results.append(result)
        except Exception as e:
            results.append({
                "query": q.query,
                "role": q.role,
                "error": str(e)
            })
    
    return {
        "success": True,
        "total_queries": len(queries),
        "results": results
    }

# ── UI PAGE ───────────────────────────────────────────────────────────

@app.get("/ui", response_class=HTMLResponse)
async def ui_page():
    html_path = Path(__file__).parent / "ui.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="UI file not found")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"), status_code=200)

@app.get("/", response_class=HTMLResponse)
async def root():
    """AAGCP-Vector UI"""
    html_path = Path(__file__).parent / "ui.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="UI file not found")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"), status_code=200)

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run(app, host=host, port=port)
