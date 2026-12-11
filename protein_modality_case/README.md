# Protein Modality Case — Paper Integration Package

This package supplies **Fig. 3**, **Results 2.2**, and **Appendix B** for the SciForge 2.0 paper. It is self-contained and compiles with pdfLaTeX.

## Contents

| File | Purpose |
|---|---|
| `body.tex` | Results 2.2 fragment; paste into `sciforge-paper.tex` |
| `protein_modality_appendix.tex` | Appendix B fragment; `\input` after `\appendix` |
| `preview.tex` | Standalone preview wrapper (body + Fig. 3 + Appendix B) |
| `preview.pdf` | Compiled preview, 3 pages |
| `figures/fig3_scientific_modalities.pdf` | Fig. 3, 482 pt double-column vector PDF |
| `figures/fig3_scientific_modalities.svg` | Editable vector copy |
| `figures/fig3_scientific_modalities.png` | 300 dpi raster preview |
| `figures/fig3_scientific_modalities.drawio` | Editable draw.io wireframe |
| `figures/protein_modality_sequence.pdf` | Appendix Fig. B1, vector |
| `figures/protein_modality_sequence.svg` | Editable vector copy |
| `figures/protein_modality_sequence.png` | 300 dpi raster preview |
| `figures/protein_modality_sequence.drawio` | Editable draw.io wireframe |
| `make_fig3.py`, `make_fig_b1.py` | Authoritative figure-generation scripts |
| `figures/structure-overview.png`, `design-comparison.png` | Source panels embedded in Fig. 3 |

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

### 2. Appendix B

After `\appendix`, reset counters if the paper requires it and input the fragment:

```latex
\clearpage
\setcounter{figure}{0}
\setcounter{table}{0}
\input{protein_modality_case/protein_modality_appendix}
```

The fragment defines `\label{app:protein-modality}`. If the paper numbers appendices automatically, the section becomes Appendix B; if it uses fixed counters, set the section counter before input.

### 3. Data and Code availability

Append these sentences to the paper's availability statement:

> **Data availability.** The protein-modality case uses PDB entry 1L2Y and the ProteinMPNN design `mpnn_8`. All inputs, rendered figures, analysis JSON, and interaction transcripts are available at `https://github.com/CPLASF2049/Protein-Modality-Interaction`.
>
> **Code availability.** The figure-generation, geometry, and multimodal-QA scripts are available at the same repository under `scripts/` and `protein_modality_case/`. The repository includes the LaTeX source and compiled PDF for the case report.

## Figure specification

| Item | Value |
|---|---|
| Width | 482 pt (double column) |
| Font | Arial, pure black text |
| Palette | low-saturation fills; one accent `#B3400F` |
| Structure | Fig. 3: top architecture row, bottom interaction and metric panels |
| Output | vector PDF, SVG, 300 dpi PNG |
| Overfull boxes | 0 in `preview.log` |
| Figure labels | Fig. 3 panels a–c; Fig. B1 swimlanes with no timestamps |

The figures were generated with `make_fig3.py` and `make_fig_b1.py`. The `.drawio` files are editable wireframes; the Python scripts are the authoritative layout source.

## Scientific caveats to retain

- The case is a **dry-lab workflow demonstration**, not a claim of design success.
- The native-sequence ESMFold control aligns to 1L2Y at **0.5115 Å**, closer than the `mpnn_8` design at **0.734 Å**. The design is therefore not an improvement over the native sequence.
- ProteinMPNN generated 8 sequences; 6 folded, 2 failed with HTTP 504; `mpnn_8` was selected post hoc by highest mean pLDDT.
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

It compiles in 3 pages with **0 overfull boxes**. Underfull warnings from justified paragraphs are acceptable; no content is clipped.

## Suggested figure caption (Fig. 3)

> **Scientific modality understanding and tool-grounded interaction.** (a) The SciForge Model Router separates text reasoning, native multimodal vision, and deterministic local tools, so a vision model never estimates exact scientific values from pixels. (b) In one local session, a researcher uploads a Cα trace, receives a fold description, follows up on a labeled residue, and requests a tool. (c) Native-versus-design overlay and tool-anchored metrics; the boundary note limits the claim to computational comparison.

## Suggested caption (Fig. B1)

> **Single-session multimodal routing and tool dispatch.** The researcher attaches a structure image, the session routes it to the native vision path, a same-thread follow-up returns `Pro12`, and a local Python tool computes Kabsch RMSD. The lower boundary marks the separation between qualitative visual interpretation and quantitative measurement; no timestamps are shown.
