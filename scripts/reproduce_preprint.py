"""Reproduce the original V3 baseline using locally authorised CSVs; aggregate output only.

External metrics, if requested, describe agreement with supplied corpus labels, not
independently verified phishing ground truth. Never download or redistribute raw emails.
"""
import argparse
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_curve, confusion_matrix
from src.phishing_utils import preprocess_text, compute_metrics

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def key(text):
    return " ".join(str(text).strip().lower().split())

def clean(frame):
    d = frame[["text_combined", "label"]].dropna().copy()
    d["text_combined"] = d["text_combined"].astype(str)
    d["label"] = pd.to_numeric(d["label"], errors="coerce")
    invalid = ~d["label"].isin([0, 1])
    if invalid.any():
        raise ValueError("Invalid/non-binary labels: inspect provenance before proceeding.")
    d["label"] = d["label"].astype(int)
    d["_key"] = d["text_combined"].map(key)
    return d

def run(primary, external=None):
    base = clean(primary)
    initial = len(base)
    conflict = base.groupby("_key")["label"].nunique()
    base = base[~base["_key"].isin(conflict[conflict > 1].index)]
    after_conflicts = len(base)
    base = base.drop_duplicates("_key").copy()
    after_dedup = len(base)
    base["processed"] = base["text_combined"].map(preprocess_text)
    base = base[base["processed"].str.len() > 0].reset_index(drop=True)
    train, rest = train_test_split(base, test_size=.30, random_state=42, stratify=base["label"])
    val, test = train_test_split(rest, test_size=.50, random_state=42, stratify=rest["label"])
    def overlap(a,b):
        return len(set(a["processed"].map(key)) & set(b["processed"].map(key)))
    vec = TfidfVectorizer(lowercase=True, ngram_range=(1,2), max_features=30000,
                         min_df=2, sublinear_tf=True, dtype=np.float32)
    model = LogisticRegression(solver="liblinear", max_iter=1000, random_state=42)
    model.fit(vec.fit_transform(train["processed"]),train["label"])
    vp = model.predict_proba(vec.transform(val["processed"]))[:,1]
    pr, rc, th = precision_recall_curve(val["label"],vp)
    opt = float(th[np.nanargmax(2*pr[:-1]*rc[:-1]/(pr[:-1]+rc[:-1]+1e-12))])
    def scores(d):
        y = d["label"]
        proba = model.predict_proba(vec.transform(d["processed"]))[:,1]
        out = {}
        for name,t in [("default",.50),("validation_selected",opt)]:
            met,pred = compute_metrics(y,proba,t)
            out[name] = {**{k:float(v) for k,v in met.items()},
                         "confusion_matrix":confusion_matrix(y,pred,labels=[0,1]).tolist()}
        return out
    result = {"label_semantics":"Source-assigned binary labels; not independently verified phishing ground truth.",
              "counts":{"initial_after_null_filter":initial,"after_conflicts":after_conflicts,
                        "after_dedup":after_dedup,"model_ready":len(base),
                        "train":len(train),"validation":len(val),"test":len(test)},
              "processed_exact_overlap":{"train_test":overlap(train,test),"train_validation":overlap(train,val),
                                         "validation_test":overlap(val,test)},
              "validation_threshold":opt,"internal":scores(test),
              "versions":{"python":platform.python_version(),"numpy":np.__version__,
                          "pandas":pd.__version__,"sklearn":sklearn.__version__}}
    if external is not None:
        d=external.copy()
        d.columns=[str(c).strip().lower() for c in d.columns]
        d["text_combined"]=(d["subject"].fillna("").astype(str)+" "+d["body"].fillna("").astype(str)).str.strip()
        d=clean(d[d["text_combined"].str.len()>0]).drop_duplicates(["_key","label"]).copy()
        before=len(d)
        d=d[~d["_key"].isin(base["_key"])].copy()
        d["processed"]=d["text_combined"].map(preprocess_text)
        result["external"]={"n":len(d),"raw_overlap_rows_removed":before-len(d),
                            "processed_overlap_unique_keys":overlap(base,d),
                            "label_warning":"External source labels, not necessarily phishing.",
                            "scores":scores(d)}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--primary",required=True)
    p.add_argument("--external")
    p.add_argument("--confirm-authorised-use",action="store_true",required=True,
                   help="Confirm lawful access, licensing and privacy review for ALL provided data.")
    a=p.parse_args()
    result=run(pd.read_csv(a.primary,low_memory=False),
               pd.read_csv(a.external,low_memory=False) if a.external else None)
    result["input_sha256"]={"primary":sha(a.primary)}
    if a.external: result["input_sha256"]["external"]=sha(a.external)
    print(json.dumps(result,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
