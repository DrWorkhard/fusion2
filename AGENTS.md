# Working rules

## Language
- Everything in this repository is in English: code, comments, docs, file names, commit messages, pull requests.
- Seb writes German. Answer Seb in German, and keep the plan document in German.

## Keep the repository clean
- No permanent folders for preliminary or one-off work, such as `precheck`, `scratch`, `old` or `v2`.
- Work that proves useful moves into `hamming/`, `scripts/` or `tests/`. Everything else is deleted in the same change.
- When something is superseded, delete it. Git history is the archive.
- Do not commit logs or intermediate results. Commit data only if the code needs it and it is slow to recompute.

## Structure
- `hamming/` library code
- `scripts/` command-line entry points
- `tests/` checks against known physics results
- `data/` inputs and precomputed results

## Before committing
- Run `pytest` (about 1.5 minutes on 4 cores).
- If you change a number that the plan or the README quotes, update it there too.
