# Protein Modality Understanding & Interaction

A local SciForge case study for **multimodal protein understanding**: text, sequence, structure, and images routed through a text model, a vision model, and protein-analysis tools.

This is a dry-lab demonstration. It does not claim experimental validation or target binding.

```text
Inputs                         Router                         Interaction
──────                         ──────                         ───────────
paper / notes        ──►  text route   ──►  explain method, interpret results
FASTA sequence       ──►  tool route   ──►  ProteinMPNN / ESMFold
PDB / mmCIF          ──►  tool route   ──►  RMSD, pLDDT, contacts, core residues
structure image      ──►  vision route ──►  fold description, visual comparison
```

---

## What this case demonstrates

The case uses Trp-cage TC5b (PDB **1L2Y**) and a ProteinMPNN design (`mpnn_8`) as the protein pair.

| Modality | Input | Route | Output |
|---|---|---|---|
| Text | ProteinMPNN / ESMFold method description | text | mechanism explanation and evidence limits |
| Sequence | FASTA `NLYIQWLKDGGPSSGRPPPS` | tool | design/validation artifacts |
| Structure | PDB 1L2Y first model, `mpnn_8.pdb` | tool | RMSD, pLDDT, Cα contacts, hydrophobic core |
| Image | Cα trace and native/design overlay | vision | fold description, labels, visual agreement |
| Tool result | `analysis/structure-analysis.json` | text | scientific interpretation |

The router uses:

```text
text route   → deepseek-v4.1-flash-1017
vision route → deepseek-v4.1-flash-1017
tool route   → local Python scripts
```

The router profile is in `config/router-profile.example.json`. Secrets are not stored in this repository.

---

## Visual inputs

### Structure overview

![Trp-cage Cα trace](images/structure-overview.png)

The image is a Cα trace of the 20-residue Trp-cage, colored from N-terminus (purple) to C-terminus (yellow). The hydrophobic core and polyproline region are labeled.

### Native vs design

![Native vs design](images/design-comparison.png)

Left: native 1L2Y (grey) overlaid with the ProteinMPNN design (blue). Right: native Cα contact map at an 8 Å cutoff.

---

## Multimodal interaction

The full transcript is in [`reports/multimodal-qa.md`](reports/multimodal-qa.md). The model was given the images directly; no image-to-text pre-translation was used.

| Question | Modality | Answer summary |
|---|---|---|
| What does the structure image show? | image + text | Trp-cage TC5b Cα trace, colored by residue index, labeled residues |
| Name a labeled residue other than Lys8 | image + text | `Ser20` |
| Does the design follow the native backbone? | image + text | `Yes` |
| Interpret the structure-analysis JSON | tool + text | `mpnn_8`, RMSD `0.734 Å`; does not prove experimental stability |

### Text route

The text model was asked why a 30% identity design can still preserve the fold and what pLDDT does not prove. Full answer: [`reports/text-route.md`](reports/text-route.md).

Key answer:

> ProteinMPNN is an inverse-folding model: it learns which sequences are compatible with a backbone rather than memorizing the native sequence. Many positions tolerate substitutions while preserving hydrophobic packing and hydrogen bonds. pLDDT is a predictor confidence score, not thermodynamic stability.

---

## Quantitative tool route

`analysis/structure-analysis.json` contains:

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

The RMSD is a Kabsch alignment over all 20 Cα atoms. pLDDT is read from the ESMFold PDB B-factor column on a 0–1 scale.

---

## Repository layout

```text
.
├── README.md
├── requirements.txt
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
│   └── qa-run.log
└── scripts/
    ├── render_structure.py
    └── multimodal_qa.py
```

---

## Run locally

### 1. Python environment

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Render structure images

```bash
python scripts/render_structure.py
```

Outputs:

```text
images/structure-overview.png
images/design-comparison.png
analysis/image-summary.json
```

### 3. Start the SciForge Model Router

The router must be running at `http://127.0.0.1:3892/v1`. The example profile uses the same model for text and vision:

```json
{
  "visionMode": "native",
  "textReasoner": { "model": "deepseek-v4.1-flash-1017" },
  "translators": { "vision": { "model": "deepseek-v4.1-flash-1017" } }
}
```

`visionMode: "native"` means: if the main text model declares image input, images go directly to it. The vision translator is a fallback for text-only main models.

### 4. Run multimodal Q&A

```bash
export SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY=...   # shell only; never commit
python scripts/multimodal_qa.py
```

The script retries HTTP 429 and records every answer in `reports/multimodal-qa.{json,md}`.

---

## What was actually verified

- The vision route accepted a protein structure image and produced correct descriptions.
- The local SciForge session accepted an attached image, answered the follow-up `Pro12`, and executed a local tool call returning `0.7651 Å` all-backbone RMSD (`0.73 Å` Cα). Full record: [`reports/sciForge-local-session.md`](reports/sciForge-local-session.md).
- The text route explained inverse folding and pLDDT limits.
- The tool route computed Kabsch RMSD, mean pLDDT, Cα contacts, and a structure overlay.
- The router returned intermittent HTTP 429; the script retries and preserves successful answers.

## Limitations

- **No wet-lab validation.** No expression, purification, binding, or stability measurements.
- **No target binding.** The case redesigns a standalone mini-protein.
- **Small protein.** 1L2Y is 20 residues; results do not generalize to large proteins.
- **Model confidence ≠ stability.** pLDDT and RMSD are computational signals.
- **Vision is not a structure predictor.** The vision model describes the rendered image; quantitative geometry comes from the tool route.
- **Rate limits.** The public/upstream model endpoint may return 429; the transcript records only successful answers.

---

## References

- Dauparas et al., *Science* 378, 49–56 (2022). DOI: [10.1126/science.add2187](https://doi.org/10.1126/science.add2187)
- Lin et al., *Science* 379, 1123–1130 (2023). DOI: [10.1126/science.deq1000](https://doi.org/10.1126/science.deq1000)
- PDB 1L2Y: https://www.rcsb.org/structure/1L2Y
- ProteinMPNN: https://github.com/dauparas/ProteinMPNN
