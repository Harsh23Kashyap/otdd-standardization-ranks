# SELECTION

Speed-first selection (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was screened only far enough to record why it was not needed.

Chosen paper: Geometric Dataset Distances via Optimal Transport (Alvarez-Melis and Fusi, NeurIPS 2020).

## Candidate 1: Geometric Dataset Distances via Optimal Transport

- Venue and year: NeurIPS 2020 (proceedings link in the official code README); preprint arXiv:2002.02923v1, 7 Feb 2020.
- Authors: David Alvarez-Melis (first author), Nicolò Fusi. Both listed with affiliation "Microsoft Research" on the arXiv v1 title page. The professor is first author and corresponding author; the work predates his Harvard appointment, and his own site still lists a Microsoft Research New England role.
- Open-access URL: https://arxiv.org/abs/2002.02923 (PDF sha256 bc400e59fe569abd6d105adbf0cf012146232a0950e04e47c381a0abde61644f, 14 pages).
- Code: https://github.com/microsoft/otdd, commit 72f1b22d6c688e15db416194c9fe42262d927303 (17 Feb 2022). LICENSE file read: MIT License, Copyright (c) Microsoft Corporation.
- Data and licenses for the *NIST experiment (Section 6.1, Figure 4, Figure 5, Figure 9):
  - Fashion-MNIST: MIT (LICENSE file in zalandoresearch/fashion-mnist read).
  - KMNIST: CC BY-SA 4.0 (README and LICENSE of rois-codh/kmnist read).
  - MNIST, EMNIST letters, USPS: public and downloadable through torchvision; no license file was read for these three. Recorded as "license not confirmed"; the next stage must check the original source pages before any public redistribution. The package will not redistribute the images.

### Feasibility gate

| Check | Result |
|---|---|
| Authorship | Pass. First and corresponding author, arXiv metadata and title page agree. |
| Access | Pass. arXiv PDF downloaded. |
| Artifact | Pass. Official MIT code, pure Python, installs with pip (`pip install -r requirements.txt` then `pip install .`). |
| Data | Pass. All five datasets are public through torchvision. EMNIST is the largest download (the torchvision archive is several hundred MB); it goes to the shared cache. |
| Compute fit | Pass with care. Default method `gaussian_approx` needs per-class means and 784 x 784 covariances, then closed-form Bures-Wasserstein label distances and one Sinkhorn solve (geomloss, `backend='tensorized'`) on CPU. Requirements list `pykeops` and `cmake`, but the code path reproduced uses the tensorized backend, so pykeops is skipped and nothing is compiled. |
| Scale | Pass. Figure 9 shows the MNIST to USPS distance is already stable at 1000 to 7291 samples per side, so subsamples of a few thousand per dataset keep the effect. Conservative estimate: 10 pairwise distances at 2000 to 5000 samples each, under 15 minutes on CPU per run, so a clean rerun fits inside 30 minutes. |
| Excluded | The transferability part of Figure 5 (LeNet-5 trained 20 epochs and fine-tuned 10 epochs, 10 seeds per pair, 20 directed pairs) does not fit the 30 minute budget and is not the primary experiment. Text (BERT, Figure 8) and Tiny-ImageNet (ResNet-50, Figure 7) are out of scope. |

Gate verdict: PASS. Primary experiment to reproduce: the pairwise OTDD matrix over MNIST, EMNIST letters, Fashion-MNIST, KMNIST and USPS (Figure 4), including its two ordinal claims (closest pair is MNIST and EMNIST; Fashion-MNIST is far from all others), with the subsample robustness pattern of Figure 9 as the scale check.

### Substance scores

| Criterion | Max | Score | Reason |
|---|---|---|---|
| Scientific value | 30 | 24 | Label-aware, model-free dataset distance; widely reused idea in data-centric ML. |
| Centrality | 25 | 24 | First-author paper on the exact "compare datasets with OT" theme his site leads with. |
| Headroom | 20 | 14 | Clear room to test how the ordering depends on sample size, regularization and feature space (raw pixels). |
| Scale invariance | 15 | 13 | Figure 9 shows the value stabilizes at small sample sizes. |
| Application and fit | 10 | 8 | POT and geomloss, CPU, public data, matches the OT and dataset-similarity preference for this package. |
| Total | 100 | 83 | |

## Candidate 2: Gromov-Wasserstein Alignment of Word Embedding Spaces

- Venue and year: EMNLP 2018; arXiv:1809.00013 (arXiv comment field: "EMNLP 2018").
- Authors: David Alvarez-Melis (first author), Tommi S. Jaakkola, per arXiv metadata. Affiliation not read from the PDF because selection stopped at candidate 1.
- Code: https://github.com/dmelis/otalign. LICENSE file read: GNU General Public License v3.
- Data: pretrained fastText embeddings and bilingual dictionaries; not checked.
- Feasibility gate: not completed. It was not needed because candidate 1 passed first. Known concern from the stated setup: multi-gigabyte embedding downloads and a GPL code base, which make it a weaker fit for a quick CPU package.
- Substance scores: not scored.

## Why the winner won

Candidate 1 was the first to pass the gate: MIT pip code, public torchvision data, a primary experiment (one 5 x 5 distance matrix) that runs on a CPU within the time box, and a paper where the professor is first and corresponding author on the dataset-distance theme his lab page leads with.
