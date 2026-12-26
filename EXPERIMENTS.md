# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## A spinning ring whose field lines wind much tighter inside than outside stays round (2026-12-26)
Same theory and can as in the next entry, but everything that leaks away is restored: fuel, spin, heat, trapped flux and pitch. That stands for a voltage at
the edge or beams, and for current drive. Two sets of coils in the wall correct the tilt; the controller sees only the field at the wall.
`python scripts/steady_ring.py learn model.npz`, then `run --model model.npz`. Times are in Alfven times. "Coil" is the pressure over the strongest
field pressure at the wall, which decides the cost. Pitch: turns the short way per turn the long way, from the edge to the centre.

| Ring | Coil | Motion/heat | 48 cells | 64 cells | 96 cells |
| --- | --- | --- | --- | --- | --- |
| A: pitch left alone, about 1/2 everywhere (sheared spin 1.3, heat 1.5) | 41 to 45 % | 0.30 | calm to 200 | calm to 200 | oval from 80, tilted by 13 % from 125, alive at 150 with 38 % |
| B: pitch 0.42 to 0.84, rigid spin 0.6, heat 2.1 | 43 % | 0.16 | calm to 200 | lost at 90 | |
| C: as B, heat 1.5 | 36 % | 0.23 | calm to 160 | calm to 70, end of run | running |

**Coarse grids flatter the ring.** We first reported ring A as calm because it was so on two grids. On the third it is not. Only the finest
grid that was run counts.

**The pitch decides which deformation grows.** A ring turns oval where its pitch is near 1/2, triangular near 2/3, square near 3/4. In ring A at 96 cells
the pitch lies between 0.46 and 0.60 throughout. Holding it on one side of 1/2 or between the two values only trades one deformation for the other
(48 cells). A strong rise inwards works better: each deformation then finds only a thin layer. In rings B and C at 48 cells all of them stay below 0.3 %.
Known from experiment: SSPX was calmest with the pitch between 1/2 and 2/3 ([OSTI 20783130](https://www.osti.gov/biblio/20783130) a).

**Spin is needed.** Ring B at half the spin is lost at 80, without spin at 70, with a third more pressure at 90 (48 cells).
Without the controller ring B at 48 cells lives to 200, but its tilt wanders between 1 and 8 %.

**The controller must be gentle** (high `noise`) and learned on a round ring. Its field is 0.03 to 0.2 % of the field at the wall. A model learned on one
ring works on similar ones and on finer grids, not on coarser ones. Tuned for speed it loses the ring once this is slightly oval.

**What it does not show.** Ideal fluid theory: no orbits, no turbulence, no real heat or momentum loss; a perfectly conducting wall at 1.08 radii.
200 Alfven times are far below a millisecond in a plant.

**The spin costs too much so far.** Price of the deuterium-only plant at 40 % pressure (78 dollars per MWh today) against the share of the plasma's heat loss
that the spin drive must supply. That share is twice motion/heat times the ratio of heat to momentum confinement time:

| Share | 0 | 0.1 | 0.2 | 0.3 |
| --- | --- | --- | --- | --- |
| Beams (60 % efficient, 2 dollars per W), dollars per MWh | 43 | 65 | 130 | no net power |
| Voltage across the edge (90 %, 0.2 dollars per W) | 43 | 50 | 61 | 88 |

If momentum leaks as fast as heat, as usual, ring C is at 0.5. A voltage at the edge turns the core like a solid body in the field-reversed ring C-2W
([Gota 2019](https://sun.ps.uci.edu/zlin/bib/gota19.pdf)). Spinning only the outer layers brings motion/heat down to 0.04 but not the cost: the layers
rub, and the share stays at 0.4 to 0.5.

## Without a controller, spinning a twisted ring near a wall delays its tilt but does not stop it (2026-12-25)
Ideal 3D fluid theory. A ring plasma without inner coils in a metal can, slightly twisted, kept in rotation and refuelled:
`python scripts/spin_ring.py --drive 1.3 --mass 2.5`. "Held" is its pressure over the strongest field pressure at the wall.
Times are in Alfven times.

**It holds 40 to 47 % for a while, then tilts.** How long depends on the grid without a trend, so the lifetime is only known roughly.
We first called this ring calm because no run had gone beyond time 44.

| Cells across | 64 | 72 | 96 |
| --- | --- | --- | --- |
| Tilt runs away at | 70 | not by 44 | 40 |

At 96 cells a sudden loss of a sixth of the trapped flux at time 25 comes first.
The mean pressure is 58 % of the mean field pressure (72 cells, time 44). Without rotation theory allows about 7 % (OSTI 5182572 a).

Each part is needed (48 cells, 24 Alfven times):

| Change | Result |
| --- | --- |
| None | Keeps 89 % of the flux, holds 46 % |
| No twist, same energy of motion | Lost after 3 |
| No rotation | Lost after 15 |
| Rotation not driven | Tilts slowly |
| Rotation 0.8 instead of 1.3 | Loses a third of its flux |
| Twist 0.1; 0.43 (with double rotation) instead of 0.2 | Keeps 36 % of the flux; holds only 32 % |
| Wall at 1.2; 1.35; 1.5 plasma radii instead of 1.08 | Lost after 21; 15; 12. At 1.2 more rotation helps |

Two or three-fold coils and a helical field made it worse. Sheared flow and flow along the field changed little.

**A second, independent code agrees** (astronomix 0.6.6: fifth-order finite differences instead of our finite volumes; 32 cells).

| Case | Lost after, second code | Lost after, ours |
| --- | --- | --- |
| No twist | 3 | 3 |
| No rotation | 8 | 12 |
| Wall at 1.35 | 9 | 10 |

The full ring agrees within a few percent up to time 6, once the metal in the second code is made tight. With a slightly leaky wall
it tilted at once.

**Behind a wall with resistance it tilts sooner** (40 cells, the axisymmetric field held by coils). Wall time is
radius times thickness over resistivity.

| Wall time | 30 | 100 | 300 | 1000 |
| --- | --- | --- | --- | --- |
| Growth per Alfven time | 0.26 | 0.19 | 0.12 | 0.07 |

That is about 5 times the square root of the resistivity in units of radius times Alfven speed.

**Mostly known.** Ban and Katsurai simulated a spinning spheromak in a metal can in 1990 (J. Japan Soc. Plasma Sci. Nucl. Fusion Res. 63, 177; read):
rotation near the Alfven speed makes it live up to four times longer but never stops the tilt, and faster rotation brings a new
instability. They cite the idea from 1980 (Mohri) and rotation with resistive coils from 1985 (Zweibel and Pomphrey). Their plasma was tall, had no
pressure gradient and was not driven. Ours is flat, driven and holds much more pressure, with the same outcome.

Trap: a conductor lets no electric field along its surface, so the plasma must stand still where field lines enter it. Letting it
slide there passes energy through the wall.

## Stellarators: what we would start from if we needed one (2026-12-22 to 23)
Parked, because a better stellarator is not a new kind of power plant (see the bar in [IDEAS.md](IDEAS.md)).
Alphas are born at 25 % of the flux, 5.7 T, minor radius 1.7 m.

**Optimise the hot plasma, not the empty field.** Pressure moves the magnetic surfaces and the plasma's own current changes the
twist. Reproduce with `scripts/operating_point.py hot8`.

| Design, 8 coils | Beta | Symmetry error at the edge, empty | hot | Alphas lost in 10 ms |
| --- | --- | --- | --- | --- |
| `quasr_0890088`, optimised empty | 1.2 % | 0.3 % | 1.7 % | about 15 % (14 to 25 % by solver settings) |
| `hot8`, own, optimised hot with `scripts/design_coils.py` | 1.1 % | 1.0 % | 0.3 % | 1 % |

- `hot8`: R = 6.9 m, 2.3 m between coil and plasma, about 40 MW of fusion at 5.7 T, 300 MW at 9.2 T. Above 1.4 % beta islands eat
  the edge. At 2 % beta none of ten leading published designs kept good surfaces and alphas (quick survey).
- Quasi-helical sets with 16 coils keep their surfaces up to 2 % beta, but lose 13 to 21 % of the alphas until they too are
  optimised hot (then 2.2 %).

**Flat, strongly twisted shapes forgive building errors.** With coils 5 cm off (0.7 % of R) `hot8` loses 5.5 % of its alphas in
10 ms, or 2.4 % if the coils are moved rigidly to match the field; with 10 cm 17 and 5.1 %. Systematic errors are
not forgiven. Realignment is known (Wechsung et al. 2022, for smaller errors).

**Correction loops add little.** Aimed at the harmful error they cut it from 0.15 to 0.05 % of the field
(`scripts/evaluate_correction.py`, reference design), but in a shape that forgives errors they are not needed. Choosing the loops
cleverly is no better than choosing them at random.

**A flat temperature does not switch turbulence off.** In four quasi-isodynamic shapes waves grow at 0.08 to 0.19 (thermal
speed over minor radius) with a pure density gradient and 0.08 to 0.12 with a pure temperature gradient; the shape does most
of the work. Open doubt: in the standard tokamak case with heavy electrons (ion mass over 400)
Spectrax-GK gives 2.5 times the growth of our solver, so ours is not in the repository.

Limits of all entries: fixed profiles, no collisions, plasma response to coil errors frozen. The outer half of `hot8` is probably
unstable by the Mercier criterion (checked on a predecessor).
