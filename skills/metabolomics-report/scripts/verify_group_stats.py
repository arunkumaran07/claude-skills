"""Independent Python re computation of group statistics for auditing an R report.

Input: a tidy CSV with columns  matrix, subject, group, feature, value
       (export it from the R script or build it from the raw Excel in Python;
        building it from the raw Excel is the stronger check).
Options:
  --groups A,B,C,D         group order (first = reference for fold changes)
  --paired                 also compute Spearman between matrices for shared subjects
  --out DIR                write omnibus.csv, tukey.csv, summary.csv, spearman.csv

Computes per matrix x feature: n, median, min, max, geometric mean; one way ANOVA on
log2 values; Kruskal Wallis on raw values; BH across features within each matrix;
Tukey HSD on log2 values (contrast "X vs Y": fold change = X over Y, where Y comes first in
--groups, or in alphabetical order without --groups);
Spearman (asymptotic p) with BH across features.
Compare the CSVs with the R results workbook; differences should be rounding only.
"""
import argparse, os
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.multitest import multipletests

def bh(p, names, what):
    """BH over the P values that exist. A feature without one (for example constant values)
    keeps an empty q and is named, instead of emptying the q of every other feature."""
    p = pd.to_numeric(pd.Series(np.asarray(p, float))); ok = p.notna().to_numpy(); q = np.full(len(p), np.nan)
    if ok.any():
        q[ok] = multipletests(p[ok], method="fdr_bh")[1]
    if (~ok).any():
        print(f"NOTE {what}: no P value for {list(np.asarray(names)[~ok])}; left out of the adjustment")
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tidy_csv"); ap.add_argument("--groups", default=None)
    ap.add_argument("--paired", action="store_true"); ap.add_argument("--out", default=".")
    a = ap.parse_args()
    d = pd.read_csv(a.tidy_csv)
    need = {"matrix", "subject", "group", "feature", "value"}
    missing = need - set(d.columns)
    if missing:
        raise SystemExit(f"missing columns: {missing}")
    d["group"] = d["group"].astype(str)
    groups = a.groups.split(",") if a.groups else sorted(d.group.unique())
    if (d.value <= 0).any():
        print("WARNING: non positive values present; log2 tests drop them")
    os.makedirs(a.out, exist_ok=True)

    summ, omni, tk_rows = [], [], []
    for (m, f), sub in d.groupby(["matrix", "feature"], sort=False):
        sub = sub[sub.value > 0]
        for g in groups:
            v = sub.value[sub.group == g]
            if len(v):
                summ.append(dict(matrix=m, feature=f, group=g, n=len(v), median=v.median(),
                                 min=v.min(), max=v.max(), gmean=np.exp(np.log(v).mean())))
        present = [g for g in groups if (sub.group == g).sum() >= 2]
        if len(present) < 2:
            continue
        l2 = np.log2(sub.value)
        if len(present) == 2:
            p_an = stats.ttest_ind(*[l2[sub.group == g] for g in present], equal_var=False).pvalue
        else:
            p_an = stats.f_oneway(*[l2[sub.group == g] for g in present]).pvalue
        p_kw = stats.kruskal(*[sub.value[sub.group == g] for g in present]).pvalue
        omni.append(dict(matrix=m, feature=f, p_anova=p_an, p_kw=p_kw))
        if len(present) > 2:
            keep = sub.group.isin(present)
            t = pairwise_tukeyhsd(l2[keep].values, sub.group[keep].values)
            for (g1, g2), diff, lo, hi, p in zip(
                    [(t.groupsunique[i], t.groupsunique[j])
                     for i in range(len(t.groupsunique)) for j in range(i + 1, len(t.groupsunique))],
                    t.meandiffs, t.confint[:, 0], t.confint[:, 1], t.pvalues):
                # statsmodels difference is g2 minus g1, alphabetical; orient by the order of --groups
                if groups.index(g2) < groups.index(g1):
                    g1, g2, diff, lo, hi = g2, g1, -diff, -hi, -lo
                tk_rows.append(dict(matrix=m, feature=f, contrast=f"{g2} vs {g1}",
                                    log2FC=diff, FC=2 ** diff, lwr=2 ** lo, upr=2 ** hi,
                                    p_tukey=p))
    omni = pd.DataFrame(omni)
    for m in omni.matrix.unique():
        s = omni.matrix == m
        omni.loc[s, "q_anova"] = bh(omni.p_anova[s], omni.feature[s], f"{m} ANOVA")
        omni.loc[s, "q_kw"] = bh(omni.p_kw[s], omni.feature[s], f"{m} Kruskal Wallis")
    pd.DataFrame(summ).to_csv(os.path.join(a.out, "summary.csv"), index=False)
    omni.to_csv(os.path.join(a.out, "omnibus.csv"), index=False)
    pd.DataFrame(tk_rows).to_csv(os.path.join(a.out, "tukey.csv"), index=False)
    pd.set_option("display.width", 200)
    print(omni.round(5).to_string(index=False))
    if tk_rows:
        tk = pd.DataFrame(tk_rows)
        print("\nTukey p < 0.05:\n", tk[tk.p_tukey < 0.05].round(5).to_string(index=False))

    if a.paired:
        mats = list(d.matrix.unique())
        if len(mats) != 2:
            print("--paired needs exactly two matrices"); return
        rows = []
        for f in d.feature.unique():
            w = d[d.feature == f].pivot_table(index="subject", columns="matrix", values="value").dropna()
            if len(w) >= 4:
                rho, p = stats.spearmanr(w[mats[0]], w[mats[1]])
                rows.append(dict(feature=f, n=len(w), rho=rho, p=p))
        sp = pd.DataFrame(rows); sp["q"] = bh(sp.p, sp.feature, "Spearman") if len(sp) else []
        sp.to_csv(os.path.join(a.out, "spearman.csv"), index=False)
        print("\nSpearman:\n", sp.round(5).to_string(index=False))

if __name__ == "__main__":
    main()
