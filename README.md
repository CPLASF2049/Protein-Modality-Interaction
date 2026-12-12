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
- [What the design keeps](#what-the-design-keeps)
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
| Native melting midpoint | 42 °C, pH 7 aqueous buffer (ref. 5) |

> **Residue numbering.** The 2002 TC5b paper numbers residues 21–40, after the parent peptide
> exendin-4. Subtract 19 to get 1L2Y numbering: Trp25 → Trp6, Asp28 → Asp9, Gly30 → Gly11,
> Arg35 → Arg16, Pro37/38 → Pro18/19. Anyone checking this repository against that paper needs the
> offset.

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

The upstream endpoint returned intermittent HTTP 429 during the run. The current Q&A script retries with backoff and records attempts, failures, the selected model, and timestamps alongside successful answers. The checked-in historical transcript predates that accounting and marks `attempts` as null. A 429 is a service condition, not a schema or configuration error.

---

## Multimodal interaction results

Full transcript: [`reports/multimodal-qa.md`](reports/multimodal-qa.md).

| # | Modality | Question | Answer |
|---|---|---|---|
| Q1 | image + text | What does the structure image show? | Trp-cage TC5b Cα trace, colored N→C, labeled residues |
| Q2 | image + text | Name a labeled residue other than Lys8 | `Ser20` |
| Q3 | image + text | Does the blue design follow the grey native? | `Yes` |
| Q4 | tool + text | Interpret the structure-analysis JSON | `mpnn_8`, RMSD `0.734 Å`; no experimental proof |

The workbench session answers the analogous follow-up with `Pro12`, while this scripted table reports `Ser20` from an independent run. Both labels are visible in the image; the difference is stochastic decoding, not a contradiction.

### Text route

Full answer: [`reports/text-route.md`](reports/text-route.md).

The text model explained:

- ProteinMPNN is an inverse-folding model: it learns backbone-compatible sequences rather than memorizing the native sequence.
- A 30% identity design can still satisfy hydrophobic packing and hydrogen-bond constraints.
- pLDDT is a predictor confidence score, not thermodynamic stability.

The second point holds in general but not at every position in this design; see
[What the design keeps](#what-the-design-keeps). The recovery figure is also easy to misread:
ProteinMPNN reports 52.4% average recovery over 402 monomer backbones, but recovery is strongly
burial-dependent, running "from 90 to 95% in the deep core to 35% on the surface" (ref. 1). A
20-residue mini-protein is almost all surface, so 30–40% is the range that paper would predict
here, not an underperformance.

### What the vision route was *not* asked to do

The vision route was not asked to output a precise RMSD. It described the fold, labels, and visual agreement. The exact number came from the tool route. This separation is intentional and is the main scientific safeguard in the project.

---

## Quantitative tool route

`analysis/structure-analysis.json`:

```json
{
  "native": {
    "ca_contacts": 70,
    "contact_definition": "C\u03b1 pairs within 8 \u00c5, i<j (self-pairs excluded; no sequence-separation cutoff)",
    "mean_plddt": null,
    "plddt_note": "Solution-NMR structure: the B-factor column is empty, so no pLDDT is defined.",
    "hydrophobic_core": {
      "centre": "Trp6",
      "residues": [
        {
          "residue": "Tyr3",
          "min_distance_angstrom": 3.21
        },
        {
          "residue": "Leu7",
          "min_distance_angstrom": 3.62
        },
        {
          "residue": "Pro12",
          "min_distance_angstrom": 3.54
        },
        {
          "residue": "Arg16",
          "min_distance_angstrom": 3.69
        },
        {
          "residue": "Pro18",
          "min_distance_angstrom": 3.8
        },
        {
          "residue": "Pro19",
          "min_distance_angstrom": 3.65
        }
      ]
    },
    "salt_bridges": [
      {
        "acidic": "Asp9",
        "basic": "Arg16",
        "min_distance_angstrom": 3.43
      }
    ]
  },
  "design": {
    "name": "mpnn_8",
    "sequence": "AALAEWEARGGAAAGLPRPT",
    "rmsd_to_native_ca": 0.7342,
    "rmsd_to_native_backbone": 0.7651,
    "mean_plddt": 0.9155,
    "salt_bridges": []
  }
}
```

### Metrics

| Metric | Method | Value |
|---|---|---|
| Cα RMSD | Kabsch superposition, 20 Cα atoms | `0.7342 Å` |
| All-backbone RMSD | Kabsch over 80 N/Cα/C/O atoms | `0.7651 Å` |
| Mean pLDDT (design) | ESMFold B-factor, 0–1 | `0.9155` |
| Mean pLDDT (native) | — | `null`: 1L2Y is NMR and carries no pLDDT |
| Native Cα contacts | Cα–Cα ≤ 8 Å, `i<j`, self-pairs excluded, no sequence-separation cutoff | `70` |
| Design Cα contacts | same convention, same 8 Å cutoff | `73` |
| Hydrophobic core | side-chain heavy atoms ≤ 5 Å from the Trp6 side chain | Tyr3, Leu7, Pro12, Arg16, Pro18, Pro19 |
| Salt bridges (native) | carboxyl O to basic N ≤ 4 Å | Asp9–Arg16, 3.43 Å |
| Salt bridges (design) | same scan | none |

Every value is computed from `inputs/*.pdb` by `scripts/render_structure.py`; none is annotated by
hand. Two of them replace earlier figures:

- **Contacts were reported as 80.** The contact matrix included its own diagonal, where each
  residue sits 0 Å from itself, so `sum() // 2` returned `(2*70 + 20) // 2 = 80`. There are 70
  contacting pairs.
- **The core was listed as Trp6, Leu7, Pro17–19.** Measured against the Trp6 side chain, Pro17
  makes no contact, while Tyr3 (3.21 Å), Pro12 (3.54 Å) and Arg16 (3.69 Å) do. This matches the
  original description of TC5b, where the Tyr ring "complet[es] the Trp cage hydrophobic" core
  (ref. 5).

### Where each cutoff comes from

Of the three distance cutoffs used here, only one follows a published convention, and this
repository's contact map does not use that convention. Saying so plainly is more useful than
implying a standard that does not exist.

**Salt bridges, 4 Å — published, but as three different criteria.** Donald, Kulp & DeGrado
describe all three in one place, which is why they are cited here; this repository does not use
their own implementation:

> "Acidic (Asp and Glu) and isosteric polar (Asn and Gln) residues were defined as interacting
> with a basic residue if any atoms are within 4 Å of the basic residue side chain nitrogens.
> Barlow and Thornton used a cutoff of 4 Å between N-O atom pairs as a definition of salt bridge
> formation... Kumar and Nussinov have also used a more restrictive cutoff of 4 Å between
> functional group centroids... we preferred the definition of Barlow and Thornton."
> — ref. 7, Materials and Methods

At 4 Å the three differ in what they measure, from strictest to widest:

| Criterion | Measures | Asp9–Arg16 in 1L2Y |
|---|---|---|
| Kumar & Nussinov (ref. 8) | charged-group centroids, **and** an N–O pair | **4.77 Å — fails** (N–O passes at 3.43 Å) |
| This repository | carboxyl O to basic N | 3.43 Å — meets |
| Donald et al. (ref. 7) | **any side-chain** atom of the acidic residue to basic N | 3.28 Å — meets |

This repository uses the middle one, which is the criterion Donald et al. **attribute to** Barlow
and Thornton, not the wider one they apply themselves. Saying so matters: re-running under their
any-atom rule finds the same pairs here, but in general it finds more, and a reader comparing
against the paper's own numbers should know which rule produced these.

**Asp9–Arg16 fails the strictest criterion**, and this is exactly the case Donald et al. describe
when they note that the centroid rule "remove[s] almost all 'backside' Arg salt bridges". The
carboxyl reaches the guanidinium edge-on: the closest O–N pair is 3.43 Å while the group centroids
are 4.77 Å apart. Under Kumar and Nussinov's definition this interaction would be classed as an
N–O bridge rather than a salt bridge. `--sensitivity` prints all three side by side.

The widest rule is restricted to side-chain atoms. A backbone carbonyl within 4 Å of a Lys NZ is
a hydrogen bond, not a salt bridge, and counting it would invent pairs that carry no side-chain
charge.

None of this changes what the design lost: `mpnn_8` has no pair at 4 Å under **any** of the three,
and none below 5.91 Å under even the widest.

At 4.5 Å the native entry also returns **Asp9–Lys8 at 4.32 Å**, which the 4 Å cutoff excludes. It
is named here so that anyone re-running the scan at a looser cutoff knows why their list is
longer. It does not bear on the design, which returns no bridge at any cutoff below 6 Å.

**Cα contacts, 8 Å — a declared convention, not the CASP standard.** CASP counts contacts between
Cβ atoms, uses a strict inequality, and ignores close neighbours:

> "A pair of residues is defined to be in contact when the distance between their Cβ atoms (Cα in
> case of GLY) is less than 8.0 Å... The contacts with a separation of less than 6 residues are
> not considered as they typically correspond to contacts within secondary structure elements."
> — ref. 9, Methods

ProteinMPNN's own Fig. 2 caption likewise reads "Cb-Cb < 8 Å" (ref. 1, figure caption). This
repository reports a **Cα** map instead, which is a common and self-consistent choice — the figure
is labelled as such — but it is a convention rather than a standard, and no single cutoff is
agreed: Duarte et al. collect several mutually inconsistent "optimal" values and note that "the
definition of interaction varies but it is usually based on some cut-off distance between the
atoms of the two residues" (ref. 10). The Cα numbers are kept, and `--sensitivity` also prints the
counts under the CASP convention so the two can be compared directly. Under that convention 1L2Y
gives 67 contacts at 8 Å rather than 70, with Gly10, Gly11 and Gly15 falling back to Cα.

CASP's range bands do **not** transfer to this system: Trp-cage is 20 residues, so the long-range
band (separation ≥ 24) is empty and even the short-range band (≥ 6) holds only 10 pairs at 8 Å.
The bands are reported by `--sensitivity` for completeness, not used for any claim here.

No "first" paper for the 8 Å figure is cited, because the CASP assessment itself only describes
the parameters "as accepted in previous CASPs" and the earlier sources could not be read.

**Side-chain packing, 5 Å — no published criterion.** Nothing read here defines residue contact as
side-chain heavy atoms within 5 Å; it is this project's own convention, and ref. 10's observation
that "the definition of interaction varies" applies to it too. In place of a citation it is
supported by the sensitivity scan below, which is the stronger argument anyway: the conclusion
holds across the whole range in which the cutoff could reasonably be set.

**One packing claim does have a published criterion.** McGaughey, Gagné & Rappé keep an aromatic
pair for orientation analysis when `R_clo < 4.5 Å` and/or `R_cen < 7.5 Å`, where R_cen is the centroid
separation and, "in Trp, only the five atoms in the five-membered portion of the indole ring"
determine the centroid (ref. 11). The 7.5 Å figure is energetic: "for both parallel-stacked and
T-shaped structures the binding energy drops below the Boltzman temperature factor (0.592
kcal/mol at 300 K) at roughly 7.5 Å."

For Tyr3–Trp6 in 1L2Y the script reports **R_cen = 5.90 Å** and **R_clo = 3.49 Å**, so the pair
meets the geometric criterion on either half. Note what the criterion is for: ref. 11 selects
pairs this way because they "contain information about the pair orientation preferences of
aromatic side chains", so meeting it is evidence of an aromatic interaction, not a declaration
that one exists. R_clo depends on which Trp atoms are taken as the
ring: over the whole indole it is 3.49 Å, over the five-membered portion alone 4.76 Å, which
would fail the R_clo half on its own. The paper fixes that atom set for the centroid but not for
R_clo, so both values are reported and the conclusion rests on R_cen, which is unambiguous. No
angular criterion is applied: ref. 11 reports continuous angular distributions rather than a
cut-off.

In `mpnn_8` the pair cannot exist at all — Trp6 is the only aromatic residue left, Tyr3 having
become Leu3.

Two further definitions need stating precisely, because each could be read more than one way:

- **The core centre** is the ten side-chain heavy atoms of Trp6 — `CB CG CD1 CD2 NE1 CE2 CE3 CZ2
  CZ3 CH2`, that is CB plus the indole ring. Restricting it to the nine ring atoms changes no
  membership at any cutoff up to 5.50 Å.
- **The aromatic ring sets** follow ref. 11: six phenyl carbons for Tyr, and the five-membered
  portion `CG CD1 NE1 CE2 CD2` for the Trp centroid.

### How much the cutoffs matter

None of these three cutoffs has a single agreed value, so the claim worth making is not that 5 Å,
4 Å and 8 Å are the right numbers but that the conclusions hold well away from them. Reproduce
every scan below with:

```bash
python -m scripts.render_structure --sensitivity
```

**The core is not an artefact of its cutoff.** The per-residue minimum distances to the Trp6 side
chain fall into two groups separated by a 1.73 Å gap:

```text
Tyr3 3.21   Pro12 3.54   Leu7 3.62   Pro19 3.65   Arg16 3.69   Pro18 3.80
                        <--- 1.73 A gap --->
Gln5 5.53   Pro17 5.55   Ser14 6.00   Asp9 6.08
```

The six-residue set is therefore identical for every cutoff from 4.00 Å to 5.50 Å, and 5 Å sits in
the middle of that plateau. Pro17 does not enter until 5.75 Å. Tyr3, which the earlier list
omitted, is the most robust member of all and survives down to 3.50 Å. No cutoff in this range
reproduces the earlier list: the error was not a threshold choice.

**The design has no salt bridge across a 2.75 Å range.** The native Asp9–Arg16 appears at 3.50 Å,
while the design returns nothing from 3.00 Å through 5.75 Å; only at 6.00 Å does a Glu5–Arg9 pair
at 5.92 Å appear, well outside any usual definition.

**80 can only have come from the diagonal.** Across every cutoff from 6 to 10 Å and every
sequence-separation rule, 80 occurs exactly once — at 8 Å with self-contacts included:

| cutoff | incl. diagonal | `\|i-j\| >= 1` | `>= 2` | `>= 3` | `>= 4` |
|---|---|---|---|---|---|
| 6.0 | 53 | 43 | 24 | 12 | 3 |
| 6.5 | 63 | 53 | 34 | 19 | 10 |
| 7.0 | 71 | 61 | 42 | 25 | 14 |
| 7.5 | 77 | 67 | 48 | 30 | 19 |
| **8.0** | **80** | **70** | 51 | 33 | 21 |
| 8.5 | 85 | 75 | 56 | 38 | 26 |
| 9.0 | 99 | 89 | 70 | 52 | 38 |
| 9.5 | 110 | 100 | 81 | 63 | 47 |
| 10.0 | 114 | 104 | 85 | 67 | 51 |

No other combination reaches 80, which rules out the alternatives — a different cutoff, or a
different convention for sequential neighbours.

The SciForge agent tool call independently returned:

```text
RMSD = 0.77 Å (0.7651 Å)
Cα-only RMSD = 0.73 Å
```

with SVD and Horn quaternion implementations agreeing to `1e-4`.

### Native-sequence control and design selection

A native-sequence control prevents a self-consistency result from being read as design success. Folding the wild-type sequence `NLYIQWLKDGGPSSGRPPPS` with ESMFold and aligning it to 1L2Y gives a Cα RMSD of **0.5115 Å**, closer to the native backbone than the 0.734 Å of `mpnn_8`. The design is therefore a workflow demonstration, not an improvement over the native sequence.

That control also settles what the pLDDT is worth here, which is the part it was not yet used
for. `scripts/native_control.py` discarded the pLDDT it had already parsed; reading it from the
committed `inputs/native.esmfold.pdb` gives:

| | native sequence, ESMFold | design `mpnn_8`, ESMFold | difference |
|---|---|---|---|
| mean pLDDT | 0.9115 | 0.9155 | +0.0040 |
| min pLDDT | 0.82 | 0.83 | +0.01 |
| Cα RMSD to 1L2Y | 0.5115 Å | 0.7342 Å | +0.2227 Å |

**The pLDDT carries no information about design success here.** ESMFold is as confident about the
native sequence as about the design — a gap of 0.004, far below any threshold anyone would set.
A design scoring 0.92 therefore demonstrates nothing the native sequence does not demonstrate
equally. This is the local, self-contained version of what ref. 6 reports across 614 designs, and
it needs no appeal to that paper: the numbers come from two files in this repository.

What this does **not** show is that the design fails. These two metrics cannot separate the design
from the native sequence, which is a statement about the metrics, not about the molecule. Whether
the designed sequence folds into a Trp-cage is a question for experiment — circular dichroism,
NMR, a thermal melt — and nothing computed here can answer it.

Two different quantities are both describable as "the pLDDT of the native protein", and they are
not interchangeable:

- **1L2Y**, the NMR experimental structure, has **no** pLDDT. `analysis/structure-analysis.json`
  reports `null`, with a note.
- **The native sequence folded by ESMFold** has a mean pLDDT of **0.9115**, now recorded in
  `analysis/native-control.json`.

ProteinMPNN generated eight sequences. Six returned ESMFold structures; `mpnn_1` and `mpnn_5` failed with HTTP 504. `mpnn_8` was selected after validation because it had the highest mean pLDDT among the six, not by a pre-registered rule. The repository does not claim that this post-hoc choice is optimal.

### Structural controls

Two figures in the paper package make these comparisons visual. Fig. G2a superposes the 1L2Y Cα
trace, the native-sequence prediction and the design on the 20 Cα atoms. Both ESMFold files are
stored in arbitrary frames, so plotting them raw would show traces about 10 Å apart while the
printed number says 0.73 Å; the panels therefore superpose first. Fig. G2b plots the
design-minus-native Cα–Cα distance, with the cells that cross the 8 Å cutoff outlined: the design
gains three contacts (3–20, 6–16, 11–15) and loses none, which is why the count moves from 70 to 73.

Fig. G3 puts all six folded designs in the pLDDT–RMSD plane. `mpnn_8` has the highest mean pLDDT
and the second-lowest RMSD; `mpnn_2` is closest to 1L2Y at 0.58 Å with a pLDDT of 0.906, and the
native-sequence control is closer than any design — though by only 0.07 Å over `mpnn_2`, which is
within the variability of single ESMFold calls. The selection rule and the accuracy metric
therefore point at different structures, which is the same conclusion the single native control
reaches with one extra fold.

Fig. G2 also shows what the backbone metric cannot: the design keeps the packing positions of the
core but not its chemistry. Under the same side-chain criterion the designed core is Leu3, Glu7,
Ala12, Leu16, Arg18, Pro19, so the leucine that packed against the indole has become a glutamate —
consistent with the losses tabulated under [What the design keeps](#what-the-design-keeps).


---

## Repository layout

```text
.
├── .github/workflows/tests.yml
├── CITATION.cff
├── LICENSE
├── README.md
├── pytest.ini
├── requirements.txt
├── requirements.lock
├── config/
│   └── router-profile.example.json
├── inputs/
│   ├── 1L2Y-first-model.pdb
│   ├── mpnn_8.pdb
│   ├── native.esmfold.pdb
│   ├── native.fasta
│   ├── paper-excerpt.md
│   └── designs/
│       ├── mpnn_2.pdb
│       └── mpnn_3.pdb
├── images/
│   ├── structure-overview.png
│   └── design-comparison.png
├── analysis/
│   ├── designs.csv
│   ├── image-summary.json
│   ├── structure-analysis.json
│   └── native-control.json
├── reports/
│   ├── multimodal-qa.json
│   ├── multimodal-qa.md
│   ├── text-route.md
│   ├── sciForge-local-session.md
│   └── qa-run.log
├── scripts/
│   ├── __init__.py
│   ├── geometry.py
│   ├── native_control.py
│   ├── render_structure.py
│   └── multimodal_qa.py
├── tests/
│   ├── test_geometry.py
│   └── test_structure_panels.py
├── report/
│   ├── main.tex
│   ├── main.pdf
│   └── README.md
└── protein_modality_case/
    ├── body.tex
    ├── protein_modality_appendix.tex
    ├── preview.tex
    ├── preview.pdf
    ├── README.md
    ├── make_fig3.py
    ├── make_fig_b1.py
    ├── make_design_panel.py
    ├── make_plddt_rmsd.py
    ├── structure_panels.py
    └── figures/
```

`report/` is the standalone report; `protein_modality_case/` is the paper fragment package (Results 2.2 + Appendix G). They share the same corrected numbers. The `figures/` copy in `protein_modality_case/` is intentional so Overleaf can compile the package without the rest of the repository.

---

## All generated designs

`mpnn_8` is the highest-pLDDT design among the six that folded, but the selection was post hoc. All eight outputs are listed here so the reader can see the spread:

| Design | Sequence | Mean pLDDT | Cα RMSD | Status |
|---|---|---:|---:|---|
| mpnn_1 | `EALQEWLARGGAASGQPRPE` | — | — | ESMFold 504 |
| mpnn_2 | `EALQRWLARGGANSGEPRPV` | 0.91 | 0.58 Å | folded |
| mpnn_3 | `EALQRWRALGGEKAGLPPPV` | 0.87 | 1.40 Å | folded |
| mpnn_4 | `QARQEWLAQGGENAGRPAPV` | 0.84 | 0.99 Å | folded |
| mpnn_5 | `AALQEWLARGGAAAGEPRPV` | — | — | ESMFold 504 |
| mpnn_6 | `EALQQWLARGGENAGLPRPL` | 0.87 | 0.74 Å | folded |
| mpnn_7 | `EALREWEARGGENAGLPRPV` | 0.90 | 0.79 Å | folded |
| mpnn_8 | `AALAEWEARGGAAAGLPRPT` | 0.92 | 0.73 Å | folded, selected |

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

### Fold the native sequence as a control

```bash
python -m scripts.native_control
```

`inputs/native.esmfold.pdb` is committed, so this runs offline and only recomputes
`analysis/native-control.json`; delete the structure to call the ESMFold API again.

### Render the images

```bash
python -m scripts.render_structure
```

Outputs:

```text
images/structure-overview.png
images/design-comparison.png
analysis/image-summary.json
analysis/structure-analysis.json
```

To print how each reported set depends on its cutoff, writing nothing:

```bash
python -m scripts.render_structure --sensitivity
```

### Ask the multimodal questions

Set the router runtime key in the shell only:

```bash
export SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY=...
python -m scripts.multimodal_qa
```

The script builds data-URI image parts, calls the router, retries 429, and writes:

```text
reports/multimodal-qa.json
reports/multimodal-qa.md
```

Never commit the runtime key.

---

## Reproduction

### How to run the scripts

`scripts/` is a package — `scripts/__init__.py` exists and `scripts/native_control.py` imports
`scripts.geometry` — so every script is run as a module from the repository root:

```bash
python -m scripts.render_structure
```

Running one by path (`python scripts/native_control.py`) raises
`ModuleNotFoundError: No module named 'scripts'`, because the interpreter then puts `scripts/` on
the path rather than the repository root.

### Input preparation

The first NMR model and the native sequence are already in `inputs/`, and no script in this
repository rebuilds them. An earlier version of this section gave a command for
`scripts/prepare_input.py` against a `data/` directory; neither exists here.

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

It also does not establish that `mpnn_8` folds. See
[What the design keeps](#what-the-design-keeps) for what the geometry says and does not say.

The strongest evidence in the repository is the separation of concerns:

- vision describes appearance,
- text explains method,
- tools compute geometry.

---

## What the design keeps

TC5b is not a natural protein. It was derived from exendin-4 by truncation and five point
mutations, and two of those mutations created the interactions this repository had not been
measuring (ref. 5):

- **F22Y → Tyr3.** Introduced because Tyr side chains "are more commonly observed to have
  hydrophobic stacking interactions with both Pro and Trp residues in proteins".
- **N28D → Asp9.** Introduced "in hopes of creating an hydrogen bonded salt bridge" with Arg35
  (Arg16 in 1L2Y numbering). The paper's evidence is the Trp6 NHε1 protection factor rising from
  10^1.10 at pH* 3.63 to 10^1.83 on titration, attributed to "the ionization of Asp 28 and fold
  stabilization through formation of a salt bridge with Arg 35".

`mpnn_8` replaces all three residues:

| Element | Native 1L2Y | `mpnn_8` | Status |
|---|---|---|---|
| Trp6 indole, the buried core | Trp6 | Trp6 | kept |
| Trp6–Tyr3 aromatic stacking | Tyr3, 3.21 Å from the indole | **Leu3** | aromatic partner lost |
| Leu7 packing against the indole | Leu7, 3.62 Å from the indole | **Glu7** | charge introduced beside the indole |
| Proline cage around the indole | Pro12 (3.54 Å), Pro18 (3.80 Å), Pro19 (3.65 Å) | **Ala12**, **Arg18**, Pro19 | two of three lost |
| Asp9–Arg16 salt bridge | 3.43 Å | **Arg9**, **Leu16** | lost; charge at position 9 reversed |

The same salt-bridge scan returns one bridge for the native entry and none for the design. The
packing *positions* survive — residues 3, 7, 12, 16, 18 and 19 are still the Trp6 neighbours — but
the chemistry at those positions does not.

### What the metrics can and cannot show

0.9155 mean pLDDT and 0.7342 Å Cα RMSD are both read off backbone geometry, while the three
elements above are side-chain chemistry. The metrics are not measuring the property that the
redesign changed.

This is a narrower statement than "predictors are overconfident", and the narrower version is the
defensible one. In a benchmark of 614 experimentally characterised de novo designs from 11 studies,
43% of which succeeded, **ESMFold mean pLDDT was the best single zero-shot metric** at separating
success from failure (ROC AUC 0.73 ± 0.04); combining every confidence metric in a logistic
regression reached only 0.74 ± 0.04, described as "minimal improvement" (ref. 6). So pLDDT is a
useful screen. Its limits are specific:

- Absolute discrimination is moderate, and all metrics tested fell in a 0.66–0.73 AUC band.
- pLDDT distributions shift with topology, so "there is no clear 'threshold' ... for experimental
  success"; the authors note the scores "remain useful ranking metrics within an individual
  topology" (ref. 6).
- Soluble, monomeric expression with high predicted confidence is still not proof. That paper's
  Fig. 2 collects five designs that were experimentally soluble but "failed to fold into intended
  secondary structures, assessed by circular dichroism". Each panel reports an ESMFold pLDDT:
  88.8 (BB4), 87.7 (R2x3_BP2_3), 84.0 (Fd_5A_9), 82.7 (Fd_5S_3) and 78.3 (Di-I_2). On the 0–1
  scale this repository uses that is 0.888 down to 0.783, against the 0.9155 reported for
  `mpnn_8` — the same order of magnitude, for designs that did not fold. The caption's panel
  selection criterion is AlphaFold pLDDT > 82; the ESMFold value is listed separately in each
  panel. The paper's conclusion is that "soluble, monomeric expression is not sufficient to
  establish proper folding".

Two scope limits apply when carrying that benchmark over to this case. Its designs come from
studies "between 2012 and 2021" and "all proteins were designed using Rosetta-based methods", so
applying it to a ProteinMPNN design is an extrapolation; and it **does not evaluate RMSD at all** —
the authors list "RMSD calculations between predicted backbone structures and the intended backbone
designs" as future work — so it says nothing either way about the 0.7342 Å figure here.

Finally, both tools are being used outside their documented range:

- ProteinMPNN's experimental validation runs from 130 to 1800 residues; there is no data for a
  20-residue target (ref. 1).
- ESMFold's training set required chains "of length greater than 20", and its pLDDT calibration
  evidence comes from natural sequences. Its appendix states that "de-novo designed proteins are
  filtered out from the pretraining dataset", explicitly "to enable future work evaluating the
  generalization of language models to de-novo sequences" (ref. 2).

---

## Limitations

1. **Small protein.** Trp-cage is 20 residues; it is a toy model for multimodal interaction, not a benchmark.
2. **Dry-lab only.** No wet-lab experiments were performed.
3. **No target binding.** The case redesigns a standalone mini-protein.
4. **Vision is not a geometry engine.** Image answers are qualitative; RMSD comes from coordinates.
5. **Public folding API.** ESMFold availability and rate limits are external. The upstream model endpoint returned 429 during this run.
6. **Single case.** One protein pair, one model route, one seed; no statistical claim.
7. **No cross-user evaluation.** The interaction was tested in a local single-user SciForge session.
8. **Backbone metrics do not see side-chain chemistry.** `mpnn_8` scores 0.9155 mean pLDDT and
   0.7342 Å Cα RMSD while having lost the Trp6–Tyr3 stacking, most of the proline cage and the
   Asp9–Arg16 salt bridge.
9. **Both models are used outside their documented range.** 20 residues is below ProteinMPNN's
   smallest experimentally validated target and at the edge of ESMFold's training-set length cut.
10. **Sampling is near-deterministic.** The eight designs were drawn from one backbone at
    sampling temperature 0.1 and one seed; they are not eight independent designs.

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
2. Lin, Z. et al. **Evolutionary-scale prediction of atomic-level protein structure with a language model.** *Science* 379, 1123–1130 (2023). DOI: [10.1126/science.ade2574](https://doi.org/10.1126/science.ade2574)
3. PDB 1L2Y: https://www.rcsb.org/structure/1L2Y
4. ProteinMPNN official code: https://github.com/dauparas/ProteinMPNN
5. Neidigh, J. W., Fesinmeyer, R. M. & Andersen, N. H. **Designing a 20-residue protein.** *Nature Structural Biology* 9, 425–430 (2002). DOI: [10.1038/nsb798](https://doi.org/10.1038/nsb798)
6. Garcia, M., Dixit, S. M. & Rocklin, G. J. **Evaluating zero-shot prediction of protein design success by AlphaFold, ESMFold, and ProteinMPNN.** *bioRxiv* (2025). DOI: [10.1101/2025.07.29.667290](https://doi.org/10.1101/2025.07.29.667290)
7. Donald, J. E., Kulp, D. W. & DeGrado, W. F. **Salt bridges: geometrically specific, designable interactions.** *Proteins* 79, 898–915 (2011). DOI: [10.1002/prot.22927](https://doi.org/10.1002/prot.22927) (PMC3069487)
8. Kumar, S. & Nussinov, R. **Relationship between ion pair geometries and electrostatic strengths in proteins.** *Biophysical Journal* 83, 1595–1612 (2002). DOI: [10.1016/S0006-3495(02)73929-5](https://doi.org/10.1016/S0006-3495(02)73929-5) (PMC1302257)
9. Monastyrskyy, B., D'Andrea, D., Fidelis, K., Tramontano, A. & Kryshtafovych, A. **Evaluation of residue-residue contact prediction in CASP10.** *Proteins* 82 (Suppl 2), 138–153 (2014). DOI: [10.1002/prot.24340](https://doi.org/10.1002/prot.24340) (PMC3823628)
10. Duarte, J. M., Sathyapriya, R., Stehr, H., Filippis, I. & Lappe, M. **Optimal contact definition for reconstruction of contact maps.** *BMC Bioinformatics* 11, 283 (2010). DOI: [10.1186/1471-2105-11-283](https://doi.org/10.1186/1471-2105-11-283)
11. McGaughey, G. B., Gagné, M. & Rappé, A. K. **π-Stacking interactions. Alive and well in proteins.** *Journal of Biological Chemistry* 273, 15458–15463 (1998). DOI: [10.1074/jbc.273.25.15458](https://doi.org/10.1074/jbc.273.25.15458) (PMID 9624131)

Every entry above was checked against the Crossref record for its DOI. Ref. 11's Crossref record
carries only the main title, so its subtitle was taken from the PubMed record instead.

Barlow & Thornton (1983), Burley & Petsko (1985) and Göbel et al. (1994) are commonly cited for
these cutoffs but are not cited here: no readable full text was available. For Barlow & Thornton
there is a further reason — the secondary sources do not agree on what it measured, variously
reporting N–O atom pairs, heavy atoms of the ionizable groups, and side-chain N–O, while its own
abstract says only "between charged groups". A heavy-atom rule and an N–O rule are different
criteria, so citing it second-hand would mean citing an unsettled one.

---

## Acknowledgements

- ProteinMPNN authors for the model, code, and weights.
- ESMFold / ESM Atlas team for the public folding endpoint.
- SciForge for the local multimodal workspace used to run and document the case.
