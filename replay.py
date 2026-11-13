"""Regenerate the patient table of PMC10792021 from np.random.seed(0).

Paper: "Transcriptomic and metabolomic analysis of peri-tumoral hepatic tissue in hepatocellular
carcinoma: unveiling the molecular landscape of immune checkpoint therapy resistance", Frontiers
in Pharmacology 2024, 14:1304996. https://doi.org/10.3389/fphar.2023.1304996

The supplementary spreadsheet Table1.XLSX (transcribed in table1.csv) has 22 rows: 11 patients
with a pre-treatment sample (Group T1) and a post-treatment sample (Group P) each. The 11 P rows
repeat the 11 T1 rows in every data column (see checks.py). This script draws, from one seeded
stream and in the spreadsheet's column order, 22 values per column and compares the first 11
with the T1 rows:

    np.random.seed(0)
    Age                 np.random.randint(40, 75, 22)
    Sex                 np.random.choice(['Male', 'Female'], 22)
    Tumor_Size          np.random.uniform(1, 10, 22)     (printed to 2 decimals)
    PFS                 np.random.uniform(3, 24, 22)
    OS                  np.random.uniform(6, 36, 22)
    Grade               np.random.choice(['G1', 'G2', 'G3', 'G4'], 22)
    PD-L1_Expression    np.random.choice(['Low', 'Medium', 'High'], 22)
    TMB                 np.random.choice(['Low', 'Medium', 'High'], 22)
    MSI                 np.random.choice(['MSI-H', 'MSS'], 22)
    Previous_Treatments np.random.choice(['Chemotherapy', 'Radiation', 'Surgery', 'None'], 22)
    Comorbidities       np.random.choice(['Hypertension', 'Diabetes', 'None'], 22)
    Smoking_History     np.random.choice(['Yes', 'No'], 22)

Claimed (reproduced) cells: every column above except Grade, 11 columns x 11 patients = 121.
Grade is reported separately: 7 of its 11 cells equal the draw; the other 4 are the cells where
the draw is G1 and the table shows G2 or G3 (see README, "Not explained").

Run:  python replay.py      (needs only numpy; exits non-zero if any claimed cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 22          # draws per column (11 patients x 2 samples)
SHOWN = 11      # the table's T1 rows: the first 11 draws of each column

rows = list(csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")))
t1 = [r for r in rows if r["Group"] == "T1"]
p = [r for r in rows if r["Group"] == "P"]
assert len(t1) == SHOWN and len(p) == SHOWN

# --- the generating recipe ---------------------------------------------------------------
np.random.seed(0)
_prev = [624]
words = {}      # column -> (first 32-bit word, last 32-bit word + 1) of the stream it uses


def track(name, start):
    pos = np.random.get_state()[2]
    used = (pos - _prev[0]) % 624
    words[name] = (start[0], start[0] + used)
    start[0] += used
    _prev[0] = pos


cursor = [0]
gen, raw = {}, {}
raw["Age"] = np.random.randint(40, 75, N)
track("Age", cursor)
raw["Sex"] = np.random.choice(["Male", "Female"], N)
track("Sex", cursor)
raw["Tumor_Size"] = np.random.uniform(1, 10, N)
track("Tumor_Size", cursor)
raw["PFS"] = np.random.uniform(3, 24, N)
track("PFS", cursor)
raw["OS"] = np.random.uniform(6, 36, N)
track("OS", cursor)
raw["Grade"] = np.random.choice(["G1", "G2", "G3", "G4"], N)
track("Grade", cursor)
raw["PD-L1_Expression"] = np.random.choice(["Low", "Medium", "High"], N)
track("PD-L1_Expression", cursor)
raw["TMB"] = np.random.choice(["Low", "Medium", "High"], N)
track("TMB", cursor)
raw["MSI"] = np.random.choice(["MSI-H", "MSS"], N)
track("MSI", cursor)
raw["Previous_Treatments"] = np.random.choice(["Chemotherapy", "Radiation", "Surgery", "None"], N)
track("Previous_Treatments", cursor)
raw["Comorbidities"] = np.random.choice(["Hypertension", "Diabetes", "None"], N)
track("Comorbidities", cursor)
raw["Smoking_History"] = np.random.choice(["Yes", "No"], N)
track("Smoking_History", cursor)

NUMERIC = {"Tumor_Size", "PFS", "OS"}
INTEGER = {"Age"}
COLUMNS = list(raw)
CLAIMED = [c for c in COLUMNS if c != "Grade"]


def generated_text(col, i):
    v = raw[col][i]
    if col in NUMERIC:
        return f"{v:.2f}"
    if col in INTEGER:
        return str(int(v))
    return str(v)


# --- compare with the published table ----------------------------------------------------
header = ["row", "Sample_ID_T1", "Sample_ID_P"]
for c in COLUMNS:
    header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
out = []
ok = {c: 0 for c in COLUMNS}
for i, r in enumerate(t1):
    line = {"row": i + 1, "Sample_ID_T1": r["Sample_ID"], "Sample_ID_P": p[i]["Sample_ID"]}
    for c in COLUMNS:
        pub = r[c]
        same = pub == generated_text(c, i)
        ok[c] += same
        if c in NUMERIC:
            g = float(raw[c][i])
            d = float(pub) - g
            line.update({f"{c}_published": pub, f"{c}_generated": repr(g), f"{c}_diff": f"{d:.2e}"})
        elif c in INTEGER:
            g = int(raw[c][i])
            d = int(pub) - g
            line.update({f"{c}_published": pub, f"{c}_generated": str(g), f"{c}_diff": "0" if d == 0 else str(d)})
        else:
            line.update({f"{c}_published": pub, f"{c}_generated": str(raw[c][i]), f"{c}_diff": ""})
    out.append(line)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, header)
    w.writeheader()
    w.writerows(out)

print("column                words(32-bit)   reproduced")
for c in COLUMNS:
    a, b = words[c]
    print(f"{c:<20} {a:>5}-{b - 1:<5}      {ok[c]} of {SHOWN}" + ("   (not claimed, see README)" if c == "Grade" else ""))

# The 11 draws that would belong to rows 12-22 are not what the P rows contain. Compared on the
# four numeric columns only (the categorical columns would agree by chance about half the time).
CONT = ["Age", "Tumor_Size", "PFS", "OS"]
other = sum(p[i][c] == generated_text(c, SHOWN + i) for c in CONT for i in range(SHOWN))
print(f"\nP rows vs draws 12-22 of Age, Tumor_Size, PFS, OS: {other} of {len(CONT) * SHOWN} cells equal "
      "(the P rows repeat the T1 rows instead)")
bad = [(i + 1, raw["Grade"][i], r["Grade"]) for i, r in enumerate(t1) if r["Grade"] != str(raw["Grade"][i])]
print(f"Grade: {ok['Grade']} of {SHOWN} cells equal the draw; patients where the draw is G1 and the table differs: "
      + ", ".join(f"{n} (draw {d}, table {t})" for n, d, t in bad))

total = len(CLAIMED) * SHOWN
good = sum(ok[c] for c in CLAIMED)
print(f"\n{good} of {total} claimed cells reproduced exactly ({len(CLAIMED)} columns x {SHOWN} patients, "
      "numbers at the printed 2 decimals).")
sys.exit(0 if good == total else 1)
