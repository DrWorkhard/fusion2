# Experiment log

Only findings that later work depends on. Newest first. One entry per question, updated in place when the answer changes.

## A flat temperature does not switch turbulence off, the shape does most of the work (2026-12-23)
Fastest growing wave (unit: thermal speed over minor radius) at half the flux, 1 to 2 % average beta, for four public
quasi-isodynamic shapes picked for good properties and one tokamak. Total gradient 3 (minor radius over decay length).

| Gradient in | Four stellarators | Tokamak |
| --- | --- | --- |
| Density only | 0.08 to 0.19 | 0.44 |
| Half and half | 0.04 to 0.15 | 0.21 |
| Temperature only | 0.08 to 0.12 | 0.19 |

- Pure density gradients are not better in the stellarators and clearly worse in the tokamak. Even at total gradient 1
  they still drive weak growth (0.04 to 0.10) in all four stellarators, while the even mix shows none in three of them.
- Known limits: linear waves only, no collisions, electrostatic, one radius, one or two field lines and 2 to 4
  wavelengths per shape. Slow modes can be missed.
- **Open doubt about the solver.** Two own programs with different numerics agree (growth 0.155 and 0.157 in the standard
  tokamak case with electron mass 1/400). Spectrax-GK 1.7.0 gives 0.40 there, and its reference table for the real mass
  is 1.1 to 2.4 times higher. With electrons that respond instantly all agree within about 15 %.
  Resolve this before using absolute numbers. The solver is not in the repository for that reason.

## Quasi-helical shapes carry more pressure, but also need hot optimisation (2026-12-23)
Published QUASR coil sets with 16 to 24 coils, heated with their own current at 5.7 T and 1.7 m minor radius.

- Empty, five of five lose no alphas in 10 ms. Hot, the own current lowers the twist (it raises it in the axisymmetric
  kind): from 1.30 to between 1.25 and 1.18 at 1.2 % beta. Surfaces tear once the twist meets 1 or 8/7.
- With enough twist in reserve the surfaces of two 16-coil sets survive 2.0 % beta almost whole, and pressure digs the
  magnetic well: from -4 % empty to about 0 at 2 % beta.
- The alphas do not survive that easily: 13 and 21 % lost in 10 ms at 1.2 % beta. A few rounds of `scripts/design_coils.py`
  on `QUASR_2527652` (16 coils, 4 periods, aspect ratio 6) brought this down to 2.2 % at 1.1 % beta.
- Stopped there: a better stellarator, but no new kind of power plant. Continue here if a stellarator is needed after all.

## A design optimised empty can fail when hot; optimising it hot fixes this (2026-12-23)
Plasma pressure moves the magnetic surfaces, and a quasi-axisymmetric plasma also drives its own current, which adds
twist. Central pressure 3e5 Pa, 5.7 T, minor radius 1.7 m, 8 coils each. Alphas born at 25 % of the flux.
Reproduce with `scripts/operating_point.py hot8`.

| Design | Beta | Own current | Symmetry error at the edge, empty | hot | Lost in 10 ms |
| --- | --- | --- | --- | --- | --- |
| `quasr_0890088`, optimised empty | 1.2 % | 1.3 MA | 0.3 % | 1.7 % | about 15 % |
| `hot8`, own, optimised hot | 1.1 % | 1.05 MA | 1.0 % | 0.3 % | 1 % |

- `hot8` is robust: 0.3 to 1.3 % lost for all solver settings and seeds tried. Weighted by the fusion rate over all birth
  positions it loses about 2.3 %.
- The failure of `quasr_0890088` is certain, its size is not: 14 to 25 % depending on flux and solver settings, with half
  of the shells torn. Pressure alone already tears it above 0.9 % beta. VMEC++ does not converge for it.
- At 2 % beta, in a quick survey with coarse convergence, none of ten leading published designs kept good surfaces and
  alphas: 7 to 29 % lost in 5 ms with torn surfaces, or no surfaces found. How perfect the empty field was made no
  difference.
- `hot8`: R = 6.9 m, 502 m of coil, 2.3 m between coil and plasma, 1.0 m between coils, 200 MN/m.
- The optimiser is `scripts/design_coils.py`. Two other twist windows did no better:
  0.69 to 0.90 stopped at 1.0 % beta, and 0.505 to 0.568 at 1.2 %, where the island chain at 4/7 tears the plasma.
- The same family degrades above about 1.4 % beta: the twist climbs towards 2/3 and islands eat the edge.
- Checks: J x B equals grad p to 0.1 % on all shells. VMEC++ agrees on beta, on the twist outside the core, and within
  20 % on the axis shift.

Limits: fixed profiles, no collisions, plasma response to coil errors frozen, start-up path not studied. The outer half
is probably unstable by the Mercier criterion (checked on a predecessor). At this beta, `hamming/power_balance.py` gives
only about 40 MW of fusion at 5.7 T and 300 MW at 9.2 T, where the coil forces are 2.6 times higher. Not a power plant yet.

## A hot 8-coil plasma tolerates 5 to 10 cm coil errors if the coils are realigned (2026-12-23)
`hot8` at the operating point above, random coil errors, then the coils moved rigidly. "Surveyed": best geometric fit.
"Realigned": the field inside the plasma is matched as well as possible, with moves of up to 24 cm. Mean loss of alphas
born at 25 % of the flux. Reproduce with `scripts/operating_point.py hot8 --error 0.05 --builds 0 1 2 3 4 5`.

| Coil error, builds | Surveyed, 10 ms | Realigned, 10 ms | Surveyed, 30 ms | Realigned, 30 ms |
| --- | --- | --- | --- | --- |
| none | 1.0 % | | 2.3 % | |
| 5 cm (0.7 % of R), 6 | 5.5 % | 2.4 % (worst 3.7 %) | 12 % | 5.6 % (worst 8.7 %) |
| 10 cm (1.4 % of R), 5 | 17 % | 5.1 % (worst 7.3 %) | not run | not run |

- Realignment is known (Wechsung et al. 2022, for errors of 0.1 % of R). New here are the hot plasma and the large errors.
- Aiming the realignment at the bounce action of trapped alphas is not better than matching the field: 3.1 % against
  2.8 % lost in five builds. Dropped.
- Assumed: exactly measured coil shapes, and a plasma that does not respond to the errors.

## Flat, strongly twisted ribbons keep their alphas despite 5 to 10 cm coil errors (2026-12-23)
About 500 published coil sets, scaled to a minor radius of 1.7 m and 5.7 T, each with random coil errors and then
surveyed. Share of alphas (born at 25 % of the flux) lost within 5 ms, 200 to 300 alphas and 2 to 3 builds per point.
Reproduce with `scripts/alpha_losses.py quasr_0890088`.

| Design | Coils | R [m] | Perfect | 5 cm | 10 cm |
| --- | --- | --- | --- | --- | --- |
| `quasr_0890088`, quasi-axisymmetric, transform 0.7 | 8 | 8.4 | 0 % | 1 % | 4 % |
| Reference design of the first study | 16 | 10.1 | 13 % | not run | 24 % |

- Quasi-axisymmetric shapes need a transform of 0.6 or more, which comes with a mean elongation above 4.
- Quasi-helical shapes with 4 to 5 periods and quasi-isodynamic shapes with 3 periods can be as tolerant, but need 16
  to 48 coils and are larger.
- Random errors are forgiven, systematic ones are not: coils simplified in the usual way lose 25 % with the same plasma.
- A symmetry error computed from the plasma edge alone misleads. The coils themselves must be traced.

Limits: empty field (see the entry above, the plasma changes the ranking), no collisions, 5 ms instead of the full slowing-down time. Open problem: large coil forces, about
390 MN/m with 8 coils.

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
