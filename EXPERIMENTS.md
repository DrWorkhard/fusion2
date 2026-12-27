# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## Rings bred in 2D: one holds 36 % pressure for 120 Alfven times without a controller, but with a hot edge and in a too viscous plasma (2026-12-27)
Same can, same assumptions and units as in the next entry. `scripts/design_ring.py` draws rings on (r, z) with free profiles of pressure, spin and
toroidal field and judges each in about a minute (all layers of fine ripples, tilt, oval, triangle). Followed in 3D at 96 cells after a kick of 2 %, nothing
pushing against the deformations:

| Ring | Pitch, edge to core | Coil | Motion / heat | Time | What happens |
| --- | --- | --- | --- | --- | --- |
| `RING` | 0.83 to 0.55 | 36 % | 0.28 | 120 | oval dies out (0.03 %), triangle 0.2 %; the tilt falls from 1 to 0.4 %, stays there and neither grows nor dies |
| Steered further | 0.75 to 0.43 | 41 % | 0.23 | 45 | a triangle grows at 0.03 to 0.05 to 1.9 % |
| Ring of the next entry, tiny disturbance only | 0.63 to 0.78 | 40 % | 0.34 | 40 | tilt, oval and triangle grow at 0.1 to 0.2 |

**The weak point of all rings so far, also of the next entries: much of the pressure ends in one step at the edge of the closed surfaces** (`RING`: at the edge
60 % of the pressure in the core). The field lines just outside end on the metal, so plasma that hot would drain at once. With a cold edge and the same spin the
outer half of the ring ripples at 0.2 to 0.5. A spin that rises steadily from the edge inwards calms nearly all these layers in first trials.

**`RING` is not calm in a thinner plasma.** The 2D judge looked only near a few turning speeds. Searched at all of them, it finds an oval in the core that grows at 0.08 and
turns at 1.83 (same on 48 and 64 cells), and a triangle at 0.03. Four times the viscosity slows the oval to 0.03, so the 3D run probably hides it by being too viscous. The 120 times
in the table are therefore no proof for a plant.

**Edge faster than core, cold edge: tips over.** This order of spins calms most fine ripples even with 4 % of the pressure at the edge (54 % coil in 2D), and only the edge would need a
push. In 3D the ring tilts to 50 % within 20 times. Searched at all speeds, 2D agrees: a tilt at 0.35 that turns with the plasma. It stays between 0.2 and
0.37 for eight other profiles of spin and between 0.3 and 0.5 when height, wall gap or field change by a fifth, so spin is not its cause. Swapping parts with `RING`, whose tilt
grows at only 0.03, shows that pressure profile and form both feed it.

**What a layer lives on.** The triangle turned at 1.26 per Alfven time, which is the speed of the layer with pitch 2/3. An oval sits at 1/2. Rings whose pitch stays between
1/2 and 2/3 everywhere have neither layer and exist: the 2D judge finds up to 52 % at a motion of 0.19, with triangle, square and ripples calm, tilt (0.05) and oval (0.1) not
yet, and with a hot edge.

**Traps.** Each was found because a ring that looked calm failed in 3D.
- A search near a few turning speeds misses modes. Cover all speeds from zero to the fastest spin times n.
- A torn triangle or oval turns with its layer and is missed if one looks only for the fastest mode. A predicted -0.16 is not calm enough in 3D, -0.18 is.
- The gap to the wall decides the pressure over the coil field: 0.005 radii more or less change it by a sixth. Draw the ring with given trapped flux; with given
  outer radius there are two solutions.
- **Setting the spin at every point** breeds round stripes two or three cells wide at 96 cells, which drive tilt and oval and cost a seventh of the pressure.
  All runs of the next entry had this error. Each closed surface is now pushed as a whole.
- **Holding only the spin** lets the plasma stream along the field lines, at up to half the speed of the spin, with 34 instead of 27 % motion. Collisions stop this in a real plasma.
  Now it is held at zero, and 3D and 2D agree on pressure and motion within a few percent.
- Breeding is slow. Better: vary each number of a ring once, then change all together by linear programming, 15 minutes a round on 2 cores.

## A ring whose core spins faster than its edge holds 37 to 41 % pressure; on the finest grid oval and triangle still grow slowly (2026-12-26)
**Runs at 96 cells here are too pessimistic**, see the error in the entry above.

Ideal fluid theory, same can as in the next entry. What leaks away is restored: fuel, heat, spin, trapped flux and pitch. That stands for
fuelling, current drive and beams. "Coil" is the pressure over the strongest field pressure at the wall, which decides the cost. Pitch: turns the
short way per turn the long way. Spin in radians per Alfven time; times in Alfven times. `python scripts/steady_ring.py run --cells 64`

**The question was whether a large ring can be calm.** Ripples finer than our grid are smoothed by the orbits of the ions in today's small
rings, but not in a plant, which is several hundred orbits across. `hamming/ripples.py` follows infinitely fine ripples layer by layer
(`steady_ring.py ripples`). The fastest one in the ring, and the deformations in the 3D simulation without controller:

| Spin, edge to core | Pitch | Coil | Finest ripples | 3D, 64 cells, growth of tilt / oval / triangle |
| --- | --- | --- | --- | --- |
| 0.6 to 0.6 | 0.35 to 0.87 | 48 % | grow in the inner third | about 0 / 0.08 / 0.02 |
| 0.6 to 0.6 | 0.63 to 0.95 | 39 % | 0.17 | 0.06 / calm / 0.06 |
| 0.6 to 0.9 | 0.35 to 0.83 | 45 % | calm | calm / 0.09 / calm |
| **0.6 to 0.9** | **0.63 to 0.96** | **39 %** | **calm in all 11 layers** | **0.02 / calm / calm** |
| 0.65 to 1.05 | 0.63 to 0.94 | 38 % | calm in all 11 layers | none above 0.01 |
| **0.65 to 1.05** | **0.63 to 0.78** | **41 %** | **calm** | **0.03 / 0.07 / 0.03** |
| the same, pressure even inside a depth of 0.35 | 0.63 to 0.76 | 38 % | 0.2 to 0.3 in the outer two layers | none above 0.01 |
| 0.3 to 0.6 or 0.4 to 0.7 | 0.63 to 0.96 | 36 to 40 % | calm but for one layer | 0.15 / 0 / 0.13 |
| 0.2 to 0.6, rising from the edge on | 0.63 to 0.95 | 40 % | calm | 0.3 / 0.07 to 0.6 / 0.3, half the pressure lost |

- **It takes both, spin and a faster core.** With the spin alone the ripples grow at 0.16, with the slope alone at 0.17, with both they die out,
  with a slower core they grow at 0.31. The outer fifth must turn like a solid body, otherwise its edge ripples.
- **Ripples need little spin, large deformations need much.** If the spin rises evenly from the edge on, 0 to 0.4 already calms nearly every layer.
  The tilt decides how fast the ring must turn.
- **A flatter or a taller can is worse.** At 0.77 and 1.15 times the height, 36 to 39 % and spin 0.6 to 0.9, tilt and oval grow at 0.15 to 0.29 after 20 Alfven
  times.
- **A pitch above 0.6 everywhere** removes the layer at 1/2 where the oval lives.
- **A pitch well below 1 in the core** (0.78 to 0.85 instead of 0.94) stops the tilt and raises the coil at 96 cells from 33 to 37 %, since the field no
  longer peaks at one spot of the lid. Near 1 tilt, oval and triangle all sit deep in the ring.
- **After a kick of 2 %, spin 0.65 to 1.05:**

  | Cells | Core pitch | Controllers | Coil | Time | What happens |
  | --- | --- | --- | --- | --- | --- |
  | 64 | 0.94 | tilt, oval | 38 % | 90 | all below 0.3 % |
  | 64 | 0.78 | tilt, oval, triangle | 41 % | 135 | tilt 0.2 %, triangle 0.02 %, oval held at 0.1 % |
  | 96 | 0.93 | tilt, oval | 33 % | 100 | tilt falls from 1.3 to 0.5 %, triangle grows to 0.8 % |
  | 96 | 0.93 | all three | 33 % | 90 | oval grows to 3 %, triangle 1.8 % |
  | 96 | 0.85 | all three, oval taught at 96 cells | 37 % | 55 | oval held at 0.5 to 0.8 %, tilt 0.5 %, triangle grows at 0.07 to 2.3 % |

  The pressure held in every run. No controller has held the triangle at 96 cells.
- **Without controllers at 96 cells:** core pitch 0.85: tilt calm, oval 0.07, triangle 0.06. With even pressure inside: tilt 0.05 to 0.09, oval 0.01 to 0.04, triangle 0.05.
- **How a controller fails:** it pushes at the wrong moment. The deformations turn at 0.77 per Alfven time and wave (tilt 0.8, oval 1.4 to 1.5, triangle 2.3), and an
  error of 0.1 in that speed was enough. Now 0.4 is allowed (`drift` in `Controller`). A model taught at 64 cells is a quarter turn wrong for the oval at 96, so
  teach on the grid that is tested. The triangle answers to the coils only weakly: holding 2.6 % would take 7 to 15 % of the field at the wall. In a plant
  the oval turns at about 600 kHz, so the coils must sit inside the metal wall.
- **Does not help:** more heat (43 %: the outer two layers ripple), spin 0.75 to 1.2 (oval 0.07 as before), spin 0.65 to 1.35 (calmer, but the motion is 40 % of the heat),
  a spin that rises from the edge on (tilt 0.15).
- **Second code** (32 cells, no controller): the pressure holds for 40 Alfven times at spin 0.6 to 0.9 (oval 0.6 %, tilt 0.3 %) and at 0.65 to 1.05 (tilt 0.9 %, still
  growing at 0.1; triangle 0.5 %). Too coarse to settle more, and the pitch at the edge sinks to 0.46 there.
- **Known elsewhere:** sheared rotation stops tilt and oval in a spheromak experiment and its simulation
  ([2025](https://iopscience.iop.org/article/10.1088/1361-6587/ada1f9), which gives no pressure), and calms ripples in tokamaks
  ([OSTI 42829](https://www.osti.gov/biblio/42829) a). Rings without spin: over 10 % in theory with a dented can
  ([Shumlak and Jarboe 2000](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/73054025) a), at most 8 % in our own search.

**What it does not show.** No orbits, no turbulence, a perfectly conducting wall at 1.08 radii, the second code only on a coarse grid. How profiles
and spin could be held, and at what power, is assumed.

**The faster core may come for free if the edge is pushed.** In tokamaks turbulence carries momentum inwards. Without any push in the core the spin then
rises as d ln(spin) / dr = V / chi. From 0.65 to 1.05 over 0.8 of a small radius of 0.6 R needs R V / chi of about 1. Measured: 1 to 10 in compact
tokamaks at high pressure ([NSTX, MAST](https://w3.pppl.gov/~wgutten/talks/Guttenfelder_TTF_2016_2_short.pdf)), 1.4 + 1.2 R/L_n in
[JET](https://orbit.dtu.dk/en/publications/parametric-dependences-of-momentum-pinch-and-prandtl-number-in-je/) a. Against it: theory finds almost no such flow at
high pressure in a compact ring, and in C-2W, the only pushed ring without a coil in its middle, the core turns like a solid body.

**Price** of a deuterium-only plant at 40 %. A D-T steam plant costs 78 dollars per MWh. The spin takes 2 x motion / heat x (heat stays / momentum stays)
of the heating power, at 0.2 dollars per W as for a voltage at the edge; beams cost ten times that. At 0.45 no electricity is left.

| Momentum stays, compared with heat | as long (large tokamaks) | twice as long | five times as long | no spin needed |
| --- | --- | --- | --- | --- |
| Spin 0.6 to 0.9, motion 22 % of the heat | about 200 | about 65 | 49 | 43 |
| Spin 0.65 to 1.05, motion 29 % (interpolated) | impossible | about 85 | about 51 | 43 |

Compact tokamaks reach more than five times as long: 170 against 30 ms in [NSTX](https://nstx.pppl.gov/nstxhome/DragNDrop/Publications_Presentations/Publications/2008%20Papers/Solomon_PRL.pdf).
Whether a ring in a can does is not known.

## Ring turning like a solid body at 48 %: calm on the grid with two controllers, but not for large plasmas (2026-12-26)
Pitch 0.35 to 0.87, spin 0.6, pressure flat where the pitch is 1/2. `steady_ring.py run --model model.npz pitch_edge=0.3 pitch_centre=0.95 heat=2.7 spin_centre=-0.6`
- With both controllers tilt and oval stay below 0.1 % for 220 Alfven times at 64 cells; a triangle creeps up to 0.5 %. At 96 cells calm to 90 (stopped).
- A ring turns oval where its pitch is 1/2, triangular at 2/3, square at 3/4. A strong rise of the pitch leaves each only a thin layer.
- **Coarse grids flatter the ring.** With the pitch left alone it was calm to 200 on 48 and 64 cells, but oval from 80 and tilted from 125 on 96.
- The controllers must be taught on a round ring, for long enough (24) and without damping the late part, or they miss the slow modes. Control field: 0.03 to 0.5 % of that at the wall.
- A voltage at the edge turns the core like a solid body in C-2W ([Gota 2019](https://sun.ps.uci.edu/zlin/bib/gota19.pdf)).
- Known: SSPX was calmest with the pitch between 1/2 and 2/3 ([OSTI 20783130](https://www.osti.gov/biblio/20783130) a). TAE's controller of 2025 holds
  position and length of a field-reversed ring, not tilt or oval ([paper](https://iopscience.iop.org/article/10.1088/1741-4326/ae213e)).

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
