# Protein Modality Understanding & Interaction

A local **SciForge** case study for multimodal protein understanding and interaction. The system routes text, sequence, structure, and image inputs through a text model, a vision model, and deterministic protein-analysis tools, then combines the results into a scientific answer.

This repository is a dry-lab demonstration. It is **not** a wet-lab validation, a target-binding campaign, or a clinical result.

<p align="center">
  <img src="images/structure-overview.png" alt="Trp-cage C-alpha trace" width="48%">
  <img src="images/design-comparison.png" alt="Native vs design" width="48%">
</p>

---

## Table of contents

- [Overview](#overview)
- [What is implemented](#what-is-implemented)
- [System architecture](#system-architecture)
- [Inputs and data provenance](#inputs-and-data-provenance)
- [Model router configuration](#model-router-configuration)
- [Multimodal interaction results](#multimodal-interaction-results)
- [Quantitative tool route](#quantitative-tool-route)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Reproduction](#reproduction)
- [Local SciForge session](#local-sciforge-session)
- [Scientific interpretation](#scientific-interpretation)
- [Limitations](#limitations)
- [Security and secrets](#security-and-secrets)
- [Appendix: LaTeX report](#appendix-latex-report)
- [References](#references)

---

## Overview

Protein understanding is not a single-modality problem. A scientist may need to combine:

- a paper or protocol (text),
- a FASTA sequence,
- a PDB/mmCIF structure,
- a rendered structure image or a figure panel,
- and a quantitative tool result.

This project demonstrates that combination on a small, reproducible case: **Trp-cage TC5b (PDB 1L2Y)** and a **ProteinMPNN** design (`mpnn_8`).

The goal is not to build a general protein foundation model. The goal is to show a clean **modality → route → interaction** loop:

```text
text / sequence / structure / image
        │
        ▼
  modality router
  ├─ text route   → language model
  ├─ vision route → multimodal model
  └─ tool route   → local structure/sequence tools
        │
        ▼
  grounded answer + evidence
```

---

## What is implemented

| Capability | Status | Evidence |
|---|---|---|
| Text understanding | Done | `reports/text-route.md` |
| Sequence input | Done | `inputs/native.fasta` |
| Structure input (PDB) | Done | `inputs/1L2Y-first-model.pdb`, `inputs/mpnn_8.pdb` |
| Structure rendering | Done | `images/structure-overview.png`, `images/design-comparison.png` |
| Image upload in local SciForge thread | Done | `reports/sciForge-local-session.md` |
| Multi-turn follow-up on the same image | Done | `Pro12` follow-up |
| Vision model route | Done | image questions answered by `deepseek-v4.1-flash-1017` |
| Tool route | Done | Kabsch RMSD, pLDDT, contacts |
| Agent tool call inside SciForge | Done | `RMSD = 0.7651 Å` all-backbone; `0.73 Å` Cα |

---

## System architecture

```text
┌──────────────────────────────┐
│ Inputs                       │
│  text, FASTA, PDB, PNG       │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│ SciForge Model Router        │
│  text route                  │
│  vision route                │
│  tool route                  │
└──────────────┬───────────────┘
               │
     ┌─────────┼─────────┐
     ▼         ▼         ▼
  language   image     Python tools
   model     model     (RMSD, pLDDT,
                       contacts, render)
     └─────────┼─────────┘
               ▼
      grounded multimodal answer
```

### Why three routes

- **Text route** handles the paper/method context, explains inverse folding, and states evidence limits.
- **Vision route** handles rendered structures and figure-like inputs; it is not used for quantitative geometry.
- **Tool route** handles anything that must be exact: Kabsch alignment, pLDDT statistics, contact maps, and rendering.

The important design choice is that the vision model is not asked to estimate RMSD from pixels. Geometry is computed by tools; the vision model describes what it sees.

---

## Inputs and data provenance

### Protein pair

| Item | Value |
|---|---|
| Target | Trp-cage TC5b |
| PDB | [1L2Y](https://www.rcsb.org/structure/1L2Y) |
| Model used | first NMR model, chain A |
| Length | 20 aa |
| Native sequence | `NLYIQWLKDGGPSSGRPPPS` |
| Design | `mpnn_8` |
| Design sequence | `AALAEWEARGGAAAGLPRPT` |

### Files

```text
inputs/1L2Y-first-model.pdb   first NMR model, chain A
inputs/mpnn_8.pdb             ESMFold structure of the design
inputs/native.fasta           native sequence
inputs/paper-excerpt.md       short method excerpt for text routing
```

### Why 1L2Y

Trp-cage is small enough to render and analyze quickly, has a well-defined hydrophobic core and polyproline helix, and is a useful stress test for a multimodal pipeline: the fold is visible in a simple Cα trace, while the quantitative claims still require coordinates.

---

## Model router configuration

The example profile is in [`config/router-profile.example.json`](config/router-profile.example.json). It contains no API key.

```json
{
  "visionMode": "native",
  "textReasoner": {
    "baseUrl": "https://discovery-api.intern-ai.org.cn/v1",
    "model": "deepseek-v4.1-flash-1017"
  },
  "translators": {
    "vision": {
      "baseUrl": "https://discovery-api.intern-ai.org.cn/v1",
      "model": "deepseek-v4.1-flash-1017"
    }
  }
}
```

### `visionMode: native`

`native` means:

> If the main text model declares image input, send images directly to the main model.

The vision translator is configured to the same model as a fallback for profiles whose main model is text-only. The router catalog used for this run reported `input_modalities: ["text", "image"]`.

### Rate limits

The upstream endpoint returned intermittent HTTP 429 during the run. The Q&A script retries with backoff and records only successful answers. A 429 is a service condition, not a schema or configuration error.

---

## Multimodal interaction results

Full transcript: [`reports/multimodal-qa.md`](reports/multimodal-qa.md).

| # | Modality | Question | Answer |
|---|---|---|---|
| Q1 | image + text | What does the structure image show? | Trp-cage TC5b Cα trace, colored N→C, labeled residues |
| Q2 | image + text | Name a labeled residue other than Lys8 | `Ser20` |
| Q3 | image + text | Does the blue design follow the grey native? | `Yes` |
| Q4 | tool + text | Interpret the structure-analysis JSON | `mpnn_8`, RMSD `0.734 Å`; no experimental proof |

### Text route

Full answer: [`reports/text-route.md`](reports/text-route.md).

The text model explained:

- ProteinMPNN is an inverse-folding model: it learns backbone-compatible sequences rather than memorizing the native sequence.
- A 30% identity design can still satisfy hydrophobic packing and hydrogen-bond constraints.
- pLDDT is a predictor confidence score, not thermodynamic stability.

### What the vision route was *not* asked to do

The vision route was not asked to output a precise RMSD. It described the fold, labels, and visual agreement. The exact number came from the tool route. This separation is intentional and is the main scientific safeguard in the project.

---

## Quantitative tool route

`analysis/structure-analysis.json`:

```json
{
  "native": {
    "pdb": "1L2Y first model",
    "residues": 20,
    "ca_contacts_8a": 80
  },
  "design": {
    "name": "mpnn_8",
    "sequence": "AALAEWEARGGAAAGLPRPT",
    "mean_plddt": 0.9155,
    "rmsd_to_native": 0.734
  },
  "hydrophobic_core": ["Trp6", "Leu7", "Pro17", "Pro18", "Pro19"]
}
```

### Metrics

| Metric | Method | Value |
|---|---|---|
| Cα RMSD | Kabsch superposition, 20 Cα atoms | `0.734 Å` |
| All-backbone RMSD | Kabsch over 80 N/Cα/C/O atoms | `0.7651 Å` |
| Mean pLDDT | ESMFold B-factor, 0–1 | `0.9155` |
| Native Cα contacts | Cα–Cα ≤ 8 Å | `80` |
| Hydrophobic core | visual/sequence annotation | Trp6, Leu7, Pro17–19 |

The SciForge agent tool call independently returned:

```text
RMSD = 0.77 Å (0.7651 Å)
Cα-only RMSD = 0.73 Å
```

with SVD and Horn quaternion implementations agreeing to `1e-4`.

### Native-sequence control and design selection

A native-sequence control prevents a self-consistency result from being read as design success. Folding the wild-type sequence `NLYIQWLKDGGPSSGRPPPS` with ESMFold and aligning it to 1L2Y gives a Cα RMSD of **0.5115 Å**, closer to the native backbone than the 0.734 Å of `mpnn_8`. The design is therefore a workflow demonstration, not an improvement over the native sequence.

ProteinMPNN generated eight sequences. Six returned ESMFold structures; `mpnn_1` and `mpnn_5` failed with HTTP 504. `mpnn_8` was selected after validation because it had the highest mean pLDDT among the six, not by a pre-registered rule. The repository does not claim that this post-hoc choice is optimal.

---

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── router-profile.example.json
├── inputs/
│   ├── 1L2Y-first-model.pdb
│   ├── mpnn_8.pdb
│   ├── native.fasta
│   └── paper-excerpt.md
├── images/
│   ├── structure-overview.png
│   └── design-comparison.png
├── analysis/
│   ├── image-summary.json
│   └── structure-analysis.json
├── reports/
│   ├── multimodal-qa.json
│   ├── multimodal-qa.md
│   ├── text-route.md
│   ├── sciForge-local-session.md
│   └── qa-run.log
├── scripts/
│   ├── render_structure.py
│   └── multimodal_qa.py
└── report/
    ├── main.tex
    └── README.md
```

---

## Quick start

### Requirements

- Python 3.11+
- `numpy`, `pandas`, `matplotlib`
- A running SciForge Model Router at `http://127.0.0.1:3892/v1`
- A model route with image input for the vision questions

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
```

### Render the images

```bash
python scripts/render_structure.py
```

Outputs:

```text
images/structure-overview.png
images/design-comparison.png
analysis/image-summary.json
```

### Ask the multimodal questions

Set the router runtime key in the shell only:

```bash
export SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY=...
python scripts/multimodal_qa.py
```

The script builds data-URI image parts, calls the router, retries 429, and writes:

```text
reports/multimodal-qa.json
reports/multimodal-qa.md
```

Never commit the runtime key.

---

## Reproduction

### Input preparation

The first NMR model and native sequence are already in `inputs/`. To rebuild them:

```bash
python scripts/prepare_input.py \
  --source data/1L2Y-first-model.pdb \
  --case-root .
```

This is optional for the checked-in case.

### ProteinMPNN

The design and ESMFold structures are included. To regenerate the design from scratch, use the official ProteinMPNN repository:

```bash
git clone https://github.com/dauparas/ProteinMPNN.git third_party/ProteinMPNN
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

### Folding and scoring

The case used ESMFold:

```text
POST https://api.esmatlas.com/foldSequence/v1/pdb/
Content-Type: text/plain
```

The returned PDB B-factor column is interpreted as pLDDT on a 0–1 scale.

---

## Local SciForge session

The actual local interaction is documented in [`reports/sciForge-local-session.md`](reports/sciForge-local-session.md).

```text
attach structure-overview.png
  → “Describe this protein structure image…”
  → Trp-cage TC5b / 1L2Y description

same thread, follow-up
  → “Name one labeled residue other than Lys8”
  → Pro12

tool call
  → Kabsch RMSD
  → 0.7651 Å all-backbone / 0.73 Å Cα
```

This is a local SciForge thread.

---

## Scientific interpretation

The case supports a narrow claim:

> For a 20-residue mini-protein, a multimodal pipeline can combine a rendered structure, a text explanation, and a deterministic geometry tool to produce a grounded description of the fold and the design.

It does **not** support claims about:

- experimental foldability,
- thermodynamic stability,
- binding affinity,
- expression,
- immunogenicity,
- or generalization to large proteins.

The strongest evidence in the repository is the separation of concerns:

- vision describes appearance,
- text explains method,
- tools compute geometry.

---

## Limitations

1. **Small protein.** Trp-cage is 20 residues; it is a toy model for multimodal interaction, not a benchmark.
2. **Dry-lab only.** No wet-lab experiments were performed.
3. **No target binding.** The case redesigns a standalone mini-protein.
4. **Vision is not a geometry engine.** Image answers are qualitative; RMSD comes from coordinates.
5. **Public folding API.** ESMFold availability and rate limits are external. The upstream model endpoint returned 429 during this run.
6. **Single case.** One protein pair, one model route, one seed; no statistical claim.
7. **No cross-user evaluation.** The interaction was tested in a local single-user SciForge session.

---

## Security and secrets

- `config/router-profile.example.json` contains **no** API key.
- The runtime key is read from `SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY` at run time.
- The repository contains no API tokens, device keys, or private workspace paths beyond the documented local case.
- Do not commit `.env`, router keys, or generated screenshots containing account information.

---

## Appendix: LaTeX report

A self-contained LaTeX report is provided at [`report/main.tex`](report/main.tex), with the compiled PDF at [`report/main.pdf`](report/main.pdf). It covers:

- motivation and architecture,
- data and methods,
- quantitative results,
- multimodal Q&A,
- limitations and reproducibility.

Compile from the `report/` directory:

```bash
pdflatex main.tex
pdflatex main.tex
```

The report uses `../images/` for figures and compiles with a minimal TinyTeX that has `lmodern`, `geometry`, `graphicx`, `booktabs`, `array`, `amsmath`, `amssymb`, and `verbatim`. The checked-in PDF was produced with the TinyTeX installation on this machine.

---

## References

1. Dauparas, J. et al. **Robust deep learning-based protein sequence design using ProteinMPNN.** *Science* 378, 49–56 (2022). DOI: [10.1126/science.add2187](https://doi.org/10.1126/science.add2187)
2. Lin, Z. et al. **Evolutionary-scale prediction of atomic-level protein structure with a language model.** *Science* 379, 1123–1130 (2023). DOI: [10.1126/science.deq1000](https://doi.org/10.1126/science.deq1000)
3. PDB 1L2Y: https://www.rcsb.org/structure/1L2Y
4. ProteinMPNN official code: https://github.com/dauparas/ProteinMPNN

---

## Acknowledgements

- ProteinMPNN authors for the model, code, and weights.
- ESMFold / ESM Atlas team for the public folding endpoint.
- SciForge for the local multimodal workspace used to run and document the case.
