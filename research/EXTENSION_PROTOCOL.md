# Research extension protocol — 7 December 2026
Status: proposed protocol written before the new real-data run. No new empirical results.

## Research question
How sensitive is the historical V3 email-text baseline to source label semantics, exact processed-text duplication, corpus provenance and threshold transfer? This is a replication and methodological audit, not a claim of a novel classifier or the first study of cross-corpus degradation.

## Related work
- The Fragility of Phishing Detection Models (2026), https://doi.org/10.3390/bdcc10070211 — cross-corpus transfer, prevalence shift and artifacts.
- Reassessing Machine Learning for Phishing Email Detection (2026), https://doi.org/10.3390/fi18120653 — leakage, cross-dataset performance and false positives.
- Classical-First Selective Cascades (2026), https://doi.org/10.3390/electronics15143051 — lightweight classifiers and cascades.
- Cross-model evaluation of phishing detectors against LLM-generated emails (2026), https://doi.org/10.3389/fdata.2026.1883452 — transfer and calibration.
These publications limit novelty claims. A broader systematic search and source-text comparison remain necessary.

## Prespecified analyses
1. Preserve the historical baseline. Reproduce the original split and preprocessing with the original seed 42, reporting actual data hash, package versions, class counts, confusion matrices and metrics. Do not select hyperparameters on test data.
2. Count exact processed-text collisions across partitions (and label conflicts). Run a separate sensitivity experiment with group-disjoint partitions defined by normalized processed text, not an overwrite of the original baseline. Keep test groups isolated. Report actual class balance; distinguish changes in partition composition from changes in performance. Near-duplicate/campaign-level leakage remains an additional limitation.
3. Compare majority baseline, TF-IDF logistic regression and multinomial naive Bayes under identical partitions. Tune, if needed, on validation only. Report phishing-positive precision/recall only if phishing-specific labels are verified; otherwise name the supplied class labels explicitly. Report ROC-AUC and PR-AUC and confusion matrix; optionally bootstrap by group with fixed seed and disclose uncertainty method.
4. Audit provenance: record original source, collection period, terms, label definition and any mapping for each corpus. The Kaggle aggregate has only combined text/label; recover source attribution only if it can be reliably verified. Third-party documentation suggests generic spam is mixed into the positive class; this is a lead, not independent ground truth. Treat ambiguous spam, phishing and fraud separately. No content-level validation has yet been performed.
5. External evaluation: select a genuinely non-overlapping, lawfully accessible corpus with documented phishing-specific annotation and negatives, including benign and non-phishing spam if feasible. Verify exact and near-duplicate overlap, and freeze threshold before external evaluation. TREC_07 historical scores are source-label results only; NIST discontinued distribution because of PII concerns (https://trec.nist.gov/data/spam.html). No new TREC download is planned. Do not assume a curated redistribution license resolves privacy or original-source rights.

## Publication safeguards
No raw messages, personally identifying text, per-message predictions or sensitive model vocabulary in public artifacts. Report aggregate evidence only. Distinguish original thesis results from new experiments; no claim of statistical superiority without appropriate comparisons. Confirm thesis reuse, authorship, disclosure and venue rules.
Previous Zenodo records identified for comparison: 10.5281/zenodo.18087899 and 10.5281/zenodo.18109469. Public record retrieval was unsuccessful during this audit; full contents and overlap remain unverified. README comparison distinguishes the earlier heuristic software from V3 but is not a full prior-publication audit.
