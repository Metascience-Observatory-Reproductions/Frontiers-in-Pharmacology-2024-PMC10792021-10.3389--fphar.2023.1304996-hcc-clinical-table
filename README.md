# Reproducing data in "Transcriptomic and metabolomic analysis of peri-tumoral hepatic tissue in hepatocellular carcinoma: unveiling the molecular landscape of immune checkpoint therapy resistance" with a random number generator

**Summary**
- The paper's supplementary patient table (`Table1.XLSX`, 11 patients, 22 rows) has 11 of its columns reproduced
  exactly, **121 of 121 cells**, by NumPy's legacy generator seeded with 0: age, sex, tumour size,
  PFS, OS, PD-L1 expression, TMB, MSI, previous treatments, comorbidities and smoking history.
- The columns are consecutive draws of one stream, in the spreadsheet's column order: 22 draws per
  column, the first 11 of which are the table's rows. No stream position was searched for.
- The paper describes the table as the patients' clinical information. It does not say anywhere that
  any values were simulated or randomly generated.
- The tumour grade column matches the same stream in 7 of 11 cells; the other 4 are cells where the
  generator gives G1 and the table shows G2 or G3.

## Paper

Bi H., Feng K., Wang X., Zheng P., Qu C., Ma K. "Transcriptomic and metabolomic analysis of
peri-tumoral hepatic tissue in hepatocellular carcinoma: unveiling the molecular landscape of
immune checkpoint therapy resistance." *Frontiers in Pharmacology* 2024; 14: 1304996.
[doi:10.3389/fphar.2023.1304996](https://doi.org/10.3389/fphar.2023.1304996) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC10792021).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The Results section "Patient clinical information and metabolomics" says: "The study incorporated
a cohort comprising 22 distinct samples, originating from 11 patients, with each patient
contributing a pair of samples collected before and after Atezolizumab treatment (Supplementary
Table S1)". The Methods (Sample collection) say patients were "prospectively enrolled" and
that "11 patients, providing a total of 22 samples, were selected for further analysis"; a later sentence
says the cohort was "refined down to 12 patients". The Data availability statement points to the
omics data at CNCB (BioProject PRJCA021673) and does not mention this table. The article text contains
none of simulated, random, synthetic, seed, hypothetical or example.

`Table1.XLSX` is the supplementary spreadsheet that holds this clinical table: 22 rows, 18 columns,
transcribed in `table1.csv` with the paper's own column names. Rows 1-11 are Group `T1`
(pre-treatment, "T1" in the paper's Figure 3) and rows 12-22 are Group `P` (post-treatment). **The
11 P rows repeat the 11 T1 rows in all 16 data columns**; only `Sample_ID` and `Group` differ.
The Sample_IDs carry patient numbers 1-10 and 12.

## Finding

```python
import numpy as np

np.random.seed(0)
age   = np.random.randint(40, 75, 22)
sex   = np.random.choice(["Male", "Female"], 22)
size  = np.random.uniform(1, 10, 22)      # Tumor_Size, printed to 2 decimals
pfs   = np.random.uniform(3, 24, 22)      # PFS
os_   = np.random.uniform(6, 36, 22)      # OS
grade = np.random.choice(["G1", "G2", "G3", "G4"], 22)
pdl1  = np.random.choice(["Low", "Medium", "High"], 22)
tmb   = np.random.choice(["Low", "Medium", "High"], 22)
msi   = np.random.choice(["MSI-H", "MSS"], 22)
prev  = np.random.choice(["Chemotherapy", "Radiation", "Surgery", "None"], 22)
comor = np.random.choice(["Hypertension", "Diabetes", "None"], 22)
smoke = np.random.choice(["Yes", "No"], 22)
# the table's 11 T1 rows are element 0-10 of each array
```

The Statistical analysis section says the analysis used Python 3.7.

- **Numbers.** Age is an integer in 40-64 (the draw's upper bound is 73-76; the data cannot say which).
  Tumor_Size is uniform on [1, 10), PFS on [3, 24) and OS on [6, 36), each printed to 2 decimals.
  Every printed value equals the draw rounded to 2 decimals; the largest difference is 4.73e-03 (half a printed unit is 5.00e-03).
- **Categories.** Each is an `np.random.choice` over the labels shown. Their order is read from
  the data; the never-observed G1 is placed first.
- **Stream positions.** The columns follow each other without a gap, from 32-bit word 0 (Age) to 365
  (Smoking_History). The 11th OS value (row 11, 26.77) is the 11th draw of the OS column.
- **The P rows** are not draws 12-22 of each column (0 of 44 numeric cells equal); they repeat the T1 rows.

Run `python replay.py`; it regenerates the draws, writes `compare.csv` and exits non-zero unless
every claimed cell is equal. The last line it prints is:

    121 of 121 claimed cells reproduced exactly (11 columns x 11 patients, numbers at the printed 2 decimals).

### Published vs generated (T1 rows; 9 of the 12 columns)

Rows 3, 4, 8, 9 are omitted here; `compare.csv` has all rows and all 12 columns. The Grade cells that
differ are rows 5, 6, 7 and 10.

| Row | | Age | Sex | Tumor_Size | PFS | OS | Grade | PD-L1_Expression | TMB | MSI |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | published | 40 | Male | 4.73 | 12.21 | 24.15 | G4 | Low | Medium | MSS |
| | generated | 40 | Male | 4.73 | 12.21 | 24.15 | G4 | Low | Medium | MSS |
| 2 | published | 43 | Female | 3.38 | 23.76 | 28.18 | G3 | High | Low | MSS |
| | generated | 43 | Female | 3.38 | 23.76 | 28.18 | G3 | High | Low | MSS |
| 5 | published | 59 | Male | 6.12 | 6.39 | 9.61 | G2 | Low | High | MSS |
| | generated | 59 | Male | 6.12 | 6.39 | 9.61 | G1 | Low | High | MSS |
| 6 | published | 61 | Female | 1.17 | 16.72 | 14.88 | G3 | Low | Medium | MSI-H |
| | generated | 61 | Female | 1.17 | 16.72 | 14.88 | G1 | Low | Medium | MSI-H |
| 7 | published | 63 | Male | 6.56 | 8.32 | 9.56 | G2 | Medium | Medium | MSI-H |
| | generated | 63 | Male | 6.56 | 8.32 | 9.56 | G1 | Medium | Medium | MSI-H |
| 10 | published | 64 | Female | 9.49 | 6.34 | 7.92 | G2 | Low | Low | MSI-H |
| | generated | 64 | Female | 9.49 | 6.34 | 7.92 | G1 | Low | Low | MSI-H |
| 11 | published | 52 | Female | 7.14 | 5.32 | 26.77 | G2 | Medium | Low | MSS |
| | generated | 52 | Female | 7.14 | 5.32 | 26.77 | G2 | Medium | Low | MSS |
## Supporting observations (`python checks.py`)

1. **The P rows are copies.** All 176 data cells (16 columns x 11 rows) of the P rows equal the
   T1 row of the same position. This is consistent with the paper's "pair of samples" per patient.
2. **Some statements in the Results differ from the table.** The text and the table agree on
   age (40 to 64), tumour size (1.17 to 9.49), grades (G2 to G4) and all patients non-responsive.
   They differ here:
   - Sex: the text says "six males and five females"; the table has 4 males and 7 females.
   - PD-L1: the text says expression ranges "from low to medium"; the table has Low 6, Medium 2, High 3.
   - MSI: the text says MSS predominates "with a few instances" of MSI-H; the table has MSS 7, MSI-H 4.
3. **PFS_Event follows PFS.** It is 1 exactly when PFS is 8.32 or less; any cut-off between 8.32
   and 12.21 gives the column.
4. **OS_Event almost follows OS.** It is 0 at OS = 24.15 and 28.18 and 1 at every other value,
   including 26.77, so no single cut-off gives it.

## Not explained

- **Grade, 4 cells.** Rows 5, 6, 7 and 10 draw G1; the table shows G2, G3, G2 and G2. The other
  7 equal the draw, and the table has no G1, as the text says ("G2 to G4"). Whether the G1 cells
  were replaced afterwards was not tested.
- **Treatment, PFS_Event, OS_Event.** Treatment has 3 patients on "Atezolizumab，bevacizumab"
  (rows 2, 5, 7) and 8 on "Atezolizumab". The two event columns look derived from PFS and OS
  (observations 3-4) but the rule was not found. `python search_unexplained.py` asks whether 11
  fair two-way draws at any of 6,000 stream offsets equal each column: 4 offsets for Treatment,
  6 for PFS_Event, 3 for OS_Event, against about 5.8 expected by chance, none in words 366-600 just after
  the last reproduced column. A `rngdetect screen` of these columns and Grade (`screen/`) found
  no hit; 11 values are too few for it.
- **The Age upper bound** (73 to 76) and the label order of each `choice` are not fixed by the data.
- **Why 22 draws per column** when the table holds 11 distinct rows is not explained.

## Open checks

- Whether the Figure 4 PCA of clinical variables used this table: not checked.
- Whether the authors have an earlier version of the table (thesis, preprint): not searched.

## Technical notes

`randint(40, 75)` accepts a masked 32-bit word 35 times in 64; a three-way `choice` accepts 3
in 4; each `uniform` double uses two words. `replay.py` prints the words each column takes:
Age 0-35, Sex 36-57, Tumor_Size 58-101, ... Smoking_History 344-365. Only the legacy
`RandomState` API is involved.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table1.XLSX [Sheet1], column 'Tumor_Size' | `np.random.seed(0)`, then `1 + 9 * np.random.random_sample(40)` | — | 29–39 | 11 of 11 |
| F1B2 | Table1.XLSX [Sheet1], column 'PFS' | `np.random.seed(0)`, then `3 + 21 * np.random.random_sample(62)` | — | 51–61 | 11 of 11 |
| F1B3 | Table1.XLSX [Sheet1], column 'OS' | `np.random.seed(0)`, then `6 + 30 * np.random.random_sample(83)` | — | 73–82 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table1.csv` | the supplementary table `Table1.XLSX`, transcribed with the paper's column names |
| `replay.py` | regenerates the draws with NumPy only, compares the T1 rows, writes `compare.csv`, exits non-zero on a mismatch |
| `compare.csv` | published, generated and diff for each of the 12 columns of the 11 T1 rows |
| `checks.py` | the T1/P copies, text-vs-table and event-column checks |
| `search_unexplained.py` | searches the stream for Treatment, PFS_Event and OS_Event |
| `screen/` | the `rngdetect screen` output for Treatment, Grade and the event columns |
| `requirements.txt` | `numpy` |
| `sources/` | the downloaded spreadsheet (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python search_unexplained.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declare financial support was received for the research, authorship, and/or publication of this article. This study was generously funded by the National Natural Science Foundation of China under the grant numbers 81672857 and 82073346. Additional support was provided by the Chongqing Technological Innovation and Application Project with grant number cstc2018jscx-msybX0130."
