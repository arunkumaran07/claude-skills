#!/usr/bin/env python3
"""Independent recomputation of an RNA-seq result, without R and without the pipeline.

Usage:
  python3 -I verify_rnaseq_stats.py --counts counts.tsv --samples samples.csv \
      --sample-col sample --cell-col group [--id-col gene_id] [--min-count 10] \
      --results Results.xlsx --contrast "DE_dex:dex:trt:untrt" [--contrast ...] \
      [--continuous age] [--drop-regex "^ERCC-"] [--q 0.05] [--fold 1.5] [--pydeseq2 "~cell+dex"] [--out recomputed.json]

--contrast is  <workbook sheet>:<column of the sample sheet>:<group A>:<group B>  (A versus B).
--cell-col is the column (or columns joined by +) that defines the smallest design cell.

From the raw counts it recomputes: samples and group sizes, genes detected, the tested set
under the feature rule, zeros, size factors (median of ratios, written here from its
definition), and the crude log2 difference of normalized group means. From the workbook's P
values it recomputes q (Benjamini Hochberg) and the counts of genes higher and lower.
Rows such as __no_feature and N_unmapped are always dropped; --drop-regex drops more (spike-ins).
Design columns are treated as categories, also when written as numbers (donor 1, 2, 3), unless
named in --continuous. Interaction terms and limma voom models are not covered: write your own check.
With --pydeseq2 it refits the whole model with PyDESeq2, a separate implementation, and
reports agreement. FAIL lines must be explained or fixed. Keys written to --out:
n_samples, n_genes_detected, n_genes_tested, n_higher_<sheet>, n_lower_<sheet>.
Copy into audit_numbers.json only the values this script or your own code computed.
"""
import argparse
import gzip
import json
import math
import sys

import numpy as np
import pandas as pd

FAILS = 0
SUMMARY = r"^(__\w+|N_(unmapped|multimapping|noFeature|ambiguous))$"


def report(ok, msg):
    global FAILS
    FAILS += not ok
    print(("PASS " if ok else "FAIL ") + msg)


def leading_comments(path):
    """Comment lines at the top only: a later # can be part of a sample name (Mouse #1)."""
    op = gzip.open if path.lower().endswith(".gz") else open
    n = 0
    with op(path, "rt", errors="replace") as fh:
        for line in fh:
            if not line.startswith("#"):
                break
            n += 1
    return n


def read(p):
    if p.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(p)
    return pd.read_csv(p, sep="," if ".csv" in p.lower() else "\t", skiprows=leading_comments(p))


def bh(p):
    p = np.asarray(p, float); o = np.argsort(p)[::-1]; n = len(p)
    q = np.empty(n); q[o] = np.minimum.accumulate(p[o] * n / np.arange(n, 0, -1)); return np.minimum(q, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--counts", required=True); ap.add_argument("--samples", required=True)
    ap.add_argument("--sample-col", required=True); ap.add_argument("--cell-col", required=True)
    ap.add_argument("--id-col"); ap.add_argument("--min-count", type=float, default=10)
    ap.add_argument("--results", required=True); ap.add_argument("--contrast", action="append", required=True)
    ap.add_argument("--q", type=float, default=0.05); ap.add_argument("--fold", type=float, default=1.5)
    ap.add_argument("--continuous", default="", help="comma separated design columns that are measurements")
    ap.add_argument("--drop-regex")
    ap.add_argument("--pydeseq2"); ap.add_argument("--out")
    a = ap.parse_args()

    meta = read(a.samples); meta[a.sample_col] = meta[a.sample_col].astype(str); meta = meta.set_index(a.sample_col, drop=False)
    raw = read(a.counts); raw.columns = raw.columns.map(str); idc = a.id_col or raw.columns[0]
    raw[idc] = raw[idc].astype(str).str.strip()
    drop = raw[idc].str.match(SUMMARY)
    if a.drop_regex:
        drop |= raw[idc].str.contains(a.drop_regex, regex=True)
    if drop.any():
        print(f"rows dropped before the check: {int(drop.sum())} ({', '.join(raw[idc][drop].head(5))} ...)")
    raw = raw[~drop]
    raw[idc] = raw[idc].astype(str); raw = raw.set_index(idc)
    absent = [s for s in meta.index if s not in raw.columns]
    if absent:
        sys.exit(f"ERROR: samples not in the matrix: {absent}. Give a sample sheet holding only the analysed samples.")
    X = raw[list(meta.index)].astype(float).round()
    cell = meta[a.cell_col.split("+")].astype(str).agg("_".join, axis=1)
    n = int(cell.value_counts().min()); k = math.ceil(10 + 0.7 * (n - 10)) if n > 10 else n
    keep = (X >= a.min_count).sum(axis=1) >= k
    out = {"n_samples": int(X.shape[1]), "n_genes_detected": int((X >= a.min_count).any(axis=1).sum())}
    print(f"samples {X.shape[1]} | cells {cell.value_counts().to_dict()} | rule: at least {a.min_count:g} reads in at least {k} samples")
    print(f"genes detected {out['n_genes_detected']:,} | pass the rule {int(keep.sum()):,} | zeros {100*(X == 0).to_numpy().mean():.1f}% of all, {100*(X[keep] == 0).to_numpy().mean():.1f}% of the tested set")

    T = X[keep]; pos = T[(T > 0).all(axis=1)]
    sf = np.exp((np.log(pos).sub(np.log(pos).mean(axis=1), axis=0)).median())
    N = T / sf
    tested = None
    for c in a.contrast:
        sheet, col, A, B = c.split(":")
        r = pd.read_excel(a.results, sheet_name=sheet); r["gene_id"] = r["gene_id"].astype(str)
        print(f"\n== {sheet}: {A} versus {B} ==")
        report(set(r.gene_id) == set(T.index), f"the result table holds exactly the genes that pass the rule ({len(r):,} rows)")
        t = r[r.P.notna()].copy(); tested = len(t)
        print(f"     genes with a P value: {tested:,}; without (outlier count): {len(r) - tested}")
        qq = bh(t.P); report(np.allclose(qq, t.q, rtol=1e-6, atol=1e-12), "q values equal a fresh Benjamini Hochberg adjustment of the P values")
        lf = math.log2(a.fold)
        hi, lo = int(((qq < a.q) & (t.log2FC >= lf)).sum()), int(((qq < a.q) & (t.log2FC <= -lf)).sum())
        report(hi == (r.status == "Higher").sum() and lo == (r.status == "Lower").sum(), f"genes higher {hi:,}, lower {lo:,} at q < {a.q} and {a.fold} fold")
        out[f"n_higher_{sheet}"], out[f"n_lower_{sheet}"] = hi, lo
        g = meta[col].astype(str)
        mA, mB = N.loc[r.gene_id, g[g == A].index].mean(axis=1), N.loc[r.gene_id, g[g == B].index].mean(axis=1)
        report(np.allclose(mA, r.mean_A, rtol=5e-3, atol=0.05) and np.allclose(mB, r.mean_B, rtol=5e-3, atol=0.05),
               "group means of normalized counts match (a mismatch is expected when gene length offsets were used)")
        crude = np.log2((mA + 0.5) / (mB + 0.5)).to_numpy(); top = r.P.rank(method="first").to_numpy() <= 50
        report((np.sign(crude[top]) == np.sign(r.log2FC.to_numpy()[top])).all(), "direction of the top 50 genes matches the raw data")
        ch = pd.DataFrame({"gene": r.label, "table": r.log2FC, "crude": crude, "q": r.q})[top].sort_values("q").head(10)
        print(ch.round(3).to_string(index=False))
        if r.P.min() == 0:
            print("     note: some P values are 0 in the table; print them as < 0.001, never as 0")
        if a.pydeseq2:
            from pydeseq2.dds import DeseqDataSet
            from pydeseq2.ds import DeseqStats
            md = meta.copy(); cont = [z.strip() for z in a.continuous.split(",") if z.strip()]
            for z in md.columns:
                if z not in cont:
                    md[z] = "c" + md[z].astype(str)          # a prefix keeps 1, 2, 3 categorical
            dds = DeseqDataSet(counts=T.T.astype(int), metadata=md, design=a.pydeseq2, quiet=True); dds.deseq2()
            st = DeseqStats(dds, contrast=[col, "c" + A, "c" + B], independent_filter=False, quiet=True); st.summary()
            p = st.results_df.loc[r.gene_id]
            cor = np.corrcoef(p.log2FoldChange.fillna(0), r.log2FC)[0, 1]
            s1 = set(r.gene_id[r.status.isin(["Higher", "Lower"])]); s2 = set(p.index[(p.padj < a.q) & (p.log2FoldChange.abs() >= lf)])
            j = len(s1 & s2) / max(len(s1 | s2), 1)
            print(f"     PyDESeq2: {len(s2):,} genes against {len(s1):,}; shared {len(s1 & s2):,}")
            report(cor > 0.98 and (j > 0.9 or len(s1 | s2) < 20), f"PyDESeq2 agrees (fold change correlation {cor:.4f}, overlap {100*j:.1f}%)")
    out["n_genes_tested"] = int(tested)
    if a.out:
        json.dump({"numbers": out}, open(a.out, "w"), indent=2)
    print(f"\n{'ALL CHECKS PASSED' if not FAILS else str(FAILS) + ' CHECK(S) FAILED'}\n{json.dumps(out)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
