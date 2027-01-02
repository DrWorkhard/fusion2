# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## Would a spinning ring make a power plant? No, not by what we know (2026-12-30, second round 2027-01-02)
Reviews by reading and small calculations, for a D-T plant of 400 to 2,500 MW fusion with 2.5 to 3 T at the wall. The pressures, the price of the spin and the power for the current were calculated twice.

| Point | Verdict | Number |
| --- | --- | --- |
| Hot edge | kills it as drawn | 14 % of the highest pressure is about 0.5 MPa; on open field lines it would lose tens of GW against about 80 MW of alpha heat. Payable are 0.1 to 1 % of the highest pressure at 30 to 300 eV, so even the rings with 8 % fail by a factor of 8 or more. It has to fall inside the closed surfaces |
| Current | no steady drive | Without a post pressure and any push around the axis cannot make the toroidal field: 87 % of the current along the field must be driven. Waves or beams need 430 to 1,200 MW, the resistive minimum is 4 to 7 MW. Undriven, a ring of 7 m at 25 keV stays calm in 2D for 30 to 40 s (soft limit), so only pulses are left: 200,000 to 800,000 a year. A pitch that holds itself while the field decays has to be as low as 0.2 to 0.3 everywhere, which is wildly unstable. One that holds nearly still for 65 to 80 s exists on paper, almost calm in 2D, but only at 20 % held pressure. Of 13 ways compared two stay under 100 MW on paper: thin current streams from guns along the axis for the outer fifth (37 to 83 MW at the very least, 300 at worst) plus a slow swing of the outer coils (11 MW, a minute). The guns need a relaxation that probably lets the heat out |
| Price | **kills it** | D-T 64 $/MWh with endless current and spin for free, 76 to 216 pulsed, against 78 for the reference and 26 as the goal: 1.3 times cheaper at best. Calculated twice. Interest during construction, which our model leaves out, adds a tenth to all of them. Deuterium alone 43 to 46, but only with cheaper buildings and converters than D-T gets; on equal terms 58 to 74 |
| Copper shell | kills it in front of the blanket | 6 cm from the plasma: about 50 dpa a year, and each cm costs 0.13 of the tritium bred. 5 to 10 cm of flowing lithium in its place would cost almost no tritium; unproven are its flow and surface. Behind the blanket (0.1 to 0.2 radii) the ring tilts at 0.07 to 0.26 in 2D. Spin does not stop the slow leak through a real shell (0.1 to 10 per second), coils at some 10 Hz could |
| Spin | payable only from the edge | Momentum stays 1 to 1.5 times as long as heat in most tokamaks, over 5 in NSTX. A push spread through the plasma or beams cost too much; a voltage at the edge 2 to 8 % of the output, if momentum flows inwards by itself, more strongly (R V / chi of 4.6) than theory gives |
| Heat | far extrapolation | 1.5 times the ITER scaling, half of the NSTX one. The shear should stop ion turbulence, not the electron kind. Field lines carry none of it: followed for 6,000 radii on a round grid, none leaves from depth 0.1 (0.15 in `RING`) inwards and they wander by at most 0.004 in `RING` and 0.01 in the ring with pitch 0.90, 0.56, 0.93. The wander of up to 0.07 on the square grid is made by that grid |
| Up and down | fine | The ring is pushed back by a perfect shell, by a leaking one and, just, by the coil field alone. In 3D on 40 cells without any brake a push swings and fades within 20 times. Behind a real shell 1 % of stray field shifts it by 30 to 40 cm: coils must hold its place, with less than 1 MW |
| Alphas | fine | 0.1 to 0.6 % lost. But they add a quarter to the pressure |
| Orbits of the ions | fine for large waves | Hall and gyroviscous terms in 2D change 3 crests by 0.002, ripples above 15 to 57 crests are calmed. How pressure behaves along field lines matters more. In a plasma without collisions it differs along and across the field, and that adds 0.02 to 0.05 to the slow triangle of all four rings tried (2D, 64 cells, not converged). 3D does not know this and is probably too kind |
| Start | possible in 2D | Without spin a ring is unstable somewhere between 6.5 and 18 %; half the spin carries 15 % calmly. Spin first, then heat |
| End of a ring | serious | 240 MJ, enough to melt tungsten if it comes within 0.1 ms |

**38 % is the flattering number.** The same state gives 29 % for the plain mean pressure over the strongest field pressure at the wall, and 23 % for the mean pressure over the mean field pressure, which is closest to
the beta others publish. In 3D the controllers replace 1.2 to 2.3 % of the spin per Alfven time but only 0.2 % of the heat: friction on the grid or outflow, not known which.

## How little spin and how cold an edge can a calm ring have? (since 2026-12-29)
Field lines just outside the ring end on the metal, so a plant needs almost no pressure at the edge, and every bit of spin costs power. `hamming/ring_search.py` finds the deformations with 1 to 8 crests around the
axis at any speed and the finest ripples in 16 layers, then changes all numbers of the ring together by linear programming.

Units: times in Alfven times. *Held* is the pressure over the strongest field pressure at the wall (3D values are about a tenth higher than drawn ones). *Edge* is the drawn pressure at the edge over the highest one. *Motion* is
over the heat. *Pitch* is turns the long way per turn the short way. 3D: Athena++ with a fifth-order scheme (`scripts/athena/ring.cpp`, `design_ring.py follow --athena`), kick of 2 %, heat, fuel, spin and pitch held, no controller of any deformation.

| Ring | Held | Edge | Motion | In 3D |
| --- | --- | --- | --- | --- |
| **`RING`** | 38 % | 14 % | 0.41 | **Passes so far.** 96 cells for 164 times (tilt 0.08 % at the end), then 128 cells from 79 to 170, carried over and not kicked again: tilt climbs from 0.15 to 0.5 %, the rest below 0.12 %, no field line lost from depth 0.2 inwards. Full round circle from the state at 169, round part held: 60 times so far, every wave below its start (tilt 19 to 15, triangle 10 to 7, in 1e-4 of the Alfven speed), no line lost in 6,000 radii. A fresh start on 128 cells is running |
| The 36 % ring below with a low pitch outside (0.48 down to a depth of 0.2) | 45 % | 13 % | 0.23 | **Fails, but shows the way.** Same pressure profile; the low pitch outside alone raises it from 33 to 42 % as drawn. 96 cells: tilt stays at 0.2 % without creeping to time 71, triangle and 5 crests at 0.4 %. But from 60 on an oval grows in the core, 0.4 to 0.9 %, at depths of 0.75 to 0.95 where the pitch is flat at 0.8. The fine round grid shows the same oval, and 4 and 6 crests at the edge |
| The same, pitch 0.53 to 0.55 outside, rising to 0.91 in the core (friction 0.33) | 42 % | 13 % | 0.26 | **Fails late.** 96 cells: quiet for 119 times (tilt and oval 0.24 %, triangle 0.37 %, no line lost from depth 0.2), then all three climb, to 0.55, 0.57 and 0.76 % at 146, at depths of 0.7 to 0.9, while pressure and pitch stay as drawn. Fine round grid, round part held: no line lost from depth 0.1 in 80 times and all else fades, but the oval grows in steps with pauses, 25, 36, 90, 132 (1e-4) at 1, 40, 80, 94, in the field to 1.7 %, still without losing a line. 2D shows it only with a little less toroidal field and more resistance, see below |
| A cold edge with pitch 0.55 outside, rising to 0.87 (friction 0.38) | 39 % | 7 % | 0.30 | **Fails on 128 cells.** 96 cells look calm for 169 times with full upkeep and the edge drained: edge settles at 9.5 %, tilt, oval and triangle 0.06 to 0.24 % without a trend, no line lost from depth 0.15 inwards. Fine round grid, round part held: 109 times without losing a line from 0.1. But on 128 cells 7 crests grow at 0.04, which the coarser grids swallow (the round one has 7 cells per crest there), then stand at 0.5 %, and with them the triangle climbs to 1.6 % at 64, where 8 of 12 lines are lost from 0.1 and 3 from 0.15 |
| The same, pitch 0.62 outside (friction 0.33) | 41 % | 8 % | 0.28 | **Fails.** Triangle 0.3 to 1.05 % from 11 to 39 on 96 cells, real: it grows in a fine round wedge too. 2D gives 8 crests 0.08 |
| Pitch 0.90 at the edge, dip to 0.56 at a depth of 0.3, 0.93 in the core (friction 0.31) | 38 % | 8 % | 0.26 | **Open.** Edge settles at 10 to 12 %. 96 cells: calm for 101 times, tilt 0.5, oval 0.2, triangle 0.4 %, none of 108 lines lost at 41. 128 cells: calm to 64, then the triangle rises from 0.57 to 1.00 % at 74 and falls to 0.81 at 79; 3 of 12 lines lost from depth 0.1, none from 0.15 inwards; running to 120. Full round circle, round part held: 60 times without growth, no line lost |
| Low pitch outside rising steadily: 0.50 at the edge, 0.68 at a depth of 0.3, 0.94 in the core (friction 0.46) | 42 % | 11 % | 0.33 | **Fails on 128 cells.** Triangle 0.35 to 1.2 % from 24 to 56, also without any upkeep; 96 cells show only 0.46 % at 81. On a full round circle it fades, why is not known |
| Mix of three rings, pitch 0.80 at the edge, dip to 0.56 at a depth of 0.3, 0.79 in the core (friction 0.38) | 42 % | 11 % | 0.29 | **Fails slowly.** 96 cells for 71 times: none of 108 lines lost, not even from depth 0.1, tilt, oval and triangle 0.2 to 0.45 %. But 5 crests grow at 0.025 per time without a stop, 0.3 to 1.3 %, strongest in the pressure at a depth of 0.4, where the pitch is flat near 3/5. On a fine round wedge, round part held, they stand still after 15 times. 2D gave -0.010. With the dip lifted to 0.61 (off 3/5) the same wave grows at 0.05 from 21 on, so 3/5 is not the only cause |
| A cold edge with pitch 0.47 to 0.50 outside, rising to 1.0 (friction 0.31) | 44 % | 8 % | | **Fails.** 96 cells: lines leave from depth 0.2 and 0.3 already at 26, an oval grows to 1.7 % by 69 |
| Edge nearly at rest, moderate spin in the core | 34 % | 27 % | 0.18 | **Fails.** On 128 cells the tilt comes in swells, each larger: 1.5 % at 55, 2.4 % at 90, 4.1 % at 123, on average 0.02 per time. 96 cells flatter it: 2.1 % at 169. The rest stays below 0.6 %. The outer fifth slowly opens: lines lost from depth 0.2 none at 70, 33 % at 169, never from 0.3. Two tilts beat; the one that grows almost stands still (0.05 per time). Gentler when left alone, see "The creeping tilt" |
| The same, cooler edge | 33 % | 10 % | 0.22 | 96 cells for 70 times: tilt climbs to 2.0 % by 58 and stands, no line lost from 0.2 inwards. Carried on as a full circle on the fine round grid with the round part held, every wave fades for 40 times (tilt to a half) and none of 108 lines leaves. Its edge warms to 18 to 20 %, the run let no heat out |
| Midway between it and `RING` (friction 0.40) | 36 % | 13 % | 0.31 | Open. 96 cells for 111 times: tilt climbs in steps to 2.4 %, the rest below 0.3 %, none of 108 lines lost, not even from depth 0.1. With the shell at half the distance from 61 on the tilt swings between 0.8 and 1.9 % without creeping, and 1.2 % is left at 111. On the fine round grid, round part held, tilt and triangle fade |
| Between that and the next one (friction 0.35) | 35 % | 7 % | 0.28 | **Passes so far.** Settles with 11 % at the edge. On the fine round grid, round part held, every wave falls by more than half in 41 times and none of 132 lines leaves. On 96 square cells with only the edge drained nothing creeps in 40 times: tilt 0.3 %. With everything held it lasts 111 times there: the tilt swings between 0.3 and 1.1 % without creeping. The triangle climbs from 0.3 to 1.0 %, but carried over to the fine round grid it turns round after 32 times and falls. No line lost from depth 0.15 inwards. Still to come: 128 cells |
| The same, cold edge, first version | 32 % | 5 % | 0.23 | **Fails late.** On 96 square cells a triangle grows at 0.04, an error of the grid (see below). On the fine round grid it stays bounded for 69 times with the round part held, and for 40 more with nothing held. With only the edge drained, which keeps it cold (9 to 12 %), it looks fine for 50 times. Then triangle and oval grow to 2.9 and 1.7 % and lines leave from depth 0.1 to 0.4. By then the spin outside had fallen to a quarter |
| The same, cold edge, less toroidal field in the core | 33 % | 5 % | 0.22 | **Fails.** Looks fine at 69: no line lost from depth 0.2. But the triangle climbs without a stop, 0.2 % at 21, 1.0 % at 69, 4.2 % at 109, where lines leave from nearly every depth. Real: it grows at 0.07 on the fine round grid too |
| Three rings with full spin and a very cold edge | 36 to 38 % | 1 % | 0.45 to 0.50 | **Fail.** The first turns triangular, the others tilt at 0.04 to 0.09. The best, with the shell at half the distance, holds 35 % for 79 times while its tilt creeps from 1.3 to 4.9 %. 2D gave that tilt 0.00. The cold edge itself is not the cause: the tilt sits at a depth of 0.6 |
| Core pitch 0.80 to 0.85 | 37 % | 14 % | 0.28 | Oval grows at 0.04 on 96 and on 128 cells |
| Five rings near `RING` with less motion | 38 to 39 % | 14 % | 0.24 to 0.35 | Triangle grows at 0.04 to 0.12 on 96 cells. Real in three, mostly an error of the grid in the ones with 0.29 and 0.35, which sit at the limit |
| Spin only in a thin rim | 39 % | 17 % | 0.03 | Tilt climbs to 5.9 % by time 69 |
| No spin, dip in the pitch | 34 % | 18 % | 0 | Waves stay below 1.4 %, but 42 to 75 % of the field lines escape by time 36 |
| The same on a round grid | 28 % | 10 % | 0 | A real wave with 4 crests grows to 1.9 % by time 36; lines stay from 0.3 inwards |
| The same on a round grid | 20 % | 7 % | 0 | A kick of 5.5 % dies out within 26 times: tilt 2.2 to 0.6 %, square 3.2 to 0.2 %, triangle 3.0 to 0.2 %. No line lost from depth 0.2 inwards. No controllers |

**What makes a ring calm**
- **A cold edge costs motion, not pressure.** An edge of 1 % needs a high, flat pitch outside (0.94 to 0.90 down to a depth of 0.3), which lets the spin tear the ripples apart. 3 to 5 % would still lose GW along the open lines; 1 % is the optimistic end.
- **Pressure that rises steadily inwards.** Hot rings look calm because their pressure falls in one step at the edge, where nothing checks it.
- **A spin that rises steadily inwards** tears short waves apart. Without spin 4 to 11 % are nearly free of ripples, with it 40 %.
- **A metal shell that follows the field outside the ring** (`SHELL`: 0.03 radii away at half height, up to 0.1 at the ends, open along the axis). In a plain can the ring tilts at 0.09 to 0.26. At a third of that distance it does harm. If
  it conducts badly the ring slips at about 100 times the resistance: copper in a plant gives about a second, or 50 ms if only 1 cm thick.
- **A low pitch outside, but not 1/2.** 0.53 to 0.55 down to a depth of 0.3 instead of 0.8 to 0.9 at the edge: a fifth more pressure from the same profile, a third to two fifths less friction than `RING`, 20 % less resistive loss (half of it in the outer tenth), and no creeping tilt. A broad layer at 0.47 to 0.50 swings with every even wave. The core pitch has to rise; flat at 0.8 it grows an oval.
- **A flat pitch where the pressure falls always grows the wave that fits it** (infernal modes): 5 crests at 3/5, 7 at 4/7, 8 at 5/8, the oval at 1/2. Moving the flat part only changes the number of crests. With a pitch that rises steadily from 0.50 at the edge over 0.68 at a depth of 0.3 to 0.94 in the core, 7 crests go from 0.063 to -0.007 in 2D.
- **No layer with pitch 1**, or the tilt turns with it at 0.03 to 0.06. A pitch near 2/3 in the core feeds a triangle, a flat pitch of 0.8 an oval, below 1/2 another oval. The same pitch everywhere is bad (0.13 to 0.24), a steep change too.
- **A dip in the pitch does part of what spin does.** 0.83 at the edge, 0.57 at a depth of 0.35, 0.82 or more in the core: without spin waves grow at 0.04 to 0.07 at 34 % instead of 0.45.
- **An edge nearly at rest, but some spin in the core.** The fall of the spin to zero at the wall drives a tilt: 0.033 in 2D with edge spin 0.25, 0.016 with 0.05, none without. A core at rest grows waves with 3 and 4 crests.
- **Without spin growth rises smoothly with pressure**: held 11 % 0.018, 21 % 0.024, 28 % 0.040, 33 % 0.058, 36 % 0.087 (waves with 1 to 8 crests, own second code). A ten times better conductor halves it at 28 %.
- **Friction sets the price of spin, not motion.** Density times r^2 times the squared slope of the spin, over the heat, with the fall to zero at the wall: `RING` 0.57, spinning rim 0.48, the ring with half the friction 0.27. 13 times less motion saves half at best.
- **One temperature on every surface** in 3D, as electrons enforce it. Without it plasma piles up at the top and bottom and feeds oval and triangle.

- **The tilt that almost stands still was our error.** Until 2 January `ring_growth.py` let the resistance outside make field from nothing, and every spinning ring seemed to tilt at 0.04 to 0.05 (also slow ovals and triangles). Corrected, it is
  gone (0.00 on 64 cells). What is left is a tilt that turns at 0.2 per time, 0.03 in `RING` and 0.00 in the ring with pitch 0.90, 0.56, 0.93; in 3D on a round grid it fades in `RING`. Older 2D numbers for waves that hardly turn carry this error; waves that turn change by 0.02 at most.

**The creeping tilt is fed by what keeps the ring alive, mostly by holding the pitch.** The ring with the edge nearly at rest (34 %), 96 cells, continued from 169, tilt in %:

| Held up | 171.5 | 179 | 186.5 | 191.5 | 196.5 |
| --- | --- | --- | --- | --- | --- |
| heat, fuel, spin, flux, pitch | 2.25 | 2.52 | 2.60 | | |
| spin only | 2.23 | 2.3 | 2.00 | 1.89 | |
| heat and fuel only | 2.24 | 2.38 | 2.17 | | |
| nothing | 2.23 | 2.15 | 1.68 | 1.40 | 0.91 |

On 128 cells from 126 to 156 it climbs from 4.0 to 4.8 % with all of it and falls to 2.6 % without.
Held pressure (34 %) and motion are the same in all four. No controller pushes the tilt itself (less than 0.0003 per time, 0.01 would be needed). They restore the round ring that the tilt draws on, so a plant would probably have the creep too. On the
fine round grid with nothing held the tilt neither grows nor fades for 40 times (1.0 to 1.5 %) and no line is lost from depth 0.2, while the outer spin halves. Holding only the round part there is somewhat too kind: the tilt fell to a half.
What they keep up is the outer pitch. It is drawn with 0.8 at the edge, a dip to 0.56 at a depth of 0.4 and 0.9 in the core. Left alone it falls outside within 30 times to about 0.5, without the dip (toroidal field leaks out through the
resistance of the grid, faster than in a plant), and the tilt falls with it on both grids. In the ring with 36 % the same start gives after 30 times 1.5 % with only heat and fuel, 1.9 % with only spin and 2.7 % with everything. Everything on again, but the pitch held where it had settled: no creep for 40 times (1.3 to 1.7 %), and the outer field lines close again.

**How to tell that a ring is calm**
- **Look at field lines, not only at waves.** Follow 12 lines from each depth for 60 radii. Rings with spin lose none from a depth of 0.2 inwards and the lines wander by 0.01 to 0.1, with a spinning rim only by up to 0.37.
- **A square grid is a fixed error field for a ring at rest** and reads as 4 crests at 4 % in every run. Judge rings without spin only on a round grid.
- **2D must show clear decay on the settled profiles**, at 64 to 88 cells, with viscosity and resistance of both 1e-5 / 5e-6 and 1e-6 / 1e-6, for 1 to 8 crests. More resistance (5e-5), 48 cells, or too much `GRAIN`
  hide triangle and oval; half a ring in round coordinates with the round part held is too kind to the oval.
- **Check waves a second time with 2 % less toroidal field and a resistance of 5e-5.** Only this shows the fast oval (0.5 turns per time, in the core near mid height) that brings down the ring with 42 %: 0.037. It fades in `RING` (-0.009) and in the ring with friction 0.35 (-0.007).
- **Check 5 to 12 crests too.** As drawn, none that turns faster than 0.2 per time and crest may grow above 0.02: `RING` stays below 0.017, all rings with a flat pitch outside break it. 96 square cells and 48 cells around the round grid swallow them, 128 square cells show them. Testing the ring as 3D leaves it instead of as drawn does not help: a slow triangle (0.18 turns per time) then reads 0.02 to 0.06 in rings that stay calm and in rings that fail. For 5 crests 2D reads 0.03 too low.
- **The square grid makes waves of 0.2 to 0.3 % by itself.** The ring with pitch 0.90, 0.56, 0.93 on 96 cells with a tenth of the kick has after 14 times nearly the same waves as with the full one (tilt 0.30 against 0.37 %, oval 0.19 against 0.20, triangle 0.13 against 0.34), and its lines wander as far as in the full run at 101. Only what exceeds that, or grows, counts. Part of the noise starts in the thin gas next to the metal.
- **Ripples belong checked down to a depth of 0.91.** Before 31 December the search stopped at 0.75 and missed one at 0.2.
- **A new wave first grows for three to five times**, by a third to a half, whatever becomes of it. Only what comes after counts.
- **Differences of 0.02 to 0.03 in 2D mean nothing.** Resistance written in another way, equally right, moves the triangle by that much on 64 cells. Over 27 rings the 2D growth of 3 crests tells those that failed in 3D from those that did not no better than a coin. 2D finds what grows at 0.05 and more, such as the 7 crests at 0.063, which a second code written from scratch confirms (0.071 against 0.072 on 80 and 64 cells). The rate halves if the outermost 4 % of the ring conduct well, which our matrix does not assume.
- **Calm for 120 times is not calm for good.** One ring tipped over at time 240. 64 cells hide the triangle.
- A second 3D program, a second linear code and a third of the ring in round coordinates agree with the results above. The drift of ions against electrons (150 ion skin depths, plant size) helps neither triangle nor edge.
- **Only a fine round grid can judge a core triangle.** A third of the ring in round coordinates starts from the settled 3D ring and its own triangle, the round part is held. It takes 20 minutes and needs 15 times: every wave first rises for 7 times. The same with a wedge as wide as one crest, 16 cells each, judges 5 to 9 crests: 7 crests grow at 0.066 in the ring with pitch 0.55 outside (2D: 0.063). The hole at the axis must stay below depth 0.1. At a radius of 0.25 it cut all layers out to depth 0.38 and hid that wave.
  96 square cells correspond to 48 cells to the wall. Growth by cells to the wall:

  | Ring | 48 | 64 | 96 |
  | --- | --- | --- | --- |
  | Half the friction, 5 % edge, first version | 0.035 for 28 times | | rises for 7 times, then dies out |
  | the same, less toroidal field in the core | | | 0.07 for 16 times |
  | Motion 0.24 | 0.11 | | 0.06 |
  | Motion 0.29 | 0.053 | 0.040 | about 0 |
  | Motion 0.35 | 0.046 | 0.034 | -0.03 |

  2D agrees where the wave dies out, but gives 0.02 at most for the ring that grows at 0.07. The matrix itself is right: stepped in time it follows the wave of the round grid. But some ten nearly neutral waves turn at the same speed and grow together
  for a while, though each alone hardly does. The search looks at single waves only, so "calm in 2D" is no proof.
- **70 times are too short.** Two rings that looked fine at 70 were tilting or had lost their surfaces at 110. On the round grid one looked fine for 50 and failed at 70.

**Traps**
- The fast single-precision solver of the 2D matrix fails on settled rings with 96 cells and a viscosity of 1e-6 (invented growth of up to 0.6). Drawn rings on 64 cells agree with double precision to 0.001.
- A search finds every gap in its own checks. Look at a sudden gain with a second measure, and watch waves that sleep far below zero: they can wake within one step.
- The parabolic scheme (PPM) switches between formulas at the steps of the metal wall and turns rounding errors into motion of 1 %.
- Controllers can feed a wave. Push the spin of whole surfaces, heat them evenly, hold the flow along the lines at zero, brake the round stream that the grid stirs. Setting the spin point by point cost a seventh of the pressure.
- A metal cell must keep its field exactly. One zeroing in the wrong branch, or a small leak, made calm rings tip over.
- The edge rubs on the exhaust: draw it with spin and density as they settle, or a tilt wakes at 0.02.
- The gap to the wall decides the pressure over the coil field: 0.005 radii change it by a sixth. Draw the ring with given trapped flux.
- The matrix grows waves of its own, a few cells long, in a good conductor (removed by `GRAIN`: 4e-4 on 64 cells, 2e-4 only from 80 cells on, or slow waves of up to 0.4 appear) and with 9 crests or more. A tilt that does not turn is a stream along the axis in the outermost layer; settled rings have none.
- The ripple theory takes for granted that the pitch changes over the wave. Where it hardly does, it says calm and is wrong.

## Why the core has to spin faster than the edge, and what the spin costs (2026-12-26)
Older runs with 64 and 96 cells in a plain can, an early scheme and heating cell by cell; their numbers are rough and mostly too pessimistic at 96 cells. `python scripts/steady_ring.py run --cells 64`

- **Our ripple test was wrong until 2 January**: it left out that the spin piles the plasma up outside differently on each surface. Corrected, spin alone calms most layers of `RING` too, as long as the density falls more slowly outwards than the pressure; with an even temperature it drives ripples. `RING` itself is no longer clean: 0.03 to 0.07 at depths of 0.13 to 0.17, calm elsewhere. The sentences on ripples here and above are from before.
- **It takes both, spin and a faster core.** At 39 % pressure (spin 0.6 at the edge to 0.9 inside, pitch 0.63 to 0.96) the finest ripples die out in every layer. With the spin alone they grow at 0.16, with the slope alone
  at 0.17, with a slower core at 0.31. Ripples finer than the grid matter because a plant is several hundred ion orbits across.
- **Ripples need little spin, large deformations need more.** 0 to 0.4 rising from the edge calms nearly every layer.
- **The height of the can is right.** At 0.77 and 1.15 times the height tilt and oval grow at 0.15 to 0.29.
- **A pitch above 0.6 everywhere** removes the layer at 1/2 where an oval lives. A ring turns oval at 1/2, triangular at 2/3, square at 3/4.
- **Spinning like a solid body** (0.6, held 48 %) is calm for 220 times on 64 cells with two controllers, but its inner third ripples, so not in a plant.
- **Controllers of a deformation fail by pushing at the wrong moment.** The waves turn at 0.77 per time and crest, and an error of 0.1 was enough. No controller has held the triangle at 96 cells: 2.6 % of it would take 7 to 15 % of the field at the
  wall. In a plant the oval turns at about 600 kHz, so the coils would sit inside the metal wall. `RING` needs none.
- **Known elsewhere:** sheared rotation stops tilt and oval in a spheromak experiment and its simulation
  ([2025](https://iopscience.iop.org/article/10.1088/1361-6587/ada1f9), which gives no pressure), and calms ripples in tokamaks
  ([OSTI 42829](https://www.osti.gov/biblio/42829) a). Rings without spin: over 10 % in theory with a dented can
  ([Shumlak and Jarboe 2000](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/73054025) a). SSPX was calmest with the pitch between 1/2 and 2/3
  ([OSTI 20783130](https://www.osti.gov/biblio/20783130) a). TAE's controller of 2025 holds position and length of a field-reversed ring, not tilt or oval
  ([paper](https://iopscience.iop.org/article/10.1088/1741-4326/ae213e)).

**The faster core may come for free if the edge is pushed.** In tokamaks turbulence carries momentum inwards. Without any push in the core the spin then
rises as d ln(spin) / dr = V / chi. From 0.65 to 1.05 over 0.8 of a small radius of 0.6 R needs R V / chi of about 1. Measured: 1 to 10 in compact
tokamaks at high pressure ([NSTX, MAST](https://w3.pppl.gov/~wgutten/talks/Guttenfelder_TTF_2016_2_short.pdf)), 1.4 + 1.2 R/L_n in
[JET](https://orbit.dtu.dk/en/publications/parametric-dependences-of-momentum-pinch-and-prandtl-number-in-je/) a. Against it: theory finds almost no such flow at
high pressure in a compact ring, and in C-2W, the only pushed ring without a coil in its middle, the core turns like a solid body
([Gota 2019](https://sun.ps.uci.edu/zlin/bib/gota19.pdf)).

**Price** of a deuterium-only plant at 40 %. A D-T steam plant costs 78 dollars per MWh. The spin takes 2 x motion / heat x (heat stays / momentum stays)
of the heating power, at 0.2 dollars per W as for a voltage at the edge; beams cost ten times that. At 0.45 no electricity is left.

| Momentum stays, compared with heat | as long (large tokamaks) | twice as long | five times as long | no spin needed |
| --- | --- | --- | --- | --- |
| Spin 0.6 to 0.9, motion 22 % of the heat | about 200 | about 65 | 49 | 43 |
| The ring before `RING`, motion 33 % (interpolated) | impossible | about 100 | about 52 | 43 |
| `RING`, spin 0.15 to 1.0, motion 38 % | impossible | 158, only 775 MW net | 55 | 43 |

Compact tokamaks reach more than five times as long: 170 against 30 ms in [NSTX](https://nstx.pppl.gov/nstxhome/DragNDrop/Publications_Presentations/Publications/2008%20Papers/Solomon_PRL.pdf).
Whether a ring in a can does is not known.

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
