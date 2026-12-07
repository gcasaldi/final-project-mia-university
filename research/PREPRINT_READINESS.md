# Preprint readiness audit (7 December 2026)

This branch preserves the submitted academic V3 implementation. It does not publish a manuscript or replace previously reported results.

## Evidence and interpretation
- The original October 2026 report and README report 98.66% internal accuracy and 89.85% external accuracy at threshold 0.50. These are historical results, not a new run.
- The report lists 82,078 cleaned primary rows but split counts of 57,453 + 12,312 + 12,312 = 82,077. Reconcile from a fresh run; sklearn's nominal split for 82,078 rows gives 57,454 training rows and 12,312 each validation/test.
- Existing deduplication uses lowercased whitespace-normalized raw text; URL/address masking can create new collisions. Audit processed-text overlap across all partitions and across corpora, and separately assess near-duplicate/template leakage.
- TREC 2007 is originally a spam/ham benchmark (https://pages.nist.gov/trec-browser/trec16/spam/overview/). Unless the curated labels are independently validated as phishing, report agreement with source labels, not phishing-specific recall. NIST discontinued distribution of the 2006/2007 corpora because of PII concerns (https://trec.nist.gov/data/spam.html). Verify lawful access, rights and data minimization before any rerun. Do not publish raw emails, identifiers, per-message text or model artifacts that expose personal data.
- Related cross-corpus literature: https://doi.org/10.3390/bdcc10070211 and https://doi.org/10.3390/fi18120653. Do not claim first-ever cross-corpus evaluation or a novel learning algorithm.
- Pin input versions/checksums and package versions, archive aggregate results, record a commit SHA, audit older PhishForge Lite and Phishing Email Detector deposits for overlap, and confirm thesis reuse, authorship, acknowledgments and venue policies before submission.
- The demonstration is distinct from research validation; do not claim production readiness, sender authentication or live detection performance.

## Aggregate-only diagnostic
Run with local data files only when their use is authorised:
```bash
python -m scripts.audit_preprint_data --primary /path/to/phishing_email.csv --external /path/to/TREC_07.csv
```
The diagnostic emits counts, file checksums and overlap statistics, not message content. It does not train a model, determine phishing label validity or replace a reproducibility run. Its cleaning is explicit and should be reconciled with the notebook. A zero exact overlap does not establish independence.

## Release gate
A fresh run with lawful datasets, verified label definitions, near-duplicate analysis, versioned metrics and author approval is required before external submission. No new empirical result is claimed by this branch.
