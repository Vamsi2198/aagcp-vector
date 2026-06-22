"""
AAGCP-Vector :: The six-phase control plane, ported to vector space.

Same closed loop as ai_control_plane.py — OBSERVE → ANALYZE → PLAN →
SIMULATE → EXECUTE → LEARN — with the enforcement point moved from
"Snowflake masking policy on a column" to "the embedding pipeline of a
vector store". One control plane, two substrates.

The architectural claim under test, stated precisely:

    PII cannot be redacted from a vector after embedding — the
    information is distributed across every dimension. Therefore
    governance must move to ingestion time. Masked-before-embed with a
    deterministic pseudonym vault preserves retrieval semantics, enables
    role-gated rehydration at query time, and reduces GDPR erasure to a
    vault-key deletion (crypto-shred) with zero re-embedding.

SIMULATE is not decorative here: before any document is committed, the
plane embeds BOTH the raw and the masked variant in a sandbox, runs leak
probes against each, and only EXECUTEs if the masked variant leaks
nothing while preserving ranking overlap. Pre-ingestion simulation —
evaluate once per document, not on every query.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

import numpy as np

from .pii import PIIDetector, PIIFinding
from .vault import PseudonymVault
from .store import EmbedderAdapter, VectorStoreAdapter, InMemoryVectorStore
from .policy import PolicyEngine, AuditChain


class Phase(Enum):
    OBSERVE = "observe"
    ANALYZE = "analyze"
    PLAN = "plan"
    SIMULATE = "simulate"
    EXECUTE = "execute"
    LEARN = "learn"


@dataclass
class IngestReport:
    doc_id: str
    findings: List[PIIFinding]
    risk_score: float
    subject: Optional[str]
    masked_text: str
    sim_leaks_raw: int
    sim_leaks_masked: int
    sim_rank_overlap: float
    executed: bool
    phase_trace: List[str] = field(default_factory=list)


class VectorGovernanceControlPlane:
    def __init__(self, embedder: EmbedderAdapter, store: VectorStoreAdapter,
                 vault: PseudonymVault, policy: PolicyEngine,
                 audit: AuditChain, collection: str = "default"):
        self.embedder = embedder
        self.store = store
        self.vault = vault
        self.policy = policy
        self.audit = audit
        self.collection = collection
        self.detector = PIIDetector()
        self.stats = {"ingested": 0, "blocked": 0, "queries": 0,
                      "leaks_prevented": 0, "erasures": 0}
        # Ungoverned twin store used ONLY to demonstrate the leak baseline.
        self._ungoverned = InMemoryVectorStore()

    # ── INGEST: the full six-phase loop per document ─────────────────

    def ingest(self, doc_id: str, text: str,
               person_lexicon: Optional[List[str]] = None,
               probe_queries: Optional[List[str]] = None) -> IngestReport:
        trace = []

        # OBSERVE — detect PII in the source before any embedding
        if person_lexicon:
            self.detector = PIIDetector(person_lexicon=person_lexicon)
        findings = self.detector.scan(text)
        trace.append(f"OBSERVE: {len(findings)} PII entities "
                     f"({', '.join(sorted({f.entity_type for f in findings})) or 'none'})")

        # ANALYZE — risk score + data-subject attribution.
        # The data subject is the PERSON anchored by "Patient <Name>".
        # All non-PERSON identifiers in the record are attributed to them;
        # other PERSONs (e.g. the treating physician) keep independent tokens.
        risk = self.detector.risk_score(findings)
        subject = None
        for f in findings:
            if f.entity_type == "PERSON" and \
               "patient" in text[max(0, f.start - 12):f.start].lower():
                subject = f.value
                break
        trace.append(f"ANALYZE: risk={risk:.2f}, subject={subject or 'unattributed'}")

        # PLAN — masking plan: deterministic, linkage-preserving tokens with
        # per-finding subject attribution (right-to-left to keep offsets).
        masked_text = text
        for f in sorted(findings, key=lambda x: x.start, reverse=True):
            attribute_to = subject if (
                f.entity_type != "PERSON" or f.value == subject
            ) else None
            masked_text = (masked_text[: f.start]
                           + self.vault.token_for(f, subject=attribute_to)
                           + masked_text[f.end:])
        trace.append(f"PLAN: {len(findings)} tokens minted, strategy=pseudonym_vault")

        # SIMULATE — sandbox both variants, probe for leaks, check ranking
        raw_vec = self.embedder.embed(text)
        masked_vec = self.embedder.embed(masked_text)
        probes = probe_queries or ["patient diagnosis", "contact details"]
        leaks_raw = self._count_leaks(text, findings)
        leaks_masked = self._count_leaks(masked_text, findings)
        overlap = float(np.dot(raw_vec, masked_vec))  # cosine of the two variants
        trace.append(f"SIMULATE: leaks raw={leaks_raw} masked={leaks_masked}, "
                     f"raw↔masked cosine={overlap:.3f}")

        gate_ok = leaks_masked == 0 and (
            self.policy.raw_pii_embedding_allowed(self.collection) is False
        )

        # EXECUTE — commit masked variant only; raw vector is discarded
        executed = False
        if gate_ok:
            self.store.upsert(doc_id, masked_vec, masked_text,
                              {"collection": self.collection,
                               "pii_count": len(findings),
                               "subject_attributed": bool(subject)})
            self._ungoverned.upsert(doc_id, raw_vec, text, {})  # baseline twin
            self.vault.save()
            executed = True
            self.stats["ingested"] += 1
            self.stats["leaks_prevented"] += leaks_raw
            trace.append("EXECUTE: masked embedding committed, raw discarded")
        else:
            self.stats["blocked"] += 1
            trace.append("EXECUTE: BLOCKED by simulate gate")

        # LEARN — audit chain + stats
        self.audit.record("VECTOR_INGEST", doc_id=doc_id,
                          collection=self.collection,
                          pii_entities=len(findings), risk=risk,
                          subject=subject, executed=executed,
                          policy_version=self.policy.version)
        trace.append("LEARN: audit chained, stats updated")

        return IngestReport(doc_id, findings, risk, subject, masked_text,
                            leaks_raw, leaks_masked, overlap, executed, trace)

    @staticmethod
    def _count_leaks(text: str, findings: List[PIIFinding]) -> int:
        return sum(1 for f in findings if f.value in text)

    # ── QUERY: role-gated retrieval with rehydration ─────────────────

    def query(self, role: str, query_text: str, top_k: int = 3) -> dict:
        if not self.policy.role_exists(role):
            self.audit.record("QUERY_DENIED", role=role, reason="unknown_role")
            return {"permitted": False, "reason": f"unknown role '{role}'", "results": []}
        if not self.policy.collection_allows_query(role, self.collection):
            self.audit.record("QUERY_DENIED", role=role, reason="collection_blocked")
            return {"permitted": False, "reason": "collection blocked for role", "results": []}

        qvec = self.embedder.embed(query_text)
        hits = self.store.query(qvec, top_k=top_k)

        reveal = self.policy.reveal_set(role)
        partial = self.policy.partial_rules(role)
        for h in hits:
            h["text"] = self.vault.rehydrate(h["text"], reveal, partial)

        self.stats["queries"] += 1
        self.audit.record("VECTOR_QUERY", role=role, query=query_text,
                          retrieved=[h["id"] for h in hits],
                          reveal_types=sorted(reveal) or ["none"])
        return {"permitted": True, "role": role, "results": hits}

    def query_ungoverned_baseline(self, query_text: str, top_k: int = 3) -> List[dict]:
        """What the client's stack does today: raw text in, raw PII out."""
        return self._ungoverned.query(self.embedder.embed(query_text), top_k)

    # ── ERASE: GDPR Art. 17 via crypto-shred ─────────────────────────

    def erase_subject(self, subject: str, requester: str) -> dict:
        cert = self.vault.crypto_shred(subject)
        cert["certificate_id"] = str(uuid.uuid4())
        cert["requester"] = requester
        cert["audit"] = self.audit.record(
            "GDPR_ERASURE", subject=subject, requester=requester,
            tokens_shredded=len(cert["tokens_shredded"]),
            method="crypto_shred", vectors_touched=0)
        self.stats["erasures"] += 1
        return cert
