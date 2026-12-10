# ProteinMPNN Design — Trp-cage Case Study

A reproducible, dry-lab protein sequence-design case built around **ProteinMPNN** and **ESMFold**, run locally in **SciForge** with an English interface.

This repository is a case study, not a wet-lab validation and not the official ProteinMPNN repository. It demonstrates the full computational path:

```text
PDB backbone
  → ProteinMPNN sequence design
  → ESMFold structure prediction
  → pLDDT / RMSD / sequence-property scoring
  → ranked report and structures
```

---

## Paper

**Robust deep learning-based protein sequence design using ProteinMPNN**  
J. Dauparas, I. Anishchenko, N. Bennett, H. Bai, R. J. Ragotte, L. F. Milles, B. I. M. Wicky, A. Courbet, R. J. de Haas, N. Bethel, P. J. Y. Leung, T. F. Huddy, S. Pellock, D. Tischer, F. Chan, B. Koepnick, H. Nguyen, A. Kang, B. Sankaran, A. K. Bera, N. P. King, D. Baker  
*Science* **378**, 49–56 (2022).  
DOI: [10.1126/science.add2187](https://doi.org/10.1126/science.add2187)

ProteinMPNN is a message-passing neural network that designs amino-acid sequences for a given protein backbone. The official implementation and weights are available at [dauparas/ProteinMPNN](https://github.com/dauparas/ProteinMPNN).

---

## Case at a glance

| Item | Value |
|---|---|
| Backbone | Trp-cage TC5b, PDB [1L2Y](https://www.rcsb.org/structure/1L2Y), first NMR model, chain A |
| Length | 20 amino acids |
| Native sequence | `NLYIQWLKDGGPSSGRPPPS` |
| Sequence designer | ProteinMPNN `v_48_020` |
| Designs requested | 8 |
| Designs folded | 6 |
| Structure predictor | ESMFold public API |
| Best design | `mpnn_8` — `AALAEWEARGGAAAGLPRPT` |
| Best mean pLDDT | **0.92** |
| Best RMSD to 1L2Y | **0.73 Å** (`mpnn_8`); best overall `mpnn_2` at **0.58 Å** |

---

## Results

ProteinMPNN generated eight sequences from the Trp-cage backbone. Six returned ESMFold structures; two requests failed with HTTP 504 from the public API and were excluded from ranking.

| Design | Sequence | ProteinMPNN score | Sequence recovery | Mean pLDDT | Min pLDDT | RMSD to 1L2Y |
|---|---|---:|---:|---:|---:|---:|
| `mpnn_8` | `AALAEWEARGGAAAGLPRPT` | 1.1014 | 0.30 | **0.92** | 0.83 | **0.73 Å** |
| `mpnn_2` | `EALQRWLARGGANSGEPRPV` | 1.1964 | 0.40 | 0.91 | 0.83 | **0.58 Å** |
| `mpnn_7` | `EALREWEARGGENAGLPRPV` | 1.1659 | 0.30 | 0.90 | 0.83 | 0.79 Å |
| `mpnn_3` | `EALQRWRALGGEKAGLPPPV` | 1.2286 | 0.35 | 0.87 | 0.80 | 1.40 Å |
| `mpnn_6` | `EALQQWLARGGENAGLPRPL` | 1.2114 | 0.40 | 0.87 | 0.78 | 0.74 Å |
| `mpnn_4` | `QARQEWLAQGGENAGRPAPV` | 1.2036 | 0.40 | 0.84 | 0.75 | 0.99 Å |

### Interpretation

- `mpnn_8` has the highest model confidence (mean pLDDT 0.92) and still folds close to the input backbone (RMSD 0.73 Å).
- `mpnn_2` has the best structural agreement (RMSD 0.58 Å).
- All six validated designs differ substantially from the wild type (sequence recovery 0.30–0.40), while ESMFold still places them near the Trp-cage fold. This is consistent with the intended ProteinMPNN behaviour: the backbone constrains the fold; the sequence can be redesigned.
- ESMFold pLDDT is a model-confidence score, not a measurement of experimental stability.

---

## Screenshots from the local SciForge run

The case was executed locally in SciForge, in English, without a collaboration project or cloud task.

### English prompt in a local SciForge thread

![Local English prompt](screenshots/01-local-english-prompt.png)

### Local DSH agent running the pipeline

![Local agent running](screenshots/02-local-agent-running.png)

### Local agent executing shell steps

![Local agent tool calls](screenshots/05-local-agent-tool-calls.png)

### English case files

![English case files](screenshots/03-case-files.png)

### English report

![English report](screenshots/04-english-report.png)

---

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── data/
│   ├── 1L2Y-first-model.pdb      # input backbone, first NMR model
│   └── native.fasta              # native Trp-cage sequence
├── results/
│   ├── proteinmpnn-designs.fa    # raw ProteinMPNN output
│   ├── scores.csv                # ESMFold validation and ranking
│   ├── summary.json              # machine-readable result summary
│   ├── pipeline-run.log          # ProteinMPNN run log
│   └── structures/               # six ESMFold PDB structures
├── scripts/
│   ├── prepare_input.py          # extract first model + native sequence
│   └── fold_and_score.py         # ESMFold folding + ranking
├── screenshots/                  # key SciForge screenshots
└── docs/
    └── PROCESS.md                # English process record
```

---

## Quick start

### 1. Prerequisites

- Python 3.11+
- PyTorch (CPU is sufficient for a 20-residue design)
- Internet access for the ESMFold public API
- ProteinMPNN official code and model weights

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Fetch ProteinMPNN

```bash
git clone https://github.com/dauparas/ProteinMPNN.git third_party/ProteinMPNN
```

The weights used here are:

```text
third_party/ProteinMPNN/vanilla_model_weights/v_48_020.pt
```

### 3. Prepare the input backbone

```bash
python scripts/prepare_input.py \
  --source data/1L2Y-first-model.pdb \
  --case-root .
```

This writes the cleaned first model and native FASTA under `inputs/`.

### 4. Run ProteinMPNN

```bash
python third_party/ProteinMPNN/protein_mpnn_run.py \
  --pdb_path inputs/1L2Y-first-model.pdb \
  --pdb_path_chains A \
  --num_seq_per_target 8 \
  --sampling_temp 0.1 \
  --seed 37 \
  --batch_size 1 \
  --out_folder results/mpnn \
  --path_to_model_weights third_party/ProteinMPNN/vanilla_model_weights
```

Copy the generated FASTA into the results directory:

```bash
cp results/mpnn/seqs/1L2Y-first-model.fa results/proteinmpnn-designs.fa
```

### 5. Fold and rank

```bash
python scripts/fold_and_score.py
```

This calls the ESMFold API, writes `results/structures/*.pdb`, and regenerates `results/scores.csv` and `results/summary.json`.

> The public ESMFold endpoint is rate-limited and may return HTTP 504. The script retries each sequence up to three times and skips sequences that still fail.

---

## Method details

### Input

PDB 1L2Y is an NMR ensemble. Only the first model and chain A are used. The 20-residue sequence is:

```text
NLYIQWLKDGGPSSGRPPPS
```

### ProteinMPNN

- Model: `v_48_020`
- Sampling temperature: `0.1`
- Random seed: `37`
- Batch size: `1`
- Designed chain: `A`
- Sequences requested: `8`

### ESMFold

Each designed sequence is submitted to:

```text
POST https://api.esmatlas.com/foldSequence/v1/pdb/
Content-Type: text/plain
```

The returned PDB B-factor column is interpreted as pLDDT on a 0–1 scale.

### Scoring

For each design:

- **Mean / minimum pLDDT** — ESMFold confidence over all Cα atoms.
- **RMSD to 1L2Y** — Kabsch alignment of design Cα atoms to the native first-model Cα atoms.
- **Sequence recovery** — fraction of positions identical to the wild type.
- **GRAVY** — Kyte–Doolittle hydropathy average.
- **Net charge** — approximate sum at pH 7.4 using D/E = −1, K/R = +1, H = +0.1.

Ranking in `scores.csv` is by mean pLDDT descending, then RMSD ascending. The README table highlights both the highest-confidence design and the best-RMSD design.

---

## Scientific limitations

- **No wet-lab validation.** No expression, purification, binding, stability, or immunogenicity experiments were performed.
- **No target binding.** This case redesigns a standalone mini-protein; it does not design a binder to a target.
- **Small model protein.** Trp-cage is 20 residues. Results should not be extrapolated to large proteins or therapeutic candidates.
- **Public folding service.** ESMFold API availability, rate limits, and model version are outside this repository's control. Two of eight designs failed with HTTP 504.
- **Confidence is not stability.** pLDDT measures model confidence, not experimental folding free energy or thermostability.
- **Single seed.** The case uses one seed and eight samples; it is not a benchmark of ProteinMPNN's design success rate.

---

## Reproduction notes

- The reported table comes from the artifacts in `results/`.
- `results/pipeline-run.log` records the ProteinMPNN generation step.
- `results/structures/` contains the six ESMFold PDBs used for scoring.
- `screenshots/` documents the English local SciForge session used for the run.
- The local SciForge model route was `sciforge-router` backed by `deepseek-v4.1-flash-1017`.

If you rerun the public ESMFold API at a different time, you may get different structures or additional 504 failures. Keep the checked-in results if you need the exact table above.

---

## Citation

If you use ProteinMPNN, cite the original paper:

```bibtex
@article{dauparas2022proteinmpnn,
  title   = {Robust deep learning-based protein sequence design using ProteinMPNN},
  author  = {Dauparas, J. and Anishchenko, I. and Bennett, N. and Bai, H. and Ragotte, R. J. and Milles, L. F. and Wicky, B. I. M. and Courbet, A. and de Haas, R. J. and Bethel, N. and Leung, P. J. Y. and Huddy, T. F. and Pellock, S. and Tischer, D. and Chan, F. and Koepnick, B. and Nguyen, H. and Kang, A. and Sankaran, B. and Bera, A. K. and King, N. P. and Baker, D.},
  journal = {Science},
  volume  = {378},
  number  = {6615},
  pages   = {49--56},
  year    = {2022},
  doi     = {10.1126/science.add2187}
}
```

If you use ESMFold, cite the ESM Metagenomic Atlas work:

```bibtex
@article{lin2023esmfold,
  title   = {Evolutionary-scale prediction of atomic-level protein structure with a language model},
  author  = {Lin, Z. and Akin, H. and Rao, R. and Hie, B. and Zhu, Z. and Lu, W. and Smetanin, N. and Verkuil, R. and Kabeli, O. and Shmueli, Y. and dos Santos Costa, A. and Fazel-Zarandi, M. and Sercu, T. and Candido, S. and Rives, A.},
  journal = {Science},
  volume  = {379},
  number  = {6637},
  pages   = {1123--1130},
  year    = {2023},
  doi     = {10.1126/science.deq1000}
}
```

---

## Acknowledgements

- ProteinMPNN authors for the model, code, and weights.
- ESMFold / ESM Atlas team for the public folding endpoint.
- SciForge for the local English agent workspace used to execute and document this case.
