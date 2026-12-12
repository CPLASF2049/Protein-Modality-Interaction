# Protein Modality Case — Paper Integration Package

This package supplies **Fig. 3**, **Results 2.2**, and **Appendix G** for the SciForge 2.0 paper. It is self-contained and compiles with pdfLaTeX.

## Contents

| File | Purpose |
|---|---|
| `body.tex` | Results 2.2 fragment; paste into `sciforge-paper.tex` |
| `protein_modality_appendix.tex` | Appendix G fragment; `\input` after `\appendix` |
| `preview.tex` | Standalone preview wrapper (body + Fig. 3 + Appendix G) |
| `preview.pdf` | Compiled preview, 4 pages |
| `figures/fig3_scientific_modalities.pdf` | Fig. 3, 482 pt double-column vector PDF |
| `figures/fig3_scientific_modalities.svg` | Editable vector copy |
| `figures/fig3_scientific_modalities.png` | 300 dpi raster preview |
| `figures/fig3_scientific_modalities.drawio` | Editable draw.io wireframe |
| `figures/protein_modality_sequence.pdf` | Appendix Fig. G1, vector |
| `figures/protein_modality_sequence.svg` | Editable vector copy |
| `figures/protein_modality_sequence.png` | 300 dpi raster preview |
| `figures/protein_modality_sequence.drawio` | Editable draw.io wireframe |
| `figures/fig_design_controls.pdf` | Appendix Fig. G2, superposed traces and distance-difference map |
| `figures/fig_plddt_rmsd.pdf` | Appendix Fig. G3, pLDDT against Cα RMSD (88 mm) |
| `figures/structure-overview.png` | The structure image uploaded in the session; Fig. 3b redraws it as vector art |
| `make_fig3.py`, `make_fig_b1.py`, `make_design_panel.py`, `make_plddt_rmsd.py` | Authoritative figure-generation scripts |
| `structure_panels.py` | Shared Kabsch and contact geometry for Fig. 3c and Fig. G2 |

Every new figure also ships as `.svg` and 600 dpi `.png`; the `fig3_*` PNG is 300 dpi.

## Integrate into the paper

### 1. Results 2.2

Place the content of `body.tex` at the location of Results 2.2, or use:

```latex
\input{protein_modality_case/body}
```

The fragment starts with:

```latex
\subsection{Scientific modality understanding and tool-grounded interaction}
```

It references `Fig.~\ref{fig:scientific-modalities}`. Add the figure with that label:

```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=482pt]{protein_modality_case/figures/fig3_scientific_modalities.pdf}
  \caption{...}
  \label{fig:scientific-modalities}
\end{figure*}
```

### 2. Appendix G

After `\appendix`, reset counters if the paper requires it and input the fragment:

```latex
\clearpage
\setcounter{figure}{0}
\setcounter{table}{0}
\input{protein_modality_case/protein_modality_appendix}
```

The fragment defines `\label{app:protein-modality}` and includes Fig. G1–G3 itself. If the paper numbers appendices automatically, the section becomes Appendix G; if it uses fixed counters, set the section counter before input.

### 3. Data and Code availability

Append these sentences to the paper's availability statement:

> **Data availability.** The protein-modality case uses PDB entry 1L2Y and the ProteinMPNN design `mpnn_8`. All inputs, rendered figures, analysis JSON, and interaction transcripts are available at `https://github.com/CPLASF2049/Protein-Modality-Interaction`.
>
> **Code availability.** The figure-generation, geometry, and multimodal-QA scripts are available at the same repository under `scripts/` and `protein_modality_case/`. The repository includes the LaTeX source and compiled PDF for the case report.

## Figure specification

| Item | Value |
|---|---|
| Width | 482 pt (double column) for Fig. 3 and Fig. G2; 88 mm for Fig. G3 |
| Font | Arial throughout, one scale: 8 pt panel letters, 7 pt panel titles, 6 pt box titles, 5.5 pt body, 5 pt notes and ticks |
| Palette | low-saturation fills; one accent `#B3400F` |
| Structure | Fig. 3: (a) router, (b) session, (c) superposed traces and distance map, (d) tool-anchored metrics strip |
| Output | vector PDF, SVG, 300–600 dpi PNG |
| Overfull boxes | 0 in `preview.log` |
| Figure labels | Fig. 3 panels a–d; Fig. G1 swimlanes with no timestamps; Fig. G2 a–b; Fig. G3 single panel |

The figures were generated with the four `make_*.py` scripts, which share `structure_panels.py`. The `.drawio` files are editable wireframes; the Python scripts are the authoritative layout source.

## Scientific caveats to retain

- The case is a **dry-lab workflow demonstration**, not a claim of design success.
- The native-sequence ESMFold control aligns to 1L2Y at **0.5115 Å**, closer than the `mpnn_8` design at **0.7342 Å**. The design is therefore not an improvement over the native sequence.
- ProteinMPNN generated 8 sequences; 6 folded, 2 failed with HTTP 504; `mpnn_8` was selected post hoc by highest mean pLDDT. It does not have the smallest RMSD: `mpnn_2` reaches 0.58 Å at pLDDT 0.906 (Fig. G3).
- Both ESMFold files are stored in arbitrary frames. Any overlay must superpose them first: the raw coordinates differ from 1L2Y by 9.8 Å (design) and 12.6 Å (native control), which is why Fig. 3c and Fig. G2 show Kabsch-fitted traces.
- At the 8 Å Cα cutoff the design has 73 contacts against 70 in 1L2Y: three gained (3–20, 6–16, 11–15) and none lost. Fig. G2b plots the underlying distance change, not a binary contact flip.
- The workbench session answers the follow-up residue with **`Pro12`**; the independent scripted QA run answers **`Ser20`**. They are separate stochastic runs, and both residues are labeled in the image.
- pLDDT is a predictor-confidence score, not thermodynamic stability. No wet-lab, binding, or stability claim is made.

## Build the preview

The fragments set no fonts or caption styles; they inherit the paper. The preview uses a local fallback font stack because the local TinyTeX installation is minimal.

```bash
cd protein_modality_case
pdflatex -interaction=nonstopmode preview.tex
pdflatex -interaction=nonstopmode preview.tex
```

The checked-in preview was compiled with TinyTeX at:

```text
E:\desktop\project\Q-laya\v13\paper\tools\tinytex\TinyTeX\bin\windows\pdflatex.exe
```

It compiles in 4 pages with **0 overfull boxes** and no unresolved references. Underfull warnings from justified paragraphs, if any, are acceptable; no content is clipped.

## Suggested figure caption (Fig. 3)

> **Scientific modality understanding and tool-grounded interaction.** (a) The SciForge Model Router separates text reasoning, native multimodal vision, and deterministic local tools, so a vision model never estimates exact scientific values from pixels. (b) In one local session, a researcher uploads a Cα trace, receives a fold description, follows up on a labeled residue, and requests a tool. (c) Kabsch-superposed Cα traces of 1L2Y, the ESMFold native-sequence control, and the `mpnn_8` design, beside the design-minus-native Cα–Cα distance map; outlined cells cross the 8 Å contact cutoff. (d) Tool-anchored metrics, including the native control; the boundary note limits the claim to computational comparison.

## Suggested caption (Fig. G1)

> **Single-session multimodal routing and tool dispatch.** The researcher attaches a structure image, the session routes it to the native vision path, a same-thread follow-up returns `Pro12`, and a local Python tool computes Kabsch RMSD. The lower boundary marks the separation between qualitative visual interpretation and quantitative measurement; no timestamps are shown.

## Suggested caption (Fig. G2)

> **Structural controls for the design comparison.** (a) The first 1L2Y model, the ESMFold prediction for the native sequence, and the `mpnn_8` design after Kabsch superposition on the 20 Cα atoms; both predictions are stored in arbitrary frames and are superposed before plotting. (b) Design-minus-native Cα–Cα distance: blue cells are shorter in the design, magenta longer. Outlined cells cross the 8 Å contact cutoff; the design gains three contacts (3–20, 6–16, 11–15) and loses none.

## Suggested caption (Fig. G3)

> **pLDDT against Cα RMSD for the six designs that folded.** `mpnn_8` (filled square) has the highest mean pLDDT (0.9155) but not the smallest RMSD (0.7342 Å); `mpnn_2` is closer to 1L2Y (0.58 Å) at a slightly lower pLDDT (0.906). The native-sequence control (open circle) is closer still (0.5115 Å, 0.9115). Designs were folded once each and `mpnn_1` and `mpnn_5` failed with HTTP 504.
