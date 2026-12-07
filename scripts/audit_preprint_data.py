"""Aggregate-only preprint data audit. Run locally on authorised data; never export email content."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from src.phishing_utils import preprocess_text

def key(text):
    return " ".join(str(text).strip().lower().split())

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def clean(df):
    df = df[["text_combined", "label"]].dropna().copy()
    df["label"] = pd.to_numeric(df["label"], errors="coerce")
    df = df[df["label"].isin([0, 1])].copy()
    df["label"] = df["label"].astype(int)
    df["raw_key"] = df["text_combined"].map(key)
    df["processed_key"] = df["text_combined"].map(preprocess_text).map(key)
    return df.copy()

def conflicts(df, column):
    return int((df.groupby(column)["label"].nunique() > 1).sum())

def shared(a, b, column):
    return len(set(a[column]) & set(b[column]))

def audit(primary, external):
    p, e = clean(primary), clean(external)
    e = e[e["raw_key"].str.len() > 0].copy()
    p_conflicts = p.groupby("raw_key")["label"].nunique()
    p = p[~p["raw_key"].isin(p_conflicts[p_conflicts > 1].index)].copy()
    p = p.drop_duplicates("raw_key").reset_index(drop=True)
    primary_after_dedup = len(p)
    p = p[p["processed_key"].str.len() > 0].reset_index(drop=True)
    e = e.drop_duplicates(["raw_key", "label"]).reset_index(drop=True)
    train, rest = train_test_split(p, test_size=0.30, random_state=42, stratify=p["label"])
    val, test = train_test_split(rest, test_size=0.50, random_state=42, stratify=rest["label"])
    overlap_raw = shared(p, e, "raw_key")
    e = e[~e["raw_key"].isin(set(p["raw_key"]))].copy()
    return {
        "note": "Exact processed-key collisions are a leakage diagnostic; this does not exclude near-duplicate campaigns. External labels retain their source semantics.",
        "primary_after_dedup": primary_after_dedup,
        "counts": {n: len(d) for n,d in [("primary",p),("train",train),("validation",val),("test",test),("external_after_raw_overlap_removal",e)]},
        "external_raw_overlap_unique_keys": overlap_raw,
        "processed_key_overlap": {n: shared(a,b,"processed_key") for n,a,b in [("train_validation",train,val),("train_test",train,test),("validation_test",val,test),("primary_external",p,e)]},
        "conflicting_processed_keys": {"primary": conflicts(p,"processed_key"),"external": conflicts(e,"processed_key")},
        "external_conflicting_raw_keys": conflicts(e,"raw_key"),
        "class_counts": {n: {str(k): int(v) for k,v in d["label"].value_counts().items()} for n,d in [("primary",p),("train",train),("validation",val),("test",test),("external",e)]},
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", required=True, help="Local authorised Kaggle CSV")
    parser.add_argument("--external", required=True, help="Local authorised curated TREC CSV")
    args = parser.parse_args()
    p = pd.read_csv(args.primary, low_memory=False)
    e = pd.read_csv(args.external, low_memory=False)
    e.columns = [str(c).strip().lower() for c in e.columns]
    e["text_combined"] = (e["subject"].fillna("").astype(str) + " " + e["body"].fillna("").astype(str)).str.strip()
    result = audit(p, e)
    result["file_sha256"] = {"primary": sha256(args.primary), "external": sha256(args.external)}
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
