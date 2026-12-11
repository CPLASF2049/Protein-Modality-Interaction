# LaTeX Report

`main.tex` is a self-contained report for the protein modality understanding case.

## Compile

From this directory:

```bash
pdflatex main.tex
pdflatex main.tex
```

The second pass resolves the table of contents and references.

If your TeX installation is minimal, install:

```text
lmodern geometry graphicx booktabs array amsmath amssymb verbatim
```

## Figures

The report reads images from:

```text
../images/structure-overview.png
../images/design-comparison.png
```

Keep the `report/` directory next to `images/` when compiling.

## Output

```text
main.pdf
```

The compiled PDF is committed as `main.pdf`.
