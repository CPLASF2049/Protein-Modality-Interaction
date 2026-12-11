# Method excerpt (paraphrased for routing tests)

ProteinMPNN is a message-passing neural network that performs inverse folding:
given a protein backbone, it predicts an amino-acid sequence compatible with
that backbone. The official model used here is `v_48_020`.

The designed sequences are folded independently with ESMFold. The ESMFold PDB
B-factor column is interpreted as pLDDT on a 0-1 scale. Structural agreement is
measured by Kabsch alignment of C-alpha atoms to the first NMR model of 1L2Y.

Citation: Dauparas et al., Science 378, 49-56 (2022).
DOI: 10.1126/science.add2187
