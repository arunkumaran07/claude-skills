"""Create the SYNTHETIC workbook read by example_two_matrix_group_report.R.

Usage: python3 make_example_data.py <output folder>

Writes example_amino_acid_panel_plasma_liver.xlsx. Every value is drawn from a random
number generator with invented group effects. The file holds no measurement from any real
study and must not be interpreted biologically.

Layout (typical of a core facility results sheet): one block per matrix, a header row that
starts with "Sample ID", a units row, then one row per sample. Each analyte has three
columns: ng per extract, ng/mL and uM.
"""
import os
import sys

import numpy as np
from openpyxl import Workbook

# analyte: molecular weight, invented typical plasma uM, invented typical liver uM
ANALYTES = {
    "Ornithine": (132.16, 50.0, 150.0), "Arginine": (174.20, 100.0, 30.0),
    "Citrulline": (175.19, 60.0, 20.0), "ADMA": (202.25, 0.50, 1.0),
    "SDMA": (202.25, 0.30, 0.60), "MMA": (188.23, 0.15, 0.40),
    "Proline": (115.13, 90.0, 120.0),
}
GROUPS = ["A", "B", "C", "D"]
# invented fold effects relative to group A
EFFECT = {("D", "Arginine"): 1.6, ("D", "Ornithine"): 1.8, ("D", "Citrulline"): 1.7,
          ("C", "Citrulline"): 1.3}
BLOCKS = [("Plasma", 50, 5, 1), ("Liver", 75, 6, 2)]  # matrix, uL extracted, n per group, MW index


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rng = np.random.default_rng(2026)
    animal = {(g, r, a): rng.normal(0, 0.15) for g in GROUPS for r in range(1, 7)
              for a in ANALYTES}
    wb = Workbook()
    ws = wb.active
    ws.title = "Results"
    ws.append(["SYNTHETIC EXAMPLE DATA: not from a real study"])
    ws.append([])
    for matrix, vol, n_rep, idx in BLOCKS:
        head, units = ["Sample ID", None], [None, None]
        for a in ANALYTES:
            head += [a, None, None]
            units += [f"ng/{vol}uL", "ng/mL", "uM"]
        ws.append(head)
        ws.append(units)
        for g in GROUPS:
            for r in range(1, n_rep + 1):
                row = [f"{g}{r}" if matrix == "Plasma" else f"{matrix} {g}{r}", None]
                for a, spec in ANALYTES.items():
                    um = spec[idx] * EFFECT.get((g, a), 1.0) * float(
                        np.exp(animal[(g, r, a)] + rng.normal(0, 0.12)))
                    ng_ml = um * spec[0]
                    row += [ng_ml * vol / 1000, ng_ml, um]
                ws.append(row)
        ws.append([])
    os.makedirs(sys.argv[1], exist_ok=True)
    out = os.path.join(sys.argv[1], "example_amino_acid_panel_plasma_liver.xlsx")
    wb.save(out)
    print("Wrote", out)


if __name__ == "__main__":
    main()
