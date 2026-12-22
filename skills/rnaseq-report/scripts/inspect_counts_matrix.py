#!/usr/bin/env python3
"""Inspect a bulk RNA-seq gene count matrix before any analysis. Nothing is modified.

Usage: python3 -I inspect_counts_matrix.py <file> [--sheet NAME] [--id-col NAME]
              [--samples sheet.csv] [--sample-col NAME] [--group-col NAME] [--sex-col NAME]

Reads featureCounts tables, nf-core/rnaseq merged tables (gene_id, gene_name, samples),
HTSeq or STAR tables already merged into one file, a single STAR ReadsPerGene.out.tab, and
any csv, tsv or xlsx with one row per gene.

Reports: value type (raw counts, estimated counts, TPM or CPM, log values), identifier type
and likely organism, duplicated or empty identifiers, symbols that Excel turned into dates,
summary rows left in the matrix, library sizes, genes detected, zeros, share of the largest
gene, mitochondrial and haemoglobin reads, ERCC spike-ins, columns that are copies of each
other, sex marker genes, and the match between the matrix and the sample sheet.
Every line that starts with WARNING must be resolved before the design is fixed.
"""
import argparse
import gzip
import os
import re
import sys

import numpy as np
import pandas as pd

ANNOT = {"geneid", "gene_id", "gene_name", "gene", "genes", "symbol", "gene_symbol", "hgnc_symbol",
         "ensembl", "ensembl_id", "ensembl_gene_id", "entrez", "entrezid", "entrez_id", "chr", "start",
         "end", "strand", "length", "gene_type", "gene_biotype", "biotype", "description",
         "transcript_id(s)", "transcript_id", "chromosome", "gene_length", "effective_length"}
SUMMARY = r"^(__no_feature|__ambiguous|__too_low_aQual|__not_aligned|__alignment_not_unique|N_unmapped|N_multimapping|N_noFeature|N_ambiguous)$"
DATE = r"^(\d{1,2}-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)|(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)-\d{1,2}|\d{4}-\d{2}-\d{2}( 00:00:00)?)$"
HB = {"HBA1", "HBA2", "HBB", "HBD", "HBG1", "HBG2", "HBM", "HBA-A1", "HBA-A2", "HBB-BS", "HBB-BT"}
Y_GENES = ["RPS4Y1", "DDX3Y", "KDM5D", "EIF1AY", "UTY", "EIF2S3Y"]
# Ensembl ids used when the matrix has no symbols: human (checked against org.Hs.eg.db 3.22)
ENS = {"ENSG00000229807": "XIST", "ENSG00000129824": "RPS4Y1", "ENSG00000067048": "DDX3Y", "ENSG00000012817": "KDM5D",
       "ENSG00000198692": "EIF1AY", "ENSG00000183878": "UTY", "ENSG00000206172": "HBA1", "ENSG00000188536": "HBA2",
       "ENSG00000244734": "HBB", "ENSG00000223609": "HBD", "ENSG00000213934": "HBG1", "ENSG00000196565": "HBG2",
       "ENSG00000198888": "MT-ND1", "ENSG00000198763": "MT-ND2", "ENSG00000198804": "MT-CO1", "ENSG00000198712": "MT-CO2",
       "ENSG00000228253": "MT-ATP8", "ENSG00000198899": "MT-ATP6", "ENSG00000198938": "MT-CO3", "ENSG00000198840": "MT-ND3",
       "ENSG00000212907": "MT-ND4L", "ENSG00000198886": "MT-ND4", "ENSG00000198786": "MT-ND5", "ENSG00000198695": "MT-ND6",
       "ENSG00000198727": "MT-CYB",
       # mouse (checked against org.Mm.eg.db 3.22)
       "ENSMUSG00000086503": "XIST", "ENSMUSG00000069045": "DDX3Y", "ENSMUSG00000056673": "KDM5D", "ENSMUSG00000069049": "EIF2S3Y",
       "ENSMUSG00000068457": "UTY", "ENSMUSG00000069919": "HBA-A1", "ENSMUSG00000069917": "HBA-A2", "ENSMUSG00000052305": "HBB-BS",
       "ENSMUSG00000073940": "HBB-BT", "ENSMUSG00000064341": "MT-ND1", "ENSMUSG00000064345": "MT-ND2", "ENSMUSG00000064351": "MT-CO1",
       "ENSMUSG00000064354": "MT-CO2", "ENSMUSG00000064356": "MT-ATP8", "ENSMUSG00000064357": "MT-ATP6", "ENSMUSG00000064358": "MT-CO3",
       "ENSMUSG00000064360": "MT-ND3", "ENSMUSG00000065947": "MT-ND4L", "ENSMUSG00000064363": "MT-ND4", "ENSMUSG00000064367": "MT-ND5",
       "ENSMUSG00000064368": "MT-ND6", "ENSMUSG00000064370": "MT-CYTB"}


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


def load(path, sheet):
    low = path.lower()
    if low.endswith((".xlsx", ".xls", ".xlsm")):
        return pd.read_excel(path, sheet_name=sheet or 0, dtype=object)
    if low.endswith("readspergene.out.tab"):
        return pd.read_csv(path, sep="\t", header=None, names=["gene_id", "unstranded", "forward", "reverse"])
    sep = "," if re.search(r"\.csv(\.gz)?$", low) else "\t"
    skip = leading_comments(path)
    df = pd.read_csv(path, sep=sep, skiprows=skip, low_memory=False)
    if len(df.columns) >= 2 and re.match(r"^(ENS[A-Z]*G\d+|__\w+)", str(df.columns[0])) or (
            len(df.columns) == 2 and str(df.columns[0]).lower() not in ANNOT and re.fullmatch(r"\d+(\.\d+)?", str(df.columns[1]))):
        print("note: the file has no header line (HTSeq style)")        # else the first gene is lost
        df = pd.read_csv(path, sep=sep, skiprows=skip, header=None, low_memory=False)
        base = re.sub(r"(\.(txt|tsv|csv|tab|gz|counts?))+$", "", os.path.basename(path))
        df.columns = ["gene_id"] + ([base] if df.shape[1] == 2 else [f"{base}_{i}" for i in range(1, df.shape[1])])
    return df


def warn(msg):
    print("WARNING:", msg)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--sheet"); ap.add_argument("--id-col")
    ap.add_argument("--samples"); ap.add_argument("--sample-col"); ap.add_argument("--group-col"); ap.add_argument("--sex-col")
    a = ap.parse_args()
    df = load(a.file, a.sheet)
    print(f"File: {a.file}\nTable: {df.shape[0]:,} rows x {df.shape[1]} columns")
    first = str(df.columns[0])
    idc = a.id_col or next((c for c in df.columns if str(c).lower() in ANNOT and str(c).lower() not in
                            {"chr", "start", "end", "strand", "length"}), df.columns[0])
    ann = [c for c in df.columns if str(c).lower() in ANNOT or c == idc or str(c).startswith("Unnamed")]
    num = [c for c in df.columns if c not in ann and pd.to_numeric(df[c], errors="coerce").notna().mean() > 0.95]
    other = [c for c in df.columns if c not in ann and c not in num]
    print(f"Identifier column: {idc} | annotation columns: {ann}\nSample columns ({len(num)}): {', '.join(map(str, num[:60]))}")
    if other:
        warn(f"columns neither annotation nor numeric: {other}")
    if not num:
        sys.exit("ERROR: no numeric sample columns found")
    if any(re.search(r"(?i)(^|[._ ])(tpm|fpkm|rpkm|cpm|norm|normali[sz]ed|log2?|log2fc|log2foldchange|padj|p[._ ]?value|fold[._ ]?change)([._ ]|$)", str(c)) for c in num):
        warn("some numeric columns look like normalized values or results, not raw counts: check their names")

    ids = df[idc].astype(str).str.strip()
    bad = ids.str.match(SUMMARY)
    if bad.any():
        warn(f"summary rows inside the matrix, remove before analysis: {ids[bad].tolist()}")
    df, ids = df[~bad].reset_index(drop=True), ids[~bad].reset_index(drop=True)
    X = df[num].apply(pd.to_numeric, errors="coerce")

    # identifiers ------------------------------------------------------------------
    print("\n== Identifiers ==")
    ens = ids.str.match(r"^ENS[A-Z]*G\d+")
    kind = ("Ensembl gene id" if ens.mean() > 0.8 else "Entrez id" if ids.str.match(r"^\d+$").mean() > 0.8 else "gene symbol or other")
    org = "unknown"
    if kind.startswith("Ens"):
        p = ids[ens].str.extract(r"^(ENS[A-Z]*?)G\d+")[0].mode()[0]
        org = {"ENS": "human", "ENSMUS": "mouse", "ENSRNO": "rat", "ENSDAR": "zebrafish"}.get(p, p)
    elif kind.startswith("gene"):
        s = ids[ids.str.match(r"^[A-Za-z][A-Za-z0-9-]+$")]
        up, ti = (s == s.str.upper()).mean(), s.str.match(r"^[A-Z][a-z0-9-]+$").mean()
        org = "human (upper case symbols)" if up > 0.8 else "mouse or rat (title case symbols)" if ti > 0.6 else "unknown"
    print(f"type: {kind} | likely organism: {org} (confirm with the method document)")
    symc = next((c for c in ann if c != idc and str(c).lower() in {"gene_name", "symbol", "gene_symbol", "hgnc_symbol", "gene"}), None)
    sym = df[symc].astype(str).str.strip() if symc else (ids if kind.startswith("gene") else ids.str.replace(r"\.\d+$", "", regex=True).map(ENS).fillna(""))
    if ids.duplicated().any():
        warn(f"{ids.duplicated().sum()} duplicated identifiers, e.g. {ids[ids.duplicated()].unique()[:8].tolist()}: find out why, never sum or rename silently")
    if (ids.isin(["", "nan", "None"])).any():
        warn(f"{ids.isin(['', 'nan', 'None']).sum()} empty identifiers")
    if symc:
        d = sym[(sym != "") & (sym != "nan")]
        print(f"symbol column '{symc}': {d.duplicated().sum()} rows share a symbol with another row (keep them apart, label with the gene id)")
    dates = pd.concat([ids[ids.str.match(DATE)], sym[sym.str.match(DATE)]]).unique()
    if len(dates):
        warn(f"{len(dates)} gene names turned into dates by Excel: {dates[:8].tolist()}. Ask for the original text file")
    if ids.str.contains("_PAR_Y").any():
        print(f"note: {ids.str.contains('_PAR_Y').sum()} _PAR_Y rows (second copy of X/Y shared genes); keep the full id")
    if ids.str.startswith("ERCC-").any():
        warn(f"{ids.str.startswith('ERCC-').sum()} ERCC spike-in rows: remove from testing and report them separately")

    # value type ---------------------------------------------------------------------
    print("\n== Values ==")
    if X.isna().any().any():
        warn(f"{int(X.isna().sum().sum())} empty cells: raw counts have zeros, not empty cells")
    X = X.fillna(0)
    lib = X.sum(); whole = float((X == X.round()).to_numpy().mean()); mx = float(X.to_numpy().max())
    if (X.to_numpy() < 0).any():
        kindv = "log or centred values"
    elif ((lib - 1e6).abs() < 5e3).all():
        kindv = "TPM or CPM (every sample sums to 1,000,000)"
    elif mx < 50:
        kindv = "log transformed values"
    elif whole == 1:
        kindv = "raw counts (whole numbers)"
    elif lib.min() > 1e6:
        kindv = "estimated or scaled counts (not whole numbers): Salmon, RSEM or normalized"
    else:
        kindv = "unclear: FPKM or normalized values are possible"
    print(f"value type: {kindv} | whole numbers {100*whole:.1f}% | maximum {mx:,.0f}")
    if whole < 1:
        warn("not whole numbers. Accept only when the source is known (Salmon or RSEM estimated counts, ideally with the gene length table); FPKM, TPM and normalized values cannot be analysed as counts, so ask for the raw counts")
    if whole < 1 and lib.max() / max(lib.min(), 1) < 1.02:
        warn("all samples have almost the same total: the matrix is probably already normalized")

    print("\n== Samples ==")
    S = sym.str.upper()
    q = pd.DataFrame({"reads_million": lib / 1e6, "genes_10_or_more": (X >= 10).sum(), "zeros_%": 100 * (X == 0).mean(),
                      "top_gene_%": 100 * X.max() / lib.replace(0, np.nan)})
    top = X.idxmax()
    q["top_gene"] = [sym[i] if sym[i] not in ("", "nan") else ids[i] for i in top]
    if S.str.startswith("MT-").any():
        q["mito_%"] = 100 * X[S.str.startswith("MT-")].sum() / lib
    if S.isin(HB).any():
        q["haemoglobin_%"] = 100 * X[S.isin(HB)].sum() / lib
    print(q.round(2).to_string())
    if lib.max() / max(lib.min(), 1) > 3:
        warn(f"library sizes differ {lib.max()/max(lib.min(),1):.1f} fold: check depth against group")
    med, mad = q.genes_10_or_more.median(), (q.genes_10_or_more - q.genes_10_or_more.median()).abs().median()
    low = q.index[(med - q.genes_10_or_more) > max(5 * 1.4826 * mad, 0.15 * med)].tolist()
    if low:
        warn(f"few genes detected in: {low}")
    if (lib < 5e6).any():
        warn(f"fewer than 5 million assigned reads in: {lib.index[lib < 5e6].tolist()} (normal for 3' tag libraries: check the kit)")
    if q["top_gene_%"].max() > 10:
        warn("one gene takes more than 10% of the reads in some samples: check rRNA, haemoglobin or a transgene")
    print(f"genes with at least 10 reads in at least one sample (detected): {(X >= 10).any(axis=1).sum():,} | all zero rows: {(X.sum(axis=1) == 0).sum():,}")

    L = np.log2(X / lib * 1e6 + 1); L = L[(X >= 10).any(axis=1)]
    C = L.corr().mask(np.eye(len(num), dtype=bool))
    if len(num) > 1:
        print(f"sample correlation (log2 CPM): lowest median {C.median().min():.3f} ({C.median().idxmin()}), overall median {np.nanmedian(C.to_numpy()):.3f}")
    same = [(i, j) for k, i in enumerate(num) for j in num[k + 1:] if X[i].equals(X[j]) or C.loc[i, j] > 0.9999]
    if same:
        warn(f"columns that are copies of each other: {same}")

    # sex markers ----------------------------------------------------------------------
    xist, y = S == "XIST", S.isin(Y_GENES)
    if xist.any() and y.any():
        cpm = X / lib * 1e6
        sx = pd.DataFrame({"XIST_cpm": cpm[xist].sum(), "Y_genes_cpm": cpm[y].sum()})
        sx["RNA_sex"] = np.where((sx.XIST_cpm > 1) & (sx.Y_genes_cpm < 1), "female",
                                 np.where((sx.XIST_cpm < 1) & (sx.Y_genes_cpm > 1), "male", "unclear"))
        print("\n== Sex marker genes (sample swap check) ==\n" + sx.round(2).to_string())
    else:
        sx = None

    # sample sheet ---------------------------------------------------------------------
    if a.samples:
        print("\n== Sample sheet ==")
        m = load(a.samples, None)
        sc = a.sample_col or m.columns[0]
        ms, cs = set(m[sc].astype(str)), set(map(str, num))
        print(f"{len(ms)} samples in the sheet, {len(cs)} in the matrix, {len(ms & cs)} in both")
        if ms - cs:
            warn(f"in the sheet but not in the matrix: {sorted(ms - cs)}")
        if cs - ms:
            warn(f"in the matrix but not in the sheet: {sorted(cs - ms)}")
        if m[sc].astype(str).duplicated().any():
            warn("duplicated sample names in the sheet")
        if [s for s in map(str, num) if s in ms] != [s for s in m[sc].astype(str) if s in cs]:
            print("note: the order differs between sheet and matrix; match by name, never by position")
        for c in m.columns:
            if c != sc and 1 < m[c].nunique() <= max(12, len(m) // 2):
                print(f"  {c}: {m[c].value_counts(dropna=False).to_dict()}")
        if a.group_col:
            mm = m.set_index(m[sc].astype(str))
            for c in m.columns:
                if c not in (sc, a.group_col) and 1 < m[c].nunique() <= 12 and m[c].nunique() < len(m):
                    t = pd.crosstab(m[c], m[a.group_col])
                    if ((t > 0).sum(axis=1) == 1).all():
                        warn(f"'{c}' never overlaps between groups (each level holds one group): confounded or nested.\n{t.to_string()}")
            g = q.join(mm[a.group_col]).groupby(a.group_col)[["reads_million", "genes_10_or_more"]].median()
            print("median depth by group:\n" + g.round(2).to_string())
        if a.sex_col and sx is None:
            warn("sex check NOT done: XIST and Y chromosome genes were not recognized in this matrix (add gene symbols or Ensembl ids)")
        if a.sex_col and sx is not None:
            mm = m.set_index(m[sc].astype(str)); r = sx.join(mm[a.sex_col])
            code = {"m": "male", "male": "male", "man": "male", "xy": "male", "f": "female", "female": "female", "woman": "female", "xx": "female"}
            said = r[a.sex_col].astype(str).str.strip().str.lower().map(code)
            use = said.notna() & (r.RNA_sex != "unclear"); mis = r[use & (said != r.RNA_sex)]
            if said.isna().any():
                warn(f"recorded sex missing or not readable for {int(said.isna().sum())} of {len(r)} samples "
                     f"(values {sorted(set(r[a.sex_col][said.isna()].astype(str)))[:6]}); use M/F, male/female or XY/XX")
            if not use.any():
                warn("sex check NOT done: no sample could be compared")
            elif len(mis):
                warn(f"recorded sex disagrees with the RNA in: {mis.index.tolist()} (possible sample swap)")
            else:
                print(f"recorded sex agrees with the RNA in {int(use.sum())} of {len(r)} samples; the rest could not be compared"
                      if use.sum() < len(r) else f"recorded sex agrees with the RNA in all {len(r)} samples")


if __name__ == "__main__":
    main()
