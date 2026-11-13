"""Search np.random.seed(0)'s stream for the three columns that the recipe in replay.py does not
explain: Treatment, PFS_Event and OS_Event (11 two-valued cells each, T1 rows).

For every 32-bit-word offset 0..5,999 it asks whether 11 consecutive draws of a fair two-way
choice, np.random.choice([a, b], 11) or np.random.randint(0, 2, 11), equal the column (with
either labelling). A fair two-way choice uses one bit of one 32-bit word per value, so the
bits are read directly from the word stream. Treatment_Response (one value) and Group are
constant and take no draws.

Run:  python search_unexplained.py      (needs numpy)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
t1 = [r for r in csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")) if r["Group"] == "T1"]
cols = {
    "Treatment": [0 if r["Treatment"] == "Atezolizumab" else 1 for r in t1],
    "PFS_Event": [int(r["PFS_Event"]) for r in t1],
    "OS_Event": [int(r["OS_Event"]) for r in t1],
}
N_WORDS = 6000
words = np.random.RandomState(0).randint(0, 2**32, size=N_WORDS, dtype=np.uint32)   # raw words
bits = (words & 1).astype(int)
# replay.py's twelve columns use words 0-365; the next unused word is 366
print("column      matches in 6,000 offsets   expected by chance   first offsets   any at or after 366 and < 600?")
for name, c in cols.items():
    c = np.array(c)
    hits = [o for o in range(N_WORDS - 10) if (bits[o:o + 11] == c).all() or ((1 - bits[o:o + 11]) == c).all()]
    exp = 2 * (N_WORDS - 10) / 2**11
    print(f"{name:<11} {len(hits):>6}                     {exp:>6.1f}               {hits[:6]}   "
          f"{[h for h in hits if 366 <= h < 600]}")
