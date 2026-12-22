"""Inspect a proteomics quantification matrix before any analysis.

Usage: python3 -I inspect_proteomics_matrix.py <file> [--sheet NAME] [--id-col NAME]
                                               [--quant FAMILY]

Handles: Spectronaut pivot/ConditionSetup exports (PG.Genes, PG.ProteinGroups ...),
DIA-NN report.pg_matrix.tsv, FragPipe combined_protein.tsv, MaxQuant proteinGroups.txt,
Proteome Discoverer protein exports (Accession, Abundance: F1: ...), and annotated
xlsx matrices whose first rows hold sample metadata (Condition_Label, Timepoint,
Replicate, Batch ...) above one row per protein.

DDA exports hold several quantity families per sample (MaxQuant: LFQ intensity,
Intensity, MS/MS count, iBAQ; FragPipe: MaxLFQ Intensity, Intensity, Spectral Count;
Proteome Discoverer: Abundance, Abundances (Normalized), # PSMs). The script lists them,
analyses one (default: the best intensity; override with --quant "MS/MS count" etc.) and
never mixes families. It also guesses DDA or DIA, and flags sample names that look like
interaction baits or controls (IP, BioID, beads only, IgG, empty vector ...).

Reports: format guess, dimensions, ID columns, metadata rows, sample ID structure, scale
(log2 or linear), missingness, protein IDs per sample (depth), duplicated gene symbols,
symbols that a naive "-[0-9]+$" isoform strip would merge (e.g. IGHV3-7 / IGHV3-23 / H1-2),
contaminant style entries, and subject IDs that look like batch variants of each other.
Nothing is modified.
"""
import argparse, re, sys, collections
import numpy as np, pandas as pd

META_LABELS = {"condition_label", "condition", "group", "timepoint", "time", "replicate",
               "batch", "patientid", "patient", "subject", "sex", "genotype", "treatment",
               "tissue", "run order", "runorder"}
# quantity families: (label, regex on column name, kind); order = default preference
QUANT_FAMILIES = [
    # Spectronaut pivot: "[1] Sample.raw.PG.Quantity"
    ("PG.Quantity", r"^(?:\[\d+\]\s*)?(.+?)(?:\.(?:raw|d|wiff2?|htrms))?\.PG\.Quantity$", "intensity"),
    ("PG.Log2Quantity", r"^(?:\[\d+\]\s*)?(.+?)(?:\.(?:raw|d|wiff2?|htrms))?\.PG\.Log2Quantity$", "intensity"),
    ("LFQ intensity",            r"^LFQ intensity\s+(.+)$",                   "intensity"),
    ("MaxLFQ Intensity",         r"^(.+?)\s+MaxLFQ Intensity$",               "intensity"),
    ("Abundances (Normalized)",  r"^Abundances? \(Normali[sz]ed\):\s*(.+)$",  "intensity"),
    ("Abundance",                r"^Abundances?:\s*(.+)$",                    "intensity"),
    # Proteome Discoverer 3.x tab text export: "Abundance F1 Sample", "Abundances Normalized F1 Sample"
    ("Abundance (PD3)",          r"^Abundance (F\d+)(?: .*)?$",                "intensity"),
    ("Abundances Normalized (PD3)", r"^Abundances Normalized (F\d+)(?: .*)?$", "intensity"),
    ("Abundances Scaled (PD3)",  r"^Abundances Scaled (F\d+)(?: .*)?$",        "scaled"),
    ("Abundances Count (PD3)",   r"^Abundances Count (F\d+)(?: .*)?$",         "quan_count"),
    ("Intensity",                r"^Intensity\s+(.+)$",                       "intensity"),
    ("Intensity (FragPipe)",     r"^(.+?)\s+Intensity$",                      "intensity"),
    ("MS/MS count",              r"^MS/MS count\s+(.+)$",                     "count"),
    ("Spectral Count",           r"^(.+?)\s+(?:Total |Unique )?Spectral Count$", "count"),
    ("# PSMs",                   r"^# PSMs.*?:\s*(.+)$",                      "count"),
    ("iBAQ",                     r"^iBAQ\s+(.+)$",                            "intensity"),
]
CONTROL_TOKENS = r"(?i)(beads?|igg|isotype|mock|empty|\bev\b|_ev_|gfp[_ -]?only|bira[_ -]?only|ligase[_ -]?only|untransfected|parental|no[_ -]?biotin|no[_ -]?bait|ctrl|control|neg)"
BAIT_TOKENS = r"(?i)(\bip\b|_ip_|^ip|coip|co-ip|pulldown|pull-down|flag|\bha\b|_ha_|strep|gfp|bioid|bira|turbo|miniturbo|apex|biotin|bait|_oe_|_oe$|\boe\b|overexpress)"

# numeric annotation columns that are not samples (Spectronaut PG.*, DIA-NN pg_matrix)
NOT_SAMPLES = r"^(PG\..*|N\.Sequences|N\.Proteotypic\.Sequences|Proteotypic|Global\.\w+\.Q\.Value|Lib\.\w+\.Q\.Value)$"

ID_CANDIDATES = ["PG.Genes", "Genes", "Gene", "Gene names", "Gene.names", "GeneName",
                 "PG.ProteinGroups", "Protein.Group", "Protein.Ids", "Protein IDs",
                 "Majority protein IDs", "Protein", "Protein ID", "PG.ProteinAccessions",
                 "Accession", "Gene Symbol", "Description"]

def load(path, sheet):
    if path.lower().endswith((".xlsx", ".xls", ".xlsm")):
        return pd.read_excel(path, sheet_name=sheet or 0, header=None, dtype=object)
    sep = "\t" if path.lower().endswith((".tsv", ".txt")) else ","
    return pd.read_csv(path, sep=sep, header=None, dtype=object, low_memory=False)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--sheet")
    ap.add_argument("--id-col"); ap.add_argument("--quant"); a = ap.parse_args()
    raw = load(a.file, a.sheet)
    print(f"File: {a.file}\nRaw shape: {raw.shape[0]} rows x {raw.shape[1]} columns")

    # header row = first row containing a known ID column name, else row 0
    hdr_row = 0
    for i in range(min(30, len(raw))):
        vals = [str(v).strip() for v in raw.iloc[i].tolist()]
        if any(v in ID_CANDIDATES for v in vals) or (a.id_col and a.id_col in vals):
            hdr_row = i; break
    header = [str(v).strip() for v in raw.iloc[hdr_row].tolist()]
    body = raw.iloc[hdr_row + 1:].reset_index(drop=True)
    body.columns = header

    id_cols = [c for c in header if c in ID_CANDIDATES or c == a.id_col]
    fmt = ("Spectronaut" if any(c.startswith("PG.") for c in header) else
           "DIA-NN pg_matrix" if "Protein.Group" in header else
           "MaxQuant proteinGroups" if "Majority protein IDs" in header else
           "FragPipe combined_protein" if "Protein ID" in header and "Gene" in header else
           "Proteome Discoverer proteins" if "Accession" in header and
               any(re.match(r"^Abundances?[ :(]", c) for c in header) else
           "annotated matrix (metadata rows above proteins)" if header[0] in ("Genes", "Gene") else
           "unknown")
    print(f"Format guess: {fmt}\nHeader row: {hdr_row + 1}\nID columns: {id_cols}")

    # quantity families present (DDA exports hold several per sample)
    fams = {}
    taken = set()
    for lab, rx, kind in QUANT_FAMILIES:
        cols = [c for c in header if c not in taken and re.match(rx, c)
                and not re.search(r"(?i)(combined|razor|unique peptides|sequence coverage)", c)]
        if lab == "Intensity (FragPipe)":
            cols = [c for c in cols if "MaxLFQ" not in c]
        if cols:
            fams[lab] = (cols, kind); taken.update(cols)
    if fams:
        print("Quantity families found: " +
              "; ".join(f"{k} ({v[1]}, {len(v[0])} columns)" for k, v in fams.items()))
    has_counts = any(v[1] == "count" for v in fams.values())
    acq = ("DIA (Spectronaut / DIA-NN export)" if fmt.startswith(("Spectronaut", "DIA-NN")) else
           "probably DDA (spectral counts present)" if has_counts else
           "probably DDA (MaxQuant / FragPipe / Proteome Discoverer export)" if fmt.startswith(("MaxQuant", "FragPipe", "Proteome")) else
           "unknown: read the method document")
    print(f"Acquisition guess: {acq}. Confirm with the method document.")
    chosen = None
    if fams:
        if a.quant:
            chosen = next((k for k in fams if k.lower() == a.quant.lower()), None)
            if chosen is None:
                sys.exit(f"--quant {a.quant!r} not among {list(fams)}")
        else:
            pref = [k for k in fams if fams[k][1] == "intensity"]
            chosen = pref[0] if pref else next(iter(fams))
        print(f"Analysing quantity family: {chosen} (override with --quant)")

    # metadata rows directly under the header (first cell is a metadata label)
    first = body.iloc[:, 0].astype(str).str.strip()
    meta_idx = [i for i in range(min(15, len(body))) if first[i].lower() in META_LABELS]
    meta = body.iloc[meta_idx].set_index(body.columns[0]) if meta_idx else None
    prot = body.drop(index=meta_idx).reset_index(drop=True)

    # sample columns = columns that are mostly numeric in protein rows
    num = prot.apply(pd.to_numeric, errors="coerce")
    frac_num = num.notna().mean()
    nonnull = prot.notna().mean()
    sample_cols = [c for c in prot.columns if c not in id_cols and not str(c).startswith("Found in") and
                   not re.match(NOT_SAMPLES, str(c)) and
                   (frac_num[c] > 0.05 or (nonnull[c] > 0 and frac_num[c] / max(nonnull[c], 1e-9) > 0.95))
                   and c != prot.columns[0]]
    if any(k.endswith("(PD3)") for k in fams):
        print("NOTE (Proteome Discoverer 3.x): 'Abundances Scaled' are rescaled to an average of 100 "
              "and 'Abundances Count' is the number of quantified peptides, not spectral counts. For "
              "SAINT, build per sample PSM counts from *_PSMs.txt with scripts/pd_psm_counts.py.")
    # Proteome Discoverer: keep master proteins only (Proteins.txt also lists isoforms/candidates)
    if "Master" in prot.columns:
        mc = prot["Master"].fillna("(empty)").value_counts().to_dict()
        print(f"Master column: {mc}")
        keep = prot["Master"].astype(str).eq("IsMasterProtein")
        if keep.any():
            prot, num = prot[keep].reset_index(drop=True), num[keep].reset_index(drop=True)
            print(f"Keeping {int(keep.sum())} master protein rows (IsMasterProtein); the rest are "
                  "isoforms or candidates of the same groups and would duplicate symbols.")
    # Proteome Discoverer: F-number to sample name from sibling StudyInformation / InputFiles exports
    fmap = {}
    if any(k.endswith("(PD3)") for k in fams) or fmt.startswith("Proteome"):
        import glob, os
        d = os.path.dirname(os.path.abspath(a.file))
        for pat, idc, namec in (("*_StudyInformation.txt", "File ID", "Sample Identifier"),
                                ("*_InputFiles.txt", "File ID", "File Name")):
            hits = glob.glob(os.path.join(d, pat))
            if hits and not fmap:
                si = pd.read_csv(hits[0], sep="\t", dtype=str)
                if idc in si.columns and namec in si.columns:
                    fmap = {r[idc]: re.sub(r"\.raw$", "", re.split(r"[\\/]", str(r[namec]))[-1])
                            for _, r in si.iterrows()}
                    print(f"Sample names from {os.path.basename(hits[0])}: {len(fmap)} files mapped")
        if not fmap:
            print("WARNING: sample columns are F-numbers only; export StudyInformation or InputFiles "
                  "from Proteome Discoverer, or map F-numbers with the sample annotation.")
    if chosen:
        rx = next(r for l, r, k in QUANT_FAMILIES if l == chosen)
        fam_cols = [c for c in fams[chosen][0] if c in prot.columns]
        bare = {c: re.match(rx, c).group(1).strip() for c in fam_cols}   # sample name only
        if fmap:
            named = {c: fmap.get(v, v) for c, v in bare.items()}
            twice = {n for n, k in collections.Counter(named.values()).items() if k > 1}
            if twice:
                print(f"WARNING: several files share a sample name {sorted(twice)[:6]}: the F-number is added; "
                      "check whether they are replicates or injections of one sample.")
            bare = {c: f"{n} {bare[c]}" if n in twice else n for c, n in named.items()}
        num = num[fam_cols].rename(columns=bare)
        sample_cols = [bare[c] for c in fam_cols]
    X = num[sample_cols]
    print(f"Protein rows: {len(prot)} | sample columns: {len(sample_cols)}")
    print("First sample IDs:", sample_cols[:6])

    if meta is not None:
        print("\nMetadata rows:")
        for lab, row in meta[sample_cols].iterrows():
            cnt = collections.Counter(str(v) for v in row.tolist())
            print(f"  {lab}: {len(cnt)} levels -> {dict(cnt.most_common(8))}")

    # sample ID structure
    toks = [re.split(r"[_\-\s]", s) for s in sample_cols]
    lens = collections.Counter(len(t) for t in toks)
    print(f"\nSample ID token counts: {dict(lens)}  (e.g. {sample_cols[0]!r} -> {toks[0]})")
    if lens and max(lens, key=lens.get) >= 3:
        L = max(lens, key=lens.get)
        for k in range(L):
            vals = collections.Counter(t[k] for t in toks if len(t) == L)
            print(f"  token {k + 1}: {len(vals)} distinct, e.g. {list(vals)[:8]}")
    # interaction experiment tokens (baits and controls) in sample names and metadata
    meta_txt = {c: " ".join(str(v) for v in meta[c].tolist()) if meta is not None and c in meta.columns else ""
                for c in sample_cols}
    ctl = [c for c in sample_cols if re.search(CONTROL_TOKENS, c + " " + meta_txt[c])]
    bait = [c for c in sample_cols if c not in ctl and re.search(BAIT_TOKENS, c + " " + meta_txt[c])]
    if ctl or bait:
        print(f"\nINTERACTION DESIGN? control-like samples ({len(ctl)}): {ctl[:12]}")
        print(f"  bait-like samples ({len(bait)}): {bait[:12]}")
        print("WARNING: confirm bait and matched control assignments with the user and follow "
              "references/interaction_proteomics.md. Token matching is a hint, not the truth.")
        if chosen and ("Normali" in chosen or chosen.startswith("LFQ") or "MaxLFQ" in chosen):
            print(f"NOTE: {chosen} is normalized across samples by the search engine; global "
                  "normalization is questionable between pulldowns and controls (see "
                  "interaction_proteomics.md section 2). Consider --quant with the raw family.")

    # batch-variant subject IDs, e.g. S03 and S03b
    first_tok = collections.Counter(t[0] for t in toks)
    var = [(x, y) for x in first_tok for y in first_tok if x != y and re.fullmatch(re.escape(x) + r"[a-zA-Z]", y)]
    if var:
        print(f"WARNING: prefixes that look like variants of each other {var}: check whether these are "
              "extra draws of the same subjects before counting subjects.")

    # scale and missingness
    vals = X.values.astype(float)
    zeros = np.sum(vals == 0)
    v = vals[np.isfinite(vals) & (vals > 0)]
    is_count = bool(chosen) and fams[chosen][1] == "count"
    if is_count:
        print(f"\nCount data: range {np.nanmin(v):.3g} to {np.nanmax(v):.3g}; median {np.median(v):.3g}; "
              "use for SAINT scoring, not as log2 intensities")
    else:
        print(f"\nValue range {np.nanmin(v):.3g} to {np.nanmax(v):.3g}; median {np.median(v):.3g} -> "
              f"{'looks log2' if np.nanmax(v) < 50 else 'looks linear (log2 transform needed)'}")
    miss = ~np.isfinite(vals) | (vals == 0)
    print(f"Missing (NA or 0): {100 * miss.mean():.1f}% of entries; zeros: {zeros}")
    depth = (~miss).sum(axis=0)
    print(f"Proteins per sample: median {np.median(depth):.0f}, IQR {np.percentile(depth, 25):.0f} to "
          f"{np.percentile(depth, 75):.0f}, range {depth.min()} to {depth.max()}")
    low = [sample_cols[i] for i in np.argsort(depth)[:5]]
    print(f"Lowest depth samples: {low}")
    found = [c for c in prot.columns if str(c).startswith("Found in Sample F")]
    if found:
        flags = collections.Counter(v for c in found for v in prot[c].fillna("not found").astype(str))
        print(f"Proteome Discoverer detection flags across samples: {dict(flags)} "
              "('Peak Found' = quantified by feature mapping without an identification in that run, "
              "comparable to match between runs; say so in Methods)")
    detect = (~miss).mean(axis=1)
    for t in (1.0, 0.7, 0.5):
        print(f"  proteins detected in >= {int(t * 100)}% of samples: {(detect >= t).sum()}")

    # protein identifiers
    gene_col = next((c for c in id_cols if "gene" in c.lower()), None)
    if gene_col is None and "Description" in prot.columns:   # Proteome Discoverer: GN= in Description
        prot = prot.copy()
        prot["_GN"] = prot["Description"].astype(str).str.extract(r"GN=(\S+)", expand=False).fillna("")
        gene_col = "_GN"
    gene_col = gene_col or prot.columns[0]
    genes = prot[gene_col].astype(str).str.strip()
    first_sym = genes.map(lambda s: [z.strip() for z in re.split(r"[;,]", s) if z.strip()][:1] or [""]).str[0]
    dup = first_sym[first_sym.duplicated(keep=False) & (first_sym != "")]
    print(f"\nGene column: {gene_col!r}; multi-gene groups (';'): {genes.str.contains(';').sum()}; "
          f"duplicated first symbols: {dup.nunique()} symbols over {len(dup)} rows")
    if len(dup):
        print("  e.g.", dict(collections.Counter(dup).most_common(8)))
    stripped = first_sym.str.replace(r"-[0-9]+$", "", regex=True)
    merged = stripped[stripped.duplicated(keep=False)]
    extra = merged.nunique() - dup.nunique() if len(merged) else 0
    hy = first_sym[first_sym.str.contains(r"-[0-9]+$")]
    print(f"Symbols ending in -number (real gene names such as IGHV3-23, H1-2, HLA-DRB1 style): {len(hy)}")
    if extra > 0:
        groups = collections.Counter(merged)
        print(f"WARNING: a '-[0-9]+$' strip would MERGE distinct genes into {len(groups)} labels "
              f"({sum(groups.values())} rows), e.g. {dict(groups.most_common(6))}. Never strip suffixes "
              "from gene symbols; strip isoform suffixes only from UniProt accessions.")
    cont = genes[genes.str.contains(r"^(?:CON__|REV__|CCM|cRAP|KRT\d)", regex=True)]
    print(f"Contaminant / decoy style IDs: {len(cont)} e.g. {cont.head(5).tolist()}")
    na_gene = (genes.isin(["", "nan", "None"])).sum()
    print(f"Rows without a gene symbol: {na_gene}")

if __name__ == "__main__":
    main()
