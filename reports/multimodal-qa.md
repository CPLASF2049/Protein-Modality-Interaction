# Multimodal Protein Understanding — Q&A Transcript

> Recorded before the structure analysis and the figures were corrected: Q4 quotes the superseded analysis JSON (native_contacts 80, self-contacts included; hydrophobic core missing Tyr3 and Pro12), and the figure then labelled Lys8 and Ser20 instead of the computed core residues. The answers below are the model's original, unedited output; rerun scripts/multimodal_qa.py to refresh them against the corrected inputs.

## Q1 · image + text

In one sentence, what does this protein structure image show? Mention the fold, the color coding, and one labeled residue.

**Answer**

This image shows the Cα trace of the Trp-cage TC5b miniprotein (1L2Y, first model) in its compact Trp-cage fold, colored by residue index from N-terminus (dark purple) to C-terminus (yellow), with labeled residues such as Trp6.

## Q2 · image + text

Name one labeled residue visible in this image other than Lys8. Answer with one label only.

**Answer**

Ser20

## Q3 · image + text

The grey line is native 1L2Y and the blue line is a ProteinMPNN design. Does the blue line follow the grey line? Answer yes or no only.

**Answer**

Yes

## Q4 · tool result + text

A structure-analysis tool returned the JSON below. In 2 sentences, state the best design, its RMSD, and one thing this result does NOT prove.

{
  "overview": {
    "residues": 20,
    "mean_plddt": 0.0,
    "min_plddt": 0.0,
    "hydrophobic_core": [
      "Trp6",
      "Leu7",
      "Pro17",
      "Pro18",
      "Pro19"
    ]
  },
  "comparison": {
    "design": "mpnn_8.pdb",
    "rmsd_to_native": 0.734,
    "design_mean_plddt": 0.9155000000000001,
    "native_mean_plddt": 0.0,
    "native_contacts": 80
  }
}

**Answer**

The best design is **mpnn_8.pdb**, with an **RMSD to native of 0.734 Å**. This result does **not** prove that the design is experimentally stable or functionally valid, since it is based only on computational metrics.
