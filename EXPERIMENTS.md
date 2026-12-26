# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## A spinning ring with shaped profiles holds 48 % pressure in a steady state (2026-12-26)
Ideal 3D fluid theory, same can as in the next entry. What leaks away is restored: fuel, heat, spin, trapped flux and pitch. That stands for fuelling,
current drive and a voltage at the edge or beams. Two pairs of coil sets in the wall correct tilt and oval; their controllers see only the field at the wall.
`python scripts/steady_ring.py learn model.npz`, then `run --model model.npz`. Times are in Alfven times. "Coil" is the pressure over the strongest
field pressure at the wall, which decides the cost. Pitch: turns the short way per turn the long way.

Four things together make it calm; without one of them a deformation grows:
1. **The pitch rises strongly inwards**, 0.35 to 0.87. A ring turns oval where its pitch is 1/2, triangular at 2/3, square at 3/4. With a flat pitch near 1/2
   the oval fills the whole ring; with a strong rise each deformation finds only a thin layer.
2. **The pressure is flat where the pitch is 1/2** and rises further inside. Growth of the oval at 64 cells falls from 0.18 to between 0.01 and 0.06.
3. **It spins like a solid body**, at 0.6 radians per Alfven time. At 0.5 the oval returns, at 0.4 a square.
4. **Two gentle controllers** for what still grows: the tilt (0.02) and the oval (0.07).

| Ring | Coil | Motion/heat | 48 cells | 64 cells | 96 cells |
| --- | --- | --- | --- | --- | --- |
| Pitch left alone, about 1/2 everywhere; tilt controller | 41 to 45 % | 0.30 | calm to 200 | calm to 200 | oval from 80, tilted by 13 % from 125 |
| Step 1; tilt controller | 43 % | 0.16 | calm to 200 | oval from 105, down to 29 % at 170 | |
| Steps 1 to 3, no controller | 48 % | 0.13 | | after 60: tilt 1.4 %, oval 0.3 %, both growing slowly | |
| Steps 1 to 4, switched on in that state | 48 % | 0.13 | | 75 later tilt 0.03 %, oval 0.07 %, pressure unchanged | |
| Steps 1 to 4 from the start | 47 % | 0.14 | | | running |

- **Coarse grids flatter the ring.** We first reported the ring in the first row as calm because it was so on two grids. Only the finest grid that was run counts.
- **More pressure:** 47 % has nothing that grows fast, at 52 % the oval grows at 0.13 without its controller.
- **The control field** is 0.03 to 0.5 % of the field at the wall. The model must be learned on a round ring, long enough (24) and without damping its late part;
  otherwise it misses the slow modes and the controller makes them worse.
- Known from experiment: SSPX was calmest with the pitch between 1/2 and 2/3 ([OSTI 20783130](https://www.osti.gov/biblio/20783130) a).

**What it does not show.** Ideal fluid theory: no orbits, no turbulence. How pressure, pitch and spin could be held in these shapes, and at what power, is
assumed, not computed. The wall at 1.08 radii conducts perfectly. 200 Alfven times are less than a tenth of a millisecond in a plant.

**Price.** Deuterium-only plant at 48 %, spun by a voltage at the edge (90 % efficient, 0.2 dollars per W); a D-T steam plant costs 78 dollars per MWh:

| Momentum stays, compared with heat | as long (usual) | twice as long | five times as long | no spin needed |
| --- | --- | --- | --- | --- |
| Share of the heat loss that the spin takes | 0.26 | 0.13 | 0.05 | 0 |
| Dollars per MWh | 70 | 49 | 43 | 40 |

A voltage at the edge turns the core like a solid body in the field-reversed ring C-2W ([Gota 2019](https://sun.ps.uci.edu/zlin/bib/gota19.pdf)). With
particle beams instead (60 %, 2 dollars per W) a share of 0.2 already costs 130. Spinning only the outer layers does not help: they rub, and the share stays at 0.4.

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
