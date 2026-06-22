"""
AAGCP-Vector :: Pseudonym Vault.

The core answer to "how do you mask PII in vector space":
you don't mask the vector — you make sure PII never enters it.

Mechanism
---------
1. Deterministic tokenization: HMAC(secret, type|value) → stable token
   like <PERSON_a3f2>. Same person ⇒ same token across every document,
   so cross-document entity linkage (and therefore retrieval quality)
   is preserved.
2. The vault holds token → original. The embedded corpus holds tokens only.
3. Role-gated rehydration at query time replaces tokens with originals —
   the retrieval-time equivalent of AAGCP's Snowflake masking policies:
       CASE WHEN CURRENT_ROLE() IN ('ADMIN') THEN val ELSE masked END
4. GDPR erasure = crypto-shred: delete the vault entry. Every vector that
   references the token is instantly and permanently anonymized.
   Zero re-embedding. Zero vector deletion.

Production upgrade path: per-subject envelope encryption (shred the key,
not the row) and an HSM-backed secret. Documented in README.
"""

from __future__ import annotations
import hmac
import hashlib
import json
import secrets
from pathlib import Path
from typing import Dict, List, Optional

from .pii import PIIFinding


class PseudonymVault:
    def __init__(self, vault_path: str, secret: Optional[bytes] = None):
        self.path = Path(vault_path)
        self.secret = secret or secrets.token_bytes(32)
        # token -> {"type":..., "value":..., "subject": ...}
        self._store: Dict[str, dict] = {}
        # subject (person name) -> [tokens attributed to that subject]
        self._subjects: Dict[str, List[str]] = {}
        self._shredded: List[str] = []
        if self.path.exists():
            self._load()

    # ── Tokenization ────────────────────────────────────────────────

    def token_for(self, finding: PIIFinding, subject: Optional[str] = None) -> str:
        digest = hmac.new(
            self.secret,
            f"{finding.entity_type}|{finding.value.strip().lower()}".encode(),
            hashlib.sha256,
        ).hexdigest()[:8]
        token = f"<{finding.entity_type}_{digest}>"

        if token not in self._store and token not in self._shredded:
            self._store[token] = {
                "type": finding.entity_type,
                "value": finding.value,
                "subject": subject,
            }
            if subject:
                self._subjects.setdefault(subject, [])
                if token not in self._subjects[subject]:
                    self._subjects[subject].append(token)
        return token

    def mask_text(self, text: str, findings: List[PIIFinding],
                  subject: Optional[str] = None) -> str:
        """Replace PII spans with vault tokens, right-to-left to keep offsets."""
        masked = text
        for f in sorted(findings, key=lambda x: x.start, reverse=True):
            masked = masked[: f.start] + self.token_for(f, subject) + masked[f.end :]
        return masked

    # ── Rehydration (query-time, policy-gated) ──────────────────────

    def resolve(self, token: str) -> Optional[dict]:
        return self._store.get(token)

    def rehydrate(self, text: str, permitted_types: set,
                  partial_rules: Dict[str, str]) -> str:
        """
        Token-by-token, role-aware reveal:
          - type in permitted_types  → original value
          - type in partial_rules    → partial reveal (e.g. last4),
                                       mirroring CONCAT('***', RIGHT(val,4))
          - otherwise                → token stays (masked)
          - shredded                 → [ERASED-GDPR] (unrecoverable for ANY role)
        """
        import re
        def _sub(m):
            token = m.group(0)
            if token in self._shredded:
                return "[ERASED-GDPR]"
            entry = self._store.get(token)
            if not entry:
                return token
            etype, value = entry["type"], entry["value"]
            if "ALL" in permitted_types or etype in permitted_types:
                return value
            if etype in partial_rules and partial_rules[etype] == "last4":
                return "*" * max(len(value) - 4, 2) + value[-4:]
            return token

        return re.sub(r"<[A-Z_]+_[0-9a-f]{8}>", _sub, text)

    # ── Crypto-shred (GDPR Art. 17) ─────────────────────────────────

    def crypto_shred(self, subject: str) -> dict:
        """
        Erase a data subject. Deletes the token→value mappings for every
        identifier attributed to the subject. The tokens embedded in vector
        space become permanently unresolvable — for every role, including
        ADMIN — without touching a single vector.
        """
        tokens = self._subjects.pop(subject, [])
        shredded = []
        for t in tokens:
            if t in self._store:
                del self._store[t]
                self._shredded.append(t)
                shredded.append(t)
        self.save()
        return {
            "subject": subject,
            "tokens_shredded": shredded,
            "vectors_reembedded": 0,
            "vectors_deleted": 0,
            "method": "crypto_shred",
        }

    # ── Persistence ─────────────────────────────────────────────────

    def save(self):
        self.path.write_text(json.dumps(
            {"store": self._store, "subjects": self._subjects,
             "shredded": self._shredded}, indent=2))

    def _load(self):
        data = json.loads(self.path.read_text())
        self._store = data.get("store", {})
        self._subjects = data.get("subjects", {})
        self._shredded = data.get("shredded", [])
