# Local SciForge Process Record

## Environment

- SciForge UI language: English
- Agent runtime: DSH (`sciforge-router`, `deepseek-v4.1-flash-1017`)
- Execution: local workspace, no collaboration project, no cloud task
- Workspace: `E:\desktop\SciForge_client-main`
- Case directory during the run: `cases/proteinmpnn-trp-cage-en`

## Steps

1. Switched the SciForge UI to English (`language=en`, `locale=en`) and restarted.
2. Created a local SciForge thread and submitted the English prompt.
3. The local agent prepared the 1L2Y first-model backbone and ran ProteinMPNN for 8 sequences.
4. Ran ESMFold validation and scored pLDDT, RMSD, sequence recovery, GRAVY, and net charge.
5. Wrote the English report, CSV, summary, FASTA, structures, and screenshots.

## Screenshots

| File | What it shows |
|---|---|
| `screenshots/01-local-english-prompt.png` | English SciForge thread receiving the English task |
| `screenshots/02-local-agent-running.png` | Local DSH agent running |
| `screenshots/03-case-files.png` | English case directory with report, scores, and structures |
| `screenshots/04-english-report.png` | Rendered English case report |
| `screenshots/05-local-agent-tool-calls.png` | Local agent executing shell steps |

## Result

- 8 ProteinMPNN designs generated
- 6 structures returned by ESMFold
- Best design: `mpnn_8` (`AALAEWEARGGAAAGLPRPT`)
  - mean pLDDT: `0.92`
  - RMSD to 1L2Y: `0.73 Å`
- Best structural agreement: `mpnn_2`, RMSD `0.58 Å`

## Artifacts

```text
README.md
results/scores.csv
results/summary.json
results/proteinmpnn-designs.fa
data/1L2Y-first-model.pdb
results/structures/*.pdb
results/pipeline-run.log
screenshots/*.png
```

## Note

This is a computational dry-lab case. It does not claim experimental validation, target binding, or stability.
