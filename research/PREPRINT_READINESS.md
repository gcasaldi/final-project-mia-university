# Preprint readiness audit (7 December 2026)

This branch preserves the submitted academic V3 implementation. It does not publish a manuscript or replace previously reported results.

## Evidence and interpretation
- The original October 2026 report and README report 98.66% internal accuracy and 89.85% external accuracy at threshold 0.50. These are historical results, not a new run.
- RESOLVED in the final V3 report delivered 25 November 2026: 82,078 deduplicated rows, one empty record removed after preprocessing, 82,077 model-ready records. Archived Colab evidence confirms 57,453 + 12,312 + 12,312. The October 16 browser model artifact independently records the same training/test counts.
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

## Verification performed on 7 December 2026
- Recomputed historical internal accuracy 0.9865984405, precision 0.9837762670, recall 0.9906643846 and F1 0.9872083107 from TN=5780, FP=105, FN=60, TP=6367. These agree with the historical exported metrics (ROC-AUC 0.998861 in docs/model.json; cannot reconstruct ROC-AUC from a single confusion matrix).
- Executed original delivered notebook cells 3, 5, 7, 9, 11, 13, 15, 17, 23, 25, 27 and 29 with synthetic data loaders; all assertions passed. Fixture: 127 primary rows, 123 model-ready, train/validation/test 86/18/19, 40 external rows after removing one overlap; duplicate and conflicting-label tests passed. Python 3.13.5, sklearn 1.8.0, pandas 2.2.3, numpy 2.3.5. Delivered notebook SHA256 32e63cc07151bab98aaf7dff1f0adad0dbf642fa550afb3e47499ba39e0196fe. This is a functional test only, not a new empirical performance result.
- Full source datasets unavailable in the execution environment; network downloads failed. No full-corpus rerun or independent phishing label validation performed. Do not fetch withdrawn TREC data without lawful access and privacy review.
- New local-only runner: `python -m scripts.reproduce_preprint --primary /path/to/authorised.csv --confirm-authorised-use`. Optional external input requires the same rights/privacy review. Only aggregate outputs are emitted. The runner itself still requires a full validation run.

## Release gate
A fresh run with lawful datasets, verified label definitions, near-duplicate analysis, versioned metrics and author approval is required before external submission. No new empirical result is claimed by this branch.
