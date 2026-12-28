# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## Cooling the edge of a ring while it stays calm: works from 80 to 59 %, below that the edge ripples (2026-12-27)
Same can, same assumptions and units as in the next entry. `hamming/ring_search.py` finds every large deformation at any speed, and the ripples in 14 layers, then
changes all 28 numbers of the ring together by linear programming towards a colder edge and more pressure. `python scripts/design_ring.py improve`

| Ring | Edge / highest pressure | Coil | Motion / heat | Fastest ripple | Fastest large deformation in 2D, viscosity 5e-4 |
| --- | --- | --- | --- | --- | --- |
| Start | 80 % | 38 % | 0.27 | 0.07 | oval 0.08 |
| Calmest | 59 % | 39 % | 0.26 | 0.04 | tilt 0.01, torn tilt 0.06 |
| Followed in 3D | 40 % | 42 % | 0.23 | 0.7 at depth 0.05 to 0.1 | none |
| Coldest | 27 % | 46 % | 0.19 | 0.7 at depth 0.05 to 0.15 | none |

- **`RING`** goes on from the calmest: edge 54 %, coil 42 %, motion 0.22, no ripple in any of 47 layers with 16 places of the wave each. With a viscosity of 1e-4 a triangle still
  grows at 0.14, an oval at 0.08 and a tilt at 0.04.
- **The two last rings are not calm.** Where the spin is nearly uniform the ripple check tried only one place of the wave, not the worst one, and the search went straight into that gap.
  Corrected on the same day. The 3D grid is too coarse for ripples in so thin a layer.
- **The third ring in 3D**, 96 cells, kick of 2 %, no controller, 74 times: it holds 42 % at a motion of 0.24. Tilt falls from 1.0 to 0.25 %, triangle from 0.5 to 0.2 to 0.3 %. The oval
  first falls from 0.6 to 0.07 %, then grows from time 45 on at 0.05 to 0.07 to 0.6 %.
- **That oval sits in the innermost fifth of the ring, where the pitch falls to 0.5 and below.** In 2D it grows at 0.08 with a viscosity of 1e-4, on 48 and 64 cells, and is hidden with
  5e-4, as used for the table. The search now uses 1e-4 and keeps the pitch above 1/2 up to the centre.
- **Its tilt on finer grids**, viscosity 5e-4: -0.005, -0.001, -0.007 at 48, 56 and 64 cells. At 32 and 40 cells the grid itself makes it tilt, at 0.12 and 0.03.
- **Still open: the edge.** Field lines just outside end on the metal, so the pressure must go to nearly zero on closed surfaces. 48 rings with an edge at 4 % all rippled there at 0.1 to 0.5, whatever the spin and however wide the rise.
- **Better start from a cold edge.** The hot rings are calm because their pressure is nearly flat inside and falls in one step at the edge, where nothing checks it. 75 rings with 4 to 6 %
  at the edge and pressure rising steadily inwards: without spin about 4 to 11 % coil are nearly free of ripples. With a spin that rises steadily from 0.05 to 0.3 at the edge to
  1.2 or 1.3 in the core it is 30 % (ripples up to 0.07) and 38 % (0.18). Edge faster than core: worse. Tilt, oval and triangle of these rings still grow at 0.1 to 0.3.
- **Steered from there: 43 % coil with 17 % at the edge, but it tilts.** Ripples at most 0.03 in 2D, although 0.3 to 0.9 in most layers if they did not slide past each other. Tilt and
  oval still grow at 0.05 to 0.07 in 2D. In 3D it holds 45 % for 25 times without a controller, then tilts by 50 % until time 41.
- **The tilt of cold-edge rings is not driven by pressure.** It stays at 0.05 to 0.29 with 40 % of the pressure, a flatter can, less spin, other wall gaps, and with a pitch below 1 everywhere.
  It turns about as fast as the outer layers, and an outer layer that spins faster (0.4 instead of 0.05) slows it from 0.11 to 0.03, but then the outermost layer ripples.
- **None of the cold-edge rings is calm: waves with 5 to 8 crests around the axis were never checked, and they grow at 0.1 to 0.5.** The matrix covered 1 to 3 crests, the ripple
  theory only very many, and it assumes a pitch that changes over the wave. Where the pitch is nearly constant it says "calm" and is wrong.

  | Ring | Coil | Pitch, edge to core | 1 to 3 crests | 5 crests | 8 crests |
  | --- | --- | --- | --- | --- | --- |
  | The one above | 43 % | 1.27 to 0.59 | 0.07 | 0.11 | 0.23 |
  | Steered on from fast outer layers | 46 % | 0.94, then 0.54 to 0.61 | 0.08 | 0.32, on 96 cells 0.27 | 0.3 (7 crests) |
  | Pitch falls evenly | 30 % | 0.95 to 0.56 | 0.21 | 0.25 | 0.14 |
  | Pitch rises evenly | 33 % | 0.64 to 1.06 | 0.20 | 0.44 | 0.50 |
  | Same pitch everywhere | 44, 40, 37 % | 0.65, 0.70, 0.75 | 0.19, 0.24, 0.19 | | |
- **Closed again by the search with 1, 2, 3, 5 and 8 crests at once.** In ten rounds from the first ring of this table: 42 % coil, 13 % at the edge, motion 0.25, and with 4, 5, 6, 7, 8,
  10 and 12 crests nothing grows faster than 0.02, on 56 cells. So a spin that rises steadily inwards does tear apart every short wave at this pressure.
- **What remains is the tilt of the ring as a whole, and its surroundings drive it.** With bad conductors around it (0.1) it grows at 0.26, with 0.005 at 0.16, with 0.001 at 0.09.
  **A metal shell that follows the field outside the ring** (`SHELL`, 0.03 radii away at half height, up to 0.1 at the ends, open along the axis for the exhaust) brings it to
  0.05 in a poor conductor and to 0.02 to 0.04 in a good one, whatever is in the gap. At a third of that distance it does harm. The search now has it: 39 % coil, 14 % at the edge, all
  below 0.05.
- **That ring in 3D without a controller, kick of 2 %:** on 64 cells calm for 95 times at 42 % (tilt 0.2 to 0.5 %, oval and triangle below 0.06 %). On 96 cells it holds 40 % and
  the tilt falls from 2.8 to 0.5 % until time 61, then grows at 0.09 to 16 % at time 96. The finer grid damps less. Better than the 25 times before, not calm.
- **The rest of the tilt sits in the core**, turns at 0.3 and grows at 0.03 to 0.06 for almost every change of height, gap, pressure, spin and pitch. A dense mantle around a core half
  as dense would stop it, but density evens out inwards, so it is not allowed. An even density is no better for the tilt, but it lifts the held pressure to 47 %.
- **A better conductor slows the tilt and speeds up the waves inside.** At 96 cells the tilt falls from 0.09 to 0.054 to 0.02 with a resistance of 2e-4, 5e-5 and 1e-5; an oval in the
  middle rises from below 0 to 0.06 to 0.09. The search now uses 5e-5.
- **The ring that has settled in 3D tilts twice as fast as the one that was drawn** (0.11 against 0.05). A design needs that much reserve.
- **Different drift of ions and electrons does not save a cold edge at plant size** (150 ion skin depths). It calms ripples with more than about 18 waves in an edge that spins like a
  solid body, but hardly in one that does not, and it slows 8 waves only from 0.28 to 0.24.
- Without spin it does not tilt either. The spin is there for the ripples.

**Rings that failed**, all with a kick of 2 % at 96 cells in 3D:
- The start above holds 36 % for 120 times and looks calm, but its oval grows at 0.08 in 2D on two grids. Why the 3D run does not show it is open.
  **A quiet 3D run alone proves nothing for a plant.**
- Edge faster than core and nearly cold edge (10 %): 54 % in 2D, but it tilts at 0.35 and is over by 50 % after 20 times. The tilt stays between 0.2 and 0.37 for eight other profiles of
  spin. Pressure profile and form feed it, not the spin.

**Traps.** Each was found because a ring that looked calm failed.
- The search had put a hollow into the pressure at a third of the depth. Heat flows outwards, so none can last. The pressure now has to rise inwards; it costs 1 % coil.
- A search finds every gap in its own checks. Look at a result that improves suddenly with a second, independent measure before going on.
- A slope of the spin calms a ripple only if it moves it along the line fast enough against the shear of the field. If not, take the worst place of the wave.
- Too much viscosity in 2D hides slow deformations that grow in 3D. Judge at 1e-4.
- A search near a few turning speeds misses modes. Cover all speeds from zero to the fastest spin times n.
- In a good conductor the matrix grows waves of its own, a few cells long, at up to 0.6 on 48 to 72 cells. A weak damping of such waves (`GRAIN`) removes them, and 48 cells then
  agree with 96 within 0.02 to 0.04.
- The few cells around the axis cannot tell three crests from one. The "triangle" of older 3D runs, always 0.44 times the tilt, was the tilt.
- With 9 waves and more the 2D matrix grows modes of its own at 48 cells. Use the ripple theory there.
- A calm layer does not show how close it is to rippling, so that the search runs blindly into the limit. Check each also with a steeper fall of pressure.
- The profiles are smoothed. Read edge pressures from `edge_share`, not from the numbers of the ring.
- With a perfectly conducting plasma outside, resistance makes the ring tilt slowly. The plasma there is cold and conducts badly.
- The gap to the wall decides the pressure over the coil field: 0.005 radii more or less change it by a sixth. Draw the ring with given trapped flux; with given
  outer radius there are two solutions.
- **Setting the spin at every point** breeds round stripes two or three cells wide at 96 cells, which drive tilt and oval and cost a seventh of the pressure.
  All runs of the next entry had this error. Each closed surface is now pushed as a whole.
- **Holding only the spin** lets the plasma stream along the field lines, at up to half the speed of the spin, with 34 instead of 27 % motion. Collisions stop this in a real plasma.
  Now it is held at zero, and 3D and 2D agree on pressure and motion within a few percent.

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
