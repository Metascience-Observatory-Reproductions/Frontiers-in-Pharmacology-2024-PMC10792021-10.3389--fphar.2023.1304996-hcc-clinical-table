"""Consistency checks between the supplementary patient table and the paper's text (no generator
needed).

1. The 11 P rows repeat the 11 T1 rows in every data column; which patient numbers appear.
2. Statements in the Results ("Patient clinical information and metabolomics") vs the table.
3. PFS_Event and OS_Event against PFS and OS.
4. Treatment, and the columns that are constant.

Run:  python checks.py      (standard library only)
"""

import csv
from collections import Counter
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")))
t1 = [r for r in rows if r["Group"] == "T1"]
p = [r for r in rows if r["Group"] == "P"]
DATA = [c for c in rows[0] if c not in ("Sample_ID", "Group")]

print("1. T1 and P rows")
same = sum(a[c] == b[c] for a, b in zip(t1, p) for c in DATA)
print(f"   {len(t1)} T1 rows, {len(p)} P rows; {same} of {len(t1) * len(DATA)} data cells "
      f"({len(DATA)} columns) are identical between the T1 row and the P row of the same position")
nums_t = [re.search(r"_(\d+)_T1$", r["Sample_ID"]).group(1) for r in t1]
nums_p = [re.search(r"_P_(\d+)$", r["Sample_ID"]).group(1) for r in p]
print(f"   patient numbers in the Sample_IDs: T1 {','.join(nums_t)}; P {','.join(nums_p)} "
      f"(equal: {nums_t == nums_p}; number 11 is absent)")

print("\n2. Results text vs the table (T1 rows; the P rows are copies)")
ages = [int(r["Age"]) for r in t1]
ts = [float(r["Tumor_Size"]) for r in t1]
print(f"   text: ages 40 to 64            table: {min(ages)} to {max(ages)}")
print(f"   text: tumour sizes 1.17 to 9.49   table: {min(ts)} to {max(ts)}")
sex = Counter(r["Sex"] for r in t1)
print(f"   text: six males and five females   table: {sex['Male']} males and {sex['Female']} females")
print(f"   text: tumour grades G2 to G4       table: {dict(sorted(Counter(r['Grade'] for r in t1).items()))}")
print(f"   text: all non-responsive           table: {dict(Counter(r['Treatment_Response'] for r in t1))}")
pd = Counter(r["PD-L1_Expression"] for r in t1)
print(f"   text: PD-L1 'low to medium'        table: {dict(pd)}")
print(f"   text: TMB 'low to high'            table: {dict(Counter(r['TMB'] for r in t1))}")
msi = Counter(r["MSI"] for r in t1)
print(f"   text: 'predominantly' MSS, 'a few' MSI-H   table: {dict(msi)}")
print(f"   text: previous treatments chemotherapy, surgery, radiation or none   table: "
      f"{dict(Counter(r['Previous_Treatments'] for r in t1))}")
print(f"   text: diabetes and hypertension recorded   table: {dict(Counter(r['Comorbidities'] for r in t1))}")

print("\n3. Event columns (T1 rows, sorted by the survival time)")
for ev, tm in (("PFS_Event", "PFS"), ("OS_Event", "OS")):
    pairs = sorted((float(r[tm]), int(r[ev])) for r in t1)
    print(f"   {ev} by {tm}: " + " ".join(f"{t:g}:{e}" for t, e in pairs))
    last1 = max(t for t, e in pairs if e == 1)
    first0 = min(t for t, e in pairs if e == 0)
    if last1 < first0:
        print(f"     -> {ev} = 1 exactly when {tm} <= {last1:g} (any cut-off in [{last1:g}, {first0:g}) gives the column)")
    else:
        exc = [t for t, e in pairs if e == 1 and t > first0]
        print(f"     -> no cut-off separates it: {ev} = 0 from {tm} = {first0:g}, but {ev} = 1 at {tm} = {', '.join(map(str, exc))}")

print("\n4. Treatment and constant columns")
print(f"   Treatment (T1 rows): {dict(Counter(r['Treatment'] for r in t1))}")
print(f"   Treatment_Response takes {len(set(r['Treatment_Response'] for r in rows))} value in all 22 rows; "
      f"Group takes {sorted(set(r['Group'] for r in rows))}")
