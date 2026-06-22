# AAGCP-Vector — Demo Run Report

## ACT 1 — THE PROBLEM: what happens today without governance

Six health records embedded raw (the client's current pipeline),
then a perfectly innocent analyst query:

  Query: "patients diagnosed with type 2 diabetes"

  [rec_002] score=0.4884
      Patient Priya Sharma, PAN ABCDE1234F, email priya.sharma@gmail.com, MRN-100871, diagnosed with Type 2 Diabetes with earl...
  [rec_001] score=0.4646
      Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234, diagnosed with Type 2 Diabetes. Treating ...
  [rec_005] score=0.4343
      Patient Vikram Reddy, Aadhaar 9911 2233 4455, phone +91 9123456780, MRN-102388, Type 2 Diabetes with peripheral neuropat...

  >>> Aadhaar numbers, phone numbers, MRNs — all retrievable by ANY caller.
  >>> And the vectors themselves now mathematically encode this PII forever.

## ACT 2 — THE AAGCP ANSWER: six-phase governed ingestion

Same loop as AAGCP on Snowflake — enforcement point moved to the
embedding pipeline. Trace for rec_001:

  OBSERVE: 5 PII entities (AADHAAR, IN_PHONE, MRN, PERSON)
  ANALYZE: risk=1.00, subject=Ramesh Iyer
  PLAN: 5 tokens minted, strategy=pseudonym_vault
  SIMULATE: leaks raw=5 masked=0, raw↔masked cosine=0.768
  EXECUTE: masked embedding committed, raw discarded
  LEARN: audit chained, stats updated

  Masked text committed to vector space:
  Patient <PERSON_c9f0a12c>, Aadhaar <AADHAAR_1587cd6a>, phone <IN_PHONE_1022966b>, <MRN_bee4cb62>, diagnosed with Type 2 Diabetes. Treating physician Dr. <PERSON...

  Raw↔masked embedding cosine: 0.768
  (semantic neighbourhood preserved — retrieval still works)

## ACT 3 — ONE QUERY, THREE ROLES: dynamic role-based rehydration

AAGCP's Snowflake policy was:
  CASE WHEN CURRENT_ROLE() IN ('ADMIN') THEN val ELSE masked END
Same semantics, now applied at retrieval time:

  ROLE = ANALYST_ROLE
    Patient <PERSON_5f6be537>, PAN <PAN_58cee3a3>, email <EMAIL_9be37204>, <MRN_34c5a705>, diagnosed with Type 2 Diabetes with early nephropathy. Dr. <PER...

  ROLE = HR_ROLE
    Patient Priya Sharma, PAN <PAN_58cee3a3>, email priya.sharma@gmail.com, <MRN_34c5a705>, diagnosed with Type 2 Diabetes with early nephropathy. Dr. Ani...

  ROLE = COMPLIANCE_OFFICER
    Patient Priya Sharma, PAN ABCDE1234F, email priya.sharma@gmail.com, MRN-100871, diagnosed with Type 2 Diabetes with early nephropathy. Dr. Anil Kumar ...

  ROLE = PUBLIC → permitted=False (collection blocked for role)

## ACT 4 — GDPR ART. 17: erase Ramesh Iyer (crypto-shred)

Traditional answer: find every vector, delete, re-embed redacted
versions, pray the model hasn't changed. AAGCP answer: delete the
vault keys. Every vector referencing him is instantly anonymized.

  Certificate ID : 3a65c4b7-c109-4d33-a02d-c9192156d76f
  Tokens shredded: 4
  Vectors re-embedded: 0  |  deleted: 0
  Audit hash     : b48760b44e3e1b9e...

  Same query as ADMIN (highest privilege) AFTER erasure:
    [rec_002] Patient Priya Sharma, PAN ABCDE1234F, email priya.sharma@gmail.com, MRN-100871, diagnosed with Type 2 Diabetes with early nephropathy. Dr. A...
    [rec_001] Patient [ERASED-GDPR], Aadhaar [ERASED-GDPR], phone [ERASED-GDPR], [ERASED-GDPR], diagnosed with Type 2 Diabetes. Treating physician Dr. Ani...

  >>> Even ADMIN cannot recover the subject. Erasure is cryptographic,
  >>> not cosmetic — and required zero vector operations.

## ACT 5 — METRICS & TAMPER-EVIDENT AUDIT

  Documents governed      : 6
  PII leak points removed : 28 (raw pipeline) → 0 (governed)
  Queries served          : 4
  GDPR erasures           : 1 (0 re-embeddings, 0 vector deletions)
  Audit chain valid       : True
  Policy version          : 2026.06.12

  The claim, demonstrated:
  PII never enters vector space; retrieval semantics survive;
  role policy decides what comes back out; erasure is a key deletion.