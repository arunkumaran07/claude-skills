"""Dump every Excel sheet (all non empty rows) and every Word document in a folder.

Usage: python3 -I inspect_folder.py <folder> [--max-rows N]
Prints to stdout so the whole project can be read in one pass before deciding the design.
"""
import sys, os, argparse

def dump_excel(path, max_rows):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    for ws in wb.worksheets:
        print(f"\n=== EXCEL {os.path.basename(path)} | sheet '{ws.title}' | "
              f"{ws.max_row} rows x {ws.max_column} cols ===")
        if ws.merged_cells.ranges:
            print("merged:", ", ".join(str(r) for r in list(ws.merged_cells.ranges)[:30]))
        shown = 0
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if any(v is not None for v in row):
                vals = ["" if v is None else (f"{v:.6g}" if isinstance(v, float) else str(v))
                        for v in row]
                while vals and vals[-1] == "":
                    vals.pop()
                print(f"r{i}: " + " | ".join(vals))
                shown += 1
                if shown >= max_rows:
                    print(f"... truncated at {max_rows} rows"); break

def dump_csv(path, max_rows):
    print(f"\n=== CSV {os.path.basename(path)} ===")
    with open(path, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if i >= max_rows:
                print("... truncated"); break
            print(line.rstrip())

def dump_docx(path):
    import docx
    d = docx.Document(path)
    print(f"\n=== WORD {os.path.basename(path)} ===")
    for p in d.paragraphs:
        if p.text.strip():
            print(p.text)
    for ti, t in enumerate(d.tables, start=1):
        print(f"--- table {ti} ---")
        for r in t.rows:
            print(" | ".join(c.text.strip() for c in r.cells))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--max-rows", type=int, default=500)
    a = ap.parse_args()
    for root, _, files in os.walk(a.folder):
        for f in sorted(files):
            p = os.path.join(root, f); low = f.lower()
            print(f"\n##### FILE {os.path.relpath(p, a.folder)} ({os.path.getsize(p)} bytes)")
            try:
                if low.endswith((".xlsx", ".xlsm")) and not f.startswith("~$"):
                    dump_excel(p, a.max_rows)
                elif low.endswith((".csv", ".tsv", ".txt")):
                    dump_csv(p, a.max_rows)
                elif low.endswith(".docx") and not f.startswith("~$"):
                    dump_docx(p)
                else:
                    print("(not parsed: open with the matching tool if relevant)")
            except Exception as e:
                print(f"ERROR reading: {e}")

if __name__ == "__main__":
    main()
