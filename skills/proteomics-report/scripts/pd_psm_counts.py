"""Per sample spectral counts (PSMs) from a Proteome Discoverer *_PSMs.txt export.

Usage: python3 -I pd_psm_counts.py <PSMs.txt> [--proteins <Proteins.txt>] [--out counts.tsv]
                                   [--shared each|drop]

Proteome Discoverer protein tables give total PSMs per protein, not per sample, and the
'Abundances Count' columns are numbers of quantified peptides. SAINT needs spectral counts
per sample, so this script counts PSMs per master protein per File ID.

Rules (a common convention for SAINTexpress-spc): PSMs with 'PSM Ambiguity' = Rejected
are dropped; only 'Confidence' = High is kept when the column exists; a PSM whose 'Master
Protein Accessions' lists several proteins is counted for each of them (--shared each,
the default; --shared drop leaves shared PSMs out). Their number is reported either way.
File IDs are renamed to sample identifiers from a sibling *_StudyInformation.txt (or
*_InputFiles.txt). With --proteins, gene symbol (GN=) and protein length ('Number of
AAs', needed for the SAINT prey file) are added for master proteins, only master
proteins are kept, and a count is set to 0 where the protein's 'Found in Sample' status
for that file is not High (matched or quantified only, or not found); the number of
counts and PSMs zeroed is printed. Nothing in the input folder is modified.
"""
import argparse, glob, os, re, sys
import pandas as pd

def sample_map(folder):
    for pat, idc, namec in (("*_StudyInformation.txt", "File ID", "Sample Identifier"),
                            ("*_InputFiles.txt", "File ID", "File Name")):
        hits = glob.glob(os.path.join(folder, pat))
        if hits:
            si = pd.read_csv(hits[0], sep="\t", dtype=str)
            if idc in si.columns and namec in si.columns:
                return {r[idc]: re.sub(r"\.raw$", "", re.split(r"[\\/]", str(r[namec]))[-1])
                        for _, r in si.iterrows()}
    return {}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("psms")
    ap.add_argument("--proteins"); ap.add_argument("--out", default="pd_psm_counts.tsv")
    ap.add_argument("--shared", choices=["each", "drop"], default="each")
    a = ap.parse_args()
    want = {"Master Protein Accessions", "File ID", "PSM Ambiguity", "Confidence"}
    d = pd.read_csv(a.psms, sep="\t", usecols=lambda c: c in want, dtype=str, low_memory=False)
    if not {"Master Protein Accessions", "File ID"} <= set(d.columns):
        sys.exit("PSMs file lacks 'Master Protein Accessions' or 'File ID'")
    n0 = len(d)
    if "PSM Ambiguity" in d.columns:
        d = d[d["PSM Ambiguity"].fillna("") != "Rejected"]
    if "Confidence" in d.columns:
        d = d[d["Confidence"].fillna("") == "High"]
    acc = d["Master Protein Accessions"].fillna("").str.strip()
    unassigned = acc == ""
    shared = acc.str.contains(";")
    print(f"PSMs read {n0}; kept after ambiguity/confidence filter {len(d)}; "
          f"unassigned (not counted) {int(unassigned.sum())}; shared between master "
          f"proteins {int(shared.sum())} "
          f"({'counted for each protein' if a.shared == 'each' else 'not counted'})")
    d = d.assign(acc=acc)[~unassigned]
    if a.shared == "drop":
        d = d[~d["acc"].str.contains(";")]
    else:
        d = d.assign(acc=d["acc"].str.split(r"\s*;\s*")).explode("acc")
        d = d[d["acc"] != ""]
    m = d.pivot_table(index="acc", columns="File ID", aggfunc="size", fill_value=0)
    m = m[sorted(m.columns, key=lambda x: int(re.sub(r"\D", "", x) or 0))]
    p = None
    if a.proteins:
        p = pd.read_csv(a.proteins, sep="\t", dtype=str, low_memory=False)
        if "Master" in p.columns:
            p = p[p["Master"] == "IsMasterProtein"]
        p = p.set_index("Accession")
        n_before = len(m)
        m = m[m.index.isin(p.index)]
        print(f"Master proteins kept: {len(m)} of {n_before} accessions with PSMs")
        found = {}
        for c in p.columns:
            mm = re.match(r"^Found in Sample\b.*?\b(F\d+)\b", c)
            if mm:
                found[mm.group(1)] = c
        if found:
            nz, npsm = 0, 0
            for fid, col in found.items():
                if fid in m.columns:
                    bad = p[col].reindex(m.index).fillna("") != "High"
                    hit = bad & (m[fid] > 0)
                    nz += int(hit.sum()); npsm += int(m.loc[hit, fid].sum())
                    m.loc[bad, fid] = 0
            print(f"Found in Sample filter: {nz} sample-protein counts set to 0 "
                  f"({npsm} PSMs) where the protein was not identified (High) in that sample")
        else:
            print("NOTE: no 'Found in Sample' columns in the proteins file; counts not masked")
    fmap = sample_map(os.path.dirname(os.path.abspath(a.psms)))
    if fmap:
        names = [fmap.get(c, c) for c in m.columns]
        twice = {n for n in names if names.count(n) > 1}
        if twice:
            print(f"WARNING: several files share a sample name {sorted(twice)[:6]}: the File ID is added; "
                  "check whether they are replicates or injections of one sample.")
        m.columns = [f"{n} {c}" if n in twice else n for n, c in zip(names, m.columns)]
        print(f"Columns renamed with sample identifiers ({len(fmap)} files)")
    else:
        print("WARNING: no StudyInformation/InputFiles export found; columns are File IDs")
    m.index.name = "Accession"
    if p is not None:
        info = pd.DataFrame(index=m.index)
        info["Gene"] = p["Description"].str.extract(r"GN=(\S+)", expand=False).reindex(m.index)
        if "Number of AAs" in p.columns:
            info["Length"] = p["Number of AAs"].reindex(m.index)
        miss = info["Gene"].isna().sum()
        print(f"Annotated from Proteins.txt; accessions not among master proteins: {miss}")
        m = info.join(m)
    m.to_csv(a.out, sep="\t")
    cnt = m.select_dtypes("number")
    print(f"Wrote {a.out}: {len(m)} proteins x {cnt.shape[1]} samples; "
          f"PSMs per sample {cnt.sum().min()} to {cnt.sum().max()}")

if __name__ == "__main__":
    main()
