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
graphicx booktabs geometry hyperref amsmath caption float xcolor microtype enumitem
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

The PDF is not committed by default. Generate it locally or in CI.
