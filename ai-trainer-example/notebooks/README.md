# notebooks/

Exploration only: looking at the data, trying features, plotting results.

Code a notebook proves useful moves into `src/` with a test, and is run through `scripts/`.
Notebooks are never imported by `src/` or `scripts/`, so the training pipeline stays reproducible
from the command line.

Name notebooks with a number and a short topic, e.g. `01-explore-support-tickets.ipynb`, and clear
outputs before committing.
