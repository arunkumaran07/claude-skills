"""Parse a facility Material and Methods form (.docx) into fields.

Usage: python3 -I parse_mm_form.py <form.docx> [--json out.json]

Many core facilities collect methods on a Word form: a table of two columns
(field | value) with rows such as Sample Name(s), Date, Investigator Name, PI/Company
Name, Acknowledgment, preparation steps (Lysis, Reduction, Alkylation, Digestion,
Desalting ...), Mass spectrometer, Liquid chromatography system, Chromatography, Buffers,
software, database and Search Parameters. Some templates list every instrument, LC
system and column the facility owns below the table as OPTIONS; those lists say what the
facility owns, not what was used for this project, and are reported separately as
"template_options".

Prints every field in table order, then the fields the report needs, the empty fields,
placeholders still in the text (XX, xx, TBD, ?), and the template options. Nothing is
modified. The report text is written from these fields as paragraphs (see
references/method_document.md); the table is never pasted into the report.
"""
import argparse, json, re, sys
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

KEY_FIELDS = {
    "samples":      r"^sample name",
    "date":         r"^date$",
    "investigator": r"^investigator",
    "pi":           r"^pi\b|^pi/|principal investigator",
    "acknowledgment": r"^acknowledg",
    "ms":           r"^mass spectrometer|^ms system|^instrument",
    "lc":           r"^liquid chromatography system|^lc system",
    "software":     r"software",
    "database":     r"^database",
    "search":       r"^search parameters",
}
PLACEHOLDER = re.compile(r"\b(XX+|xx+|TBD|tbd)\b|\?\?")

def cell_text(c):
    return "\n".join(p.text.strip() for p in c.paragraphs if p.text.strip())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("docx"); ap.add_argument("--json")
    a = ap.parse_args()
    d = docx.Document(a.docx)
    rows, after, seen_table = [], [], False
    section = "main"
    for child in d.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "tbl":
            seen_table = True
            for r in Table(child, d).rows:
                cells, prev = [], None
                for c in r.cells:            # merged cells repeat; keep each once
                    if c._tc is prev:
                        continue
                    prev = c._tc; cells.append(cell_text(c))
                if not any(cells):
                    continue
                key = cells[0].strip().rstrip(":")
                val = "\n".join(x for x in cells[1:] if x).strip()
                # an empty row named like "Sample MS Runs" or "... for Library Generation" opens a section
                if not val and re.search(r"ms runs|library generation", key, re.I):
                    section = key; continue
                rows.append({"field": key, "value": val, "section": section})
        elif tag == "p":
            t = Paragraph(child, d).text.strip()
            if t:
                (after if seen_table else after).append(t)
    if not rows:
        sys.exit("No table found: this is not a two column method form; read it as free text.")

    print(f"File: {a.docx}\nFields in table: {len(rows)}\n")
    cur = None
    for r in rows:
        if r["section"] != cur:
            cur = r["section"]
            if cur != "main":
                print(f"  [section: {cur}]")
        v = r["value"].replace("\n", " / ") if r["value"] else "(EMPTY)"
        print(f"  {r['field']}: {v}")
    secs = sorted({r["section"] for r in rows} - {"main"})
    if secs:
        print(f"\nSections: {secs}. Instrument and software rows repeat per section; the sample "
              "runs section describes the quantified data, the library section only the spectral library.")

    key = {}
    for k, rx in KEY_FIELDS.items():
        hit = next((r for r in rows if re.search(rx, r["field"], re.I) and r["value"]), None) or \
              next((r for r in rows if re.search(rx, r["field"], re.I)), None)
        key[k] = hit["value"] if hit else None
    print("\nFields the report needs:")
    for k, v in key.items():
        print(f"  {k}: {v if v else '(MISSING OR EMPTY)'}")

    empty = [r["field"] for r in rows if not r["value"] and not r["field"].lower().startswith("for gradient")]
    ph = [f"{r['field']}: {m.group(0)}" for r in rows for m in PLACEHOLDER.finditer(r["value"])]
    pointers = [r["field"] for r in rows if re.search(r"see (the )?text file|see attached", r["field"] + " " + r["value"], re.I)]
    print(f"\nEmpty fields (fill from the data files or list as open items): {empty}")
    print(f"Placeholders left in the form: {ph}")
    if pointers:
        print(f"Points to another file (gradient / MS method): {pointers}")
    free = " ".join(r["value"] for r in rows if re.search(r"sample prep|protocol", r["field"], re.I))
    stepvals = " ".join(r["value"] for r in rows if re.search(r"reduction|alkylation|digestion|lysis", r["field"], re.I))
    conc = lambda t: set(re.findall(r"\d+(?:\.\d+)?\s*(?:mM|M\b|ug|µg|min|minutes|hr|h\b|°C)", t))
    if free and stepvals:
        diff = sorted(conc(free) - conc(stepvals))
        if diff:
            print(f"\nCHECK (possible conflict): values in the free text not found in the step rows: {diff}. "
                  "The form disagrees with itself; list it as an open item, do not choose silently.")
    if after:
        print(f"\nTemplate options listed below the table ({len(after)} lines; NOT evidence of what "
              "was used, never copy into Methods):")
        for t in after[:40]:
            print(f"    {t}")
    if a.json:
        json.dump({"rows": rows, "key": key, "empty": empty, "placeholders": ph,
                   "template_options": after}, open(a.json, "w"), indent=2)
        print(f"\nWrote {a.json}")

if __name__ == "__main__":
    main()
