#!/usr/bin/env python3
"""Pass or fail gate for a finished RNA-seq report folder.

A report is ready only when this script exits 0. It checks things that must hold for
every report and can be checked by a program, so they do not depend on anyone
remembering them:

  1. Files: the PDF, the R script, the results workbook, analysis_plan.md and both
     expert review files (each with a transcriptomics and a statistics verdict) are in the
     output folder.
  2. Required wording: the analysis and supervision sentences from the lab profile
     (references/lab_profile.md) word for word, where the RNA was prepared and sequenced, the
     AI disclosure on page 1, Key Points and Plain Language Summary.
  3. Numbers: every number in Report_output/report_numbers.json (written by the R
     script) equals the same key in Report_output/audit_numbers.json (written by the
     independent Python recomputation from the raw files), and every key listed in
     "in_text" appears in the PDF text.
  4. House rules a program can see: no P or q value printed as 0, no en or em dashes.
  5. Plain words for biologists: no statistics terms (P, q, FDR, log2, test names,
     imputation, AUC, PCA, ...) in the Summary of Findings, Key Points, Plain Language
     Summary or Conclusions. Those details belong in Methods, legends and the workbook.
  6. RNA-seq rules: no wording carried over from another report type (listed in the lab
     profile), no unfilled placeholder, a "Zero and low counts" subsection in Methods, and no
     gene name turned into a date in the workbook.

Usage:
  python3 report_gate.py <output folder> --lab-profile <skill>/references/lab_profile.md
                         [--pdf FILE] [--tol 0.005]

<output folder> is the Report_<date> folder: the R script at its top level and
everything else under Report_output/. Results go to Report_output/gate_result.json and
a summary on stdout. Exit codes: 0 all checks passed, 1 at least one check failed,
2 the gate itself could not run (bad arguments, unreadable PDF).

report_numbers.json and audit_numbers.json:
  {"numbers": {"n_samples": 48, "n_genes_tested": 16000, "n_higher_KO_vs_WT": 312},
   "in_text": ["n_samples", "n_genes_tested"]}
Use the same keys in both files. "in_text" is read from report_numbers.json only.
Integers must match exactly; other numbers within --tol (relative).

Fix the analysis or the report when this fails. Do not edit this script, the required
wording or the expected values to make it pass.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PROFILE_FIELDS = {
    "analysis sentence": "Sentence on data analysis and report preparation",
    "supervision sentence": "Sentence on supervision",
    "carry over": "Staff or wording from other report types",
}


def profile_sentences(path):
    """Read the contributions sentences from the lab profile (text after the colon)."""
    out = {}
    for line in Path(path).read_text().splitlines():
        for key, label in PROFILE_FIELDS.items():
            if line.strip().startswith("- " + label):
                out[key] = line.split(":", 1)[1].strip() if ":" in line else ""
    return out


AI_HEADING = "Artificial Intelligence (AI) Disclosure"
AI_TEXT = "AI was used in preparation of this document. AI may make mistakes."


def norm(s):
    """Join hyphenated line breaks, unify quotes, collapse whitespace."""
    s = s.replace("\u00ad", "")
    s = re.sub(r"(\w)-\n\s*(\w)", r"\1\2", s)
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()


def pdf_pages(pdf):
    try:
        out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True,
                             text=True, check=True).stdout
        pages = out.split("\f")
    except (OSError, subprocess.CalledProcessError):
        from pypdf import PdfReader
        pages = [p.extract_text() or "" for p in PdfReader(str(pdf)).pages]
    pages = [p for p in pages if p.strip()] or [""]
    return pages


# Statistics terms that biologist readers should not meet in the summary sections.
JARGON_I = [r"\blog\s?2\b", r"\blog2FC\b", r"\bFDR\b", r"false discovery",
            r"\bq\s?(?:value|-value|[=<>\u2264])", r"\bP\s?(?:value|-value|[=<>\u2264])",
            r"adjusted P\b", r"Benjamini", r"Hochberg", r"\bBH\b", r"\blimma\b",
            r"moderated", r"empirical Bayes", r"\bt[\s-]test", r"\bANOVA\b", r"Tukey",
            r"Kruskal", r"Wilcoxon", r"Mann[\s-]Whitney", r"\bimput\w*", r"permutation",
            r"cross[\s-]validat\w*", r"\bAUC\b", r"\bROC\b", r"balanced accuracy",
            r"elastic net", r"random forest", r"\bt-?SNE\b", r"\bPCA\b",
            r"principal component", r"confidence interval", r"coefficient of variation",
            r"standard deviation",
            r"(?:linear|logistic|Cox|ridge|lasso|Poisson) regression|regression (?:model|analys[ie]s|coefficient)",
            r"\blog(?:arithmic)?\s?FC\b|\blog fold[\s-]change", r"\bWald\b", r"Fisher'?s? exact", r"\bWelch",
            r"covariate", r"mixed model",
            r"\bBFDR\b", r"\bORA\b", r"hypergeometric", r"z[\s-]score",
            r"variance", r"\bnominal\b", r"\bDESeq2?\b", r"\bedgeR\b", r"\bvoom\b",
            r"normali[sz]ed counts?", r"negative binomial", r"dispersion", r"size factor", r"shrunken|shrinkage",
            r"\bTPM\b", r"\bCPM\b", r"\b[RF]PKM\b", r"\bGSEA\b", r"\bpadj\b"]
JARGON_CS = [r"\bSAINT\w*", r"\bSD\b", r"\bCV\b", r"\bCI\b", r"\bSEM\b"]


def segment(text, start, end=None, words=None):
    """Text after a heading, up to `end`. Headings also appear on the contents page,
    which comes first, so use the last occurrence that has text after it (the body)."""
    best = ""
    for m in re.finditer(re.escape(start), text):
        rest = text[m.end():]
        if end:
            j = rest.find(end)
            rest = rest[:j] if j >= 0 else ""
        if words:
            rest = " ".join(rest.split()[:words])
        if len(rest.split()) >= 3:
            best = rest
    return best


def jargon(seg):
    hits = []
    for pat in JARGON_I:
        hits += [m.group(0) for m in re.finditer(pat, seg, re.I)]
    for pat in JARGON_CS:
        hits += [m.group(0) for m in re.finditer(pat, seg)]
    return sorted(set(h.strip() for h in hits))


def load_numbers(path):
    d = json.loads(Path(path).read_text())
    if "numbers" not in d or not isinstance(d["numbers"], dict):
        raise ValueError(f"{path.name} has no 'numbers' object")
    return d


def same(a, b, tol):
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, int) and isinstance(b, int):
        return a == b
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return str(a) == str(b)
    if a == b:
        return True
    if a.is_integer() and b.is_integer():      # counts match exactly, also when written as 16139.0
        return False
    return abs(a - b) <= tol * max(abs(a), abs(b))


def number_forms(v):
    if isinstance(v, bool):
        return []
    if isinstance(v, int) or (isinstance(v, float) and v.is_integer() and abs(v) >= 10):
        i = int(v)
        return sorted({str(i), f"{i:,}", f"{i:,}".replace(",", " ")})
    if isinstance(v, float):
        forms = set()
        for d in (1, 2, 3):
            forms.add(f"{v:.{d}f}")
        return sorted(forms)
    return [str(v)]


def in_text(v, text):
    for f in number_forms(v):
        if re.search(r"(?<![\d.,])" + re.escape(f) + r"(?![\d]|[.,]\d)", text):
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--lab-profile", required=True, help="the skill's lab_profile.md")
    ap.add_argument("--pdf", default=None, help="PDF to check (default: newest in "
                    "Report_output)")
    ap.add_argument("--tol", type=float, default=0.005)
    a = ap.parse_args()

    root = Path(a.folder)
    ro = root / "Report_output"
    if not ro.is_dir():
        print(f"GATE ERROR: {ro} not found", file=sys.stderr)
        return 2
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "result": "PASS" if ok else "FAIL",
                        "detail": detail})

    # 1. Files ----------------------------------------------------------------------
    pdfs = sorted(ro.glob("*.pdf"), key=lambda p: p.stat().st_mtime)
    pdf = Path(a.pdf) if a.pdf else (pdfs[-1] if pdfs else None)
    check("report PDF present", pdf is not None and pdf.is_file(),
          str(pdf) if pdf else "no PDF in Report_output")
    scripts = list(root.glob("*.R"))
    check("R script at top level", len(scripts) >= 1,
          ", ".join(s.name for s in scripts) or "none")
    xlsx = [x for x in ro.glob("*.xlsx") if not x.name.startswith("~$")]
    check("results workbook present", len(xlsx) >= 1,
          ", ".join(x.name for x in xlsx) or "none")
    check("analysis_plan.md present", (ro / "analysis_plan.md").is_file())
    for f in ("EXPERT_REVIEW_plan.md", "EXPERT_REVIEW_report.md"):
        p = ro / f
        body = p.read_text(errors="replace") if p.is_file() else ""
        parts = re.split(r"(?mi)^#+\s*(transcriptomics|statistics) reviewer\b.*$", body)
        found = {}
        for who, block in zip(parts[1::2], parts[2::2]):
            v = re.findall(r"(?m)^[\s*]*VERDICT[\s*]*:[\s*]*(.+)$", block)
            v = v[-1].strip(" *.") if v else ""         # the latest round counts
            if re.match(r"(APPROVE|READY|REVISE|STOP|NOT READY)\b", v) and "|" not in v:
                found[who.lower()] = v                  # an unfilled template line is no verdict
        missing = [w for w in ("transcriptomics", "statistics") if w not in found]
        check(f"{f} holds a transcriptomics and a statistics review with a VERDICT", not missing,
              "missing file" if not body else "no verdict from: " + ", ".join(missing) if missing
              else str(found))
        stop = [f"{w}: {v}" for w, v in found.items() if v.startswith(("STOP", "NOT READY"))]
        check(f"{f} has no open STOP or NOT READY", not stop, "; ".join(stop))

    # 2. Required wording ------------------------------------------------------------
    if pdf is None or not pdf.is_file():
        text, page1, raw_text = "", "", ""
    else:
        try:
            pages = pdf_pages(pdf)
        except Exception as e:  # noqa: BLE001
            print(f"GATE ERROR: cannot read {pdf}: {e}", file=sys.stderr)
            return 2
        raw_text = "\n".join(pages)
        text = norm(raw_text)
        page1 = norm(pages[0])
    prof = profile_sentences(a.lab_profile)
    for key in ("analysis sentence", "supervision sentence"):
        want = prof.get(key, "")
        if not want:
            check(f"{key} word for word", False,
                  f"empty in {a.lab_profile}: fill in the lab profile first")
        else:
            check(f"{key} word for word", norm(want) in text, want)
    check("AI disclosure heading and text on page 1",
          AI_HEADING in page1 and AI_TEXT in page1, AI_TEXT)
    check("Contributions say where the RNA was prepared and sequenced",
          "RNA preparation and sequencing were performed" in page1,
          "sentence from method_document.md rule 3")
    check("Key Points present", "Key Points" in text)
    check("Plain Language Summary present", "Plain Language Summary" in text)

    # 3. Numbers ---------------------------------------------------------------------
    rn_p, an_p = ro / "report_numbers.json", ro / "audit_numbers.json"
    rn = an = None
    for p, label in ((rn_p, "report_numbers.json (from the R script)"),
                     (an_p, "audit_numbers.json (independent Python recomputation)")):
        try:
            d = load_numbers(p)
            ok, det = len(d["numbers"]) > 0, f"{len(d['numbers'])} numbers"
        except FileNotFoundError:
            d, ok, det = None, False, "missing"
        except (ValueError, json.JSONDecodeError) as e:
            d, ok, det = None, False, f"unreadable: {e}"
        check(f"{label} present", ok, det)
        if p == rn_p:
            rn = d
        else:
            an = d
    if rn and an:
        R, A = rn["numbers"], an["numbers"]
        unchecked = sorted(set(R) - set(A))
        check("every reported number was recomputed independently", not unchecked,
              ("not in audit_numbers.json: " + ", ".join(unchecked)) if unchecked else
              f"{len(R)} keys")
        bad = [f"{k}: report {R[k]} vs audit {A[k]}" for k in sorted(set(R) & set(A))
               if not same(R[k], A[k], a.tol)]
        check("reported numbers equal the independent recomputation", not bad,
              "; ".join(bad) if bad else f"tolerance {a.tol}")
        listed = rn.get("in_text", [])
        unknown = [k for k in listed if k not in R]
        absent = [f"{k}={R[k]}" for k in listed if k in R and not in_text(R[k], text)]
        check("numbers listed in in_text appear in the PDF", not unknown and not absent,
              "; ".join((["not in numbers: " + ", ".join(unknown)] if unknown else []) +
                        (["not found in text: " + ", ".join(absent)] if absent else []))
              or f"{len(listed)} found")

    # 4. House rules a program can see ----------------------------------------------
    zeros = sorted(set(m.group(0) for m in re.finditer(
        r"\b[PpQq]\s*(?:value\s*)?=\s*0(?:\.0+)?(?![\d.]*[1-9])(?![\deE])", text)))
    check("no P or q value printed as 0", not zeros, ", ".join(zeros))
    dashes = sorted(set(re.findall(r".{0,25}[\u2013\u2014].{0,25}", text)))[:5]
    check("no en or em dashes", not dashes, " | ".join(dashes))

    # 5. Plain words in the summary sections --------------------------------------
    p1 = page1.split(AI_HEADING)[0]
    sof = p1.split("Summary of Findings", 1)[1] if "Summary of Findings" in p1 else ""
    kp = segment(text, "Key Points", "Plain Language Summary")
    pls = (segment(text, "Plain Language Summary", "Limits of this study are listed")
           or segment(text, "Plain Language Summary", words=170))
    # Headings stand alone on their line. A mention inside a sentence or an appendix must not
    # move the end of the Conclusions section.
    concl = ""
    heads = [m for m in re.finditer(r"(?m)^[ \t\f]*(?:\d+[ \t]+)?(Conclusions|Standing Limitations)[ \t]*$", raw_text)]
    for h1, h2 in zip(heads, heads[1:]):
        if h1.group(1) == "Conclusions" and h2.group(1) == "Standing Limitations":
            concl = norm(raw_text[h1.end():h2.start()])
    last_sl = -1 if concl else text.rfind("Standing Limitations")
    if last_sl > 0:
        k = text.rfind("Conclusions", 0, last_sl)
        concl = text[k + len("Conclusions"):last_sl] if k >= 0 else ""
    for name, seg in (("Summary of Findings", sof), ("Key Points", kp),
                      ("Plain Language Summary", pls), ("Conclusions", concl)):
        if not seg.strip():
            check(f"plain words in {name}", False, "section not found in the PDF text")
            continue
        hits = jargon(seg)
        check(f"plain words in {name}", not hits,
              ("statistics terms: " + ", ".join(hits)) if hits else "")

    # 6. RNA-seq rules ---------------------------------------------------------------
    carry = [w for w in (norm(z) for z in prof.get("carry over", "").split(";")) if w and w in text]
    check("no wording carried over from another report type", not carry, ", ".join(carry))
    ph = sorted(set(re.findall(r"<[A-Za-z][^<>=]{2,60}>|\bTODO\b|\bTBD\b|\bXXX+\b|\[not stated[^\]]*\]", text)))
    check("no unfilled placeholder", not ph, ", ".join(ph[:5]))
    check("Methods has a Zero and low counts subsection", "Zero and low counts" in text)
    dates = []
    try:
        import datetime
        import openpyxl
        for x in xlsx:
            wb = openpyxl.load_workbook(x, read_only=True, data_only=True)
            for ws in wb.worksheets:
                rows = ws.iter_rows(values_only=True)
                head = [str(h).lower() if h is not None else "" for h in next(rows, ())]
                cols = [i for i, h in enumerate(head) if h in ("symbol", "label", "gene", "gene_id", "genes")]
                for row in rows:
                    for i in cols:
                        v = row[i] if i < len(row) else None
                        if isinstance(v, (datetime.date, datetime.datetime)) or (
                                isinstance(v, str) and re.match(r"^\d{1,2}-(Mar|Sep|Dec|Oct|Apr)$", v)):
                            dates.append(f"{ws.title}: {v}")
        check("no gene name turned into a date in the workbook", not dates, "; ".join(dates[:5]))
    except Exception as e:  # noqa: BLE001
        check("no gene name turned into a date in the workbook", False, f"could not read: {e}")

    # Write -------------------------------------------------------------------------
    failed = [r for r in results if r["result"] == "FAIL"]
    out = {"folder": str(root), "lab_profile": a.lab_profile, "pdf": str(pdf) if pdf else None,
           "passed": not failed, "n_checks": len(results), "n_failed": len(failed),
           "checks": results}
    (ro / "gate_result.json").write_text(json.dumps(out, indent=2))
    print(f"REPORT GATE {'PASSED' if not failed else 'FAILED'}: "
          f"{len(results) - len(failed)}/{len(results)} checks passed ({pdf.name if pdf else 'no PDF'})")
    for r in failed:
        print(f"  FAIL {r['check']}" + (f": {r['detail']}" if r['detail'] else ""))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
