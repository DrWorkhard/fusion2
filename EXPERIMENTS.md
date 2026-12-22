# Experiment log

Only findings that later work depends on. Newest first. One entry per question, updated in place when the answer changes.

## Choosing correction loops cleverly does not help (2026-12-22)
Greedy selection from the 72 loops that clear the main coils is no better than random selection. Loop count and loop
strength trade against each other: 24 loops at a 10 % limit match 96 loops at 2 %. Linear model, one design, one loop
size, selected on 4 builds and tested on 4. Consequence: look for gains in the plasma shape, not in the loops.

## Aimed correction repairs most of the harmful error (2026-12-22)
Reference design with coil errors of 0.3 % of R per axis and correlation length 0.25. Median long-wave symmetry error
over 8 builds, in percent of the field. Reproduce with `scripts/evaluate_correction.py`.

| State | Fitted surfaces | Held-out surfaces |
| --- | --- | --- |
| As built | 0.24 | 0.26 |
| Surveyed | 0.14 | 0.15 |
| Surveyed, conventional correction (normal field) | 0.11 | 0.12 |
| Surveyed, aimed correction | 0.033 | 0.054 |
| Perfect coils | 0.016 | 0.038 |

An independent method (`hamming/boozer_check.py`) agrees within 10 %. Limits: vacuum field, near-ideal measurement, no
alpha losses yet, and the ripple of the single coils (0.11 %) is not corrected. Most loops run at their current limit.
