# Experiment log

Our own simulations, as far as later work depends on them. Newest first, one entry per question, updated in place when the
answer changes. What was discarded is in the git history.
A simulated plasma counts as stable only if it holds on two grids for twice the time that matters.

## Would `RING` make a power plant? Not as drawn (2026-12-30)
Six reviews by reading and small estimates, for a D-T plant of 400 to 2,500 MW fusion with 2.5 to 3 T at the wall. Only the pressures and the price of the spin were calculated twice.

| Point | Verdict | Number |
| --- | --- | --- |
| Hot edge | kills it as drawn | 14 % of the highest pressure is about 0.5 MPa; on open field lines it would lose tens of GW against about 80 MW of alpha heat. It has to fall inside the closed surfaces |
| Current | no steady drive | Without a post pressure and any push around the axis cannot make the toroidal field: 87 % of the current along the field must be driven. Waves or beams need 430 to 1,200 MW, the resistive minimum is 4 to 7 MW. Undriven, a ring of 7 m at 25 keV stays calm in 2D for 30 to 40 s (soft limit), so only pulses are left: 200,000 to 800,000 a year |
| Copper shell | kills it in front of the blanket | 6 cm from the plasma: about 50 dpa a year, and each cm costs 0.13 of the tritium bred. Liquid lithium behind a thin wall might replace it, unchecked |
| Spin | payable only from the edge | Momentum stays 1 to 1.5 times as long as heat in most tokamaks, over 5 in NSTX. A push spread through the plasma or beams cost too much; a voltage at the edge 2 to 8 % of the output, if momentum flows inwards by itself, more strongly (R V / chi of 4.6) than theory gives |
| Heat | far extrapolation | 1.5 times the ITER scaling, half of the NSTX one. The shear should stop ion turbulence, not the electron kind |
| Alphas | fine | 0.6 % lost |
| Start | possible in 2D | Without spin a ring is unstable somewhere between 6.5 and 18 %; half the spin carries 15 % calmly. Spin first, then heat |
| End of a ring | serious | 240 MJ, enough to melt tungsten if it comes within 0.1 ms |

**38 % is the flattering number.** The same state gives 29 % for the plain mean pressure over the strongest field pressure at the wall, and 23 % for the mean pressure over the mean field pressure, which is closest to
the beta others publish. In 3D the controllers replace 2.3 % of the spin per Alfven time but only 0.2 % of the heat: friction on the grid or outflow, not known which.

## How cold can the edge of a ring be while it stays calm? 14 %, on two fine grids so far (2026-12-29)
Field lines just outside the ring end on the metal, so a plant needs nearly no pressure at the edge. `hamming/ring_search.py` finds the large deformations with 1 to 5 and 8 crests
around the axis at any speed, and the ripples in 14 layers. Then it changes all numbers of the ring together by linear programming towards a colder edge and more pressure.
Units as in the next entry. 3D runs unless noted: 96 cells, kick of 2 %, no controller of tilt or oval; heat, fuel, spin and pitch are held. The edge pressure is given over the highest one.

| Ring | Edge | Coil | Motion / heat | In 3D |
| --- | --- | --- | --- | --- |
| Hot edge, even spin | 80 % | 36 % | 0.27 | looks calm for 120 times, but in 2D an oval grows at 0.08 |
| Hot edge, cooled | 40 % | 42 % | 0.24 | an oval grows from time 45 on at 0.05; ripples at 0.7 in the outermost tenth, too thin for the grid |
| Edge spins faster than core | 10 % | 54 % | | tilts at 0.35, over after 20 times |
| Spin rises inwards | 17 % | 45 % | 0.32 | tilts by 50 % until time 41 |
| The same, with a metal shell | 14 % | 40 % | 0.28 | calm until time 61, then tilts at 0.09 to 16 % at time 96; on 64 cells calm for 95 times |
| No layer with pitch 1 | 27 % | 43 % | 0.25 | 120 times: tilt below 0.9 %; from time 95 on an oval grows at 0.05 to 0.36 % |
| Calm in 2D also with a good conductor | 18 % | 42 % | 0.23 | 120 times: tilt grows at 0.02 to 2.6 %, the rest below 0.3 % |
| The same, drawn with a slow and thin edge | 17 % | 44 % | 0.22 | calm for 120 times, then oval and triangle grow at 0.05 and 0.035; tips over at time 240 |
| One temperature on every surface | 14 % | 41 % | 0.32 | calm for 300 times: tilt wavers between 0.4 and 2.1 %, oval and triangle below 0.8 %, pressure steady |
| With a price on motion | 16 % | 43 % | 0.20 | 139 times with a tilt of 0.3 to 0.5 %, but in a sharper scheme it reels: from time 120 on the tilt comes and goes between 3 and 14 %. The pressure stays at 41 to 45 % until 204 |
| The calmest in 2D | 15 % | 40 % | 0.33 | in the sharper scheme (64 cells) calm for 200 times: tilt and triangle about 1 %, an oval that peaks at 4.5 % and sinks to 2.5 %. Then the tilt grows in waves to 41 % at time 285, the pressure sinks to 33 % |
| The same after a search with uneven spin, and without the stream that the grid makes | 15 % | 40 % | 0.35 | in the sharper scheme (64 cells) calm for 300 times: tilt below 0.7 %, oval below 0.45 %, triangle below 0.16 %, pressure 39.4 to 39.7 %. **Not on finer grids:** on 96 cells the triangle grows at 0.04 from 0.10 % at time 34 to 0.31 % at 81, tilt and oval stay below 0.3 % |
| **`RING`**: searched with a reserve | 14 % | 38 % | 0.41 | in the sharper scheme on 96 cells calm for 164 times: from time 40 on tilt 0.08 to 0.29 %, oval 0.06 to 0.10 %, triangle 0.05 to 0.10 %, none with a trend, pressure 38.4 %. Carried on with 128 cells from time 79 to 94, without a new kick: tilt 0.15 %, oval 0.07 %, triangle from 0.08 to 0.12 % |

What makes the difference, in the order it was found:
- **Start from a cold edge and let the pressure rise steadily inwards.** Hot rings are calm because their pressure is flat inside and falls in one step at the edge, where nothing checks it.
- **A spin that rises steadily inwards tears short waves apart.** Without spin 4 to 11 % coil are nearly free of ripples, with it 40 %, although most layers would ripple at 0.3 to 0.9 if
  they did not slide past each other. With 4 to 12 crests nothing grows faster than 0.02 in the fourth and fifth ring's family (56 cells).
- **A metal shell that follows the field outside the ring stops most of the tilt** (`SHELL`: 0.03 radii away at half height, up to 0.1 at the ends, open along the axis for the exhaust).
  In a plain can the ring tilts as a whole, at 0.09 to 0.26, the faster the worse the gas around it conducts. With the shell it is 0.02 to 0.05, whatever is in the gap. At a third
  of that distance it does harm.
- **No layer where every field line closes after one turn (pitch 1).** The rest of the tilt turns with that layer: 0.31 in 3D, 0.29 to 0.34 in 2D, where the layer spins at 0.3. Changes of
  height, gap, pressure or spin leave it at 0.03 to 0.06. A dense mantle around a thin core would stop it too, but density evens out inwards, so it is not allowed.
- **The waves inside are ideal: a better conductor speeds them up.** At a third of the resistance and viscosity 0.04 becomes 0.10. Rings found with a resistance of 5e-5 were calm
  only thanks to it. The search now uses 5e-6 and a viscosity of 1e-5 on 64 cells. A plant conducts better still.
- **Draw the edge as it will be.** It rubs on the exhaust: spin falls to -0.15 and density to a half. Drawn otherwise, a tilt wakes at 0.02 in 3D, and in 2D as soon as the settled
  profiles are put in. Putting single settled profiles into the drawn ring shows which one does it.
- **One temperature on every surface.** Without heat flow along the field the plasma of the 3D runs piled up at the top and bottom of the ring, nearly three times as dense and three
  times as cold as at the outside. A real one cannot: electrons even out the temperature of a surface at once. With the fields of such a run put into 2D the pile feeds the oval and the
  triangle that tip the ring over: 0.07 and 0.08, and 0.03 with even density. 3D now evens out the temperature of each surface (its round part), and rings are drawn with the density that
  follows, 1.7 times as high at the outside as near the axis. Settled and drawn ring then agree. All rings of the table but the last three were made without this.
- **The ring with one temperature on every surface holds its field lines.** At time 246 on 96 cells, followed for 1200 radii, none escapes from depth 0.3 inwards, and a sixth from 0.2. In a ring with 2 % tilt and oval half of
  them escaped from 0.3. The simulation has no loss of heat along the lines, so that its pressure does not show a leak.
- **Calm costs motion.** Rings that may grow at 0.02 in 2D need motion of only 0.19 of the heat, and our own 3D program finds them calm. The sharper scheme does not. The oval dies out only from 0.26 on.
- **A better conductor does not wake it.** With viscosity and resistance down to a fifth and a quarter, on 88 cells, the tilt of the same ring grows at 0.03, triangle 0.03,
  5 crests 0.04, 6 crests 0.055, the oval not at all. Earlier rings had waves that went from 0.04 to 0.10 with a third.
- **A second 3D program agrees.** Athena++ of Princeton (version 24.0, Zenodo 11660592), given the same start, shell and controllers, holds that ring at 41 % (64 cells,
  calm for 240 times, tilt at most 1.1 %). It solves the same equations with the same kind of scheme, so it rules out mistakes in the program, not in the physics.
- **The parabolic scheme (PPM) of Athena++ cannot judge the ring.** It switches between formulas at the steps of the metal wall, which turns rounding errors into motion of 1 % within a single time
  step, without any push. The ring with motion 0.20 holds 43 % in it for 120 times but wobbles by up to 5 %. We replaced it by a fifth-order scheme without switches (WENO-Z, `scripts/athena/ring.cpp`; run it with `design_ring.py follow --athena`). Noise near the
  axis remains, but it grows equally fast for every number of crests, as noise of the grid does and no real wave.
- **An oval that grows slowly in 2D is real.** With 0.011 on 56 cells (0.025 with a better conductor on 72) the ring with motion 0.20 is quiet in the fifth-order scheme until time 40. Then the oval
  grows at 0.05 to 4 %, wakes a triangle and that the tilt. Our own scheme damps the oval. So the search asks for decay.
- **What fed the last oval was made by our grid and our controllers, not by the ring.** It sits deep in the core and turns with it, at 1.25 to 1.3 in 2D and 3D. In the order found:
  - The spin controller pushed the centre 3 to 5 % too fast. Mended, the calmest ring in 2D has an oval of 2.3 % instead of 4.5 % at time 131.
  - The steps of the grid leave the spin uneven by about 0.005 within a surface. Put into 2D (72 cells, good conductor) this lets the oval grow at 0.02. On 96 cells it grows too, at 0.03, and wakes a triangle, which
    does not grow alone. Two rounds of search with that unevenness put in gave the ring before `RING`, whose oval dies out at 0.015 in 2D for the same pressure.
  - In 3D it still grew, at 0.019. Heat and fuel were added in proportion to the local pressure and so fed the deformation: 0.015 with round heating.
  - The grid stirs a round stream in the (r, z) plane, up to 0.02 near the edge and two to three times weaker on 96 cells. A plant has next to none. With the stream slowed, the oval stops growing (0.004). `DesignedRing` now
    slows it and smooths the spin. A push of 0.02 along the axis without that brake shows that it hides nothing: the ring swings about its place by at most 0.005 after the first time and stays there (16 times).
- **The triangle of the ring before `RING` is real, and 64 cells hide it.** It grows as fast from 0.2 % as from 0.5 %, without controllers, without tilt and oval, and without the square that the grid stamps on the ring, so it is a wave of
  the ring itself. A third of the ring in round coordinates (Athena++ with a cylindrical grid, no steps at the wall, the round part held as it settled) shows it too: up by a quarter to a third within the first three times, whatever the
  grid, and then on at 0.02 to 0.03. The 0.07 seen after a change to 128 cells was that first rise. The 2D matrix, started with the same wave, follows it closely for eight times and then gives 0.02, but its slowest
  modes say only 0.01. So growth in 2D has to be clearly below zero, on the settled profiles, before a ring counts as calm.
- **The triangle sits where the field nearly closes on itself.** In the core of that ring the pitch is flat at 0.76 to 0.80, close to 3/4 and 4/5, where lines close after three and four turns. Triangle and square live there. Other flat
  cores are worse: rings drawn with 0.71 and 0.62 have no ripples at 56 % coil and half the motion, but triangle and oval grow at 0.3 to 0.4 in 2D. With 0.86 the search led back to 0.8.
- **A search with a reserve removes it.** On the settled profiles with a viscosity of 1e-5 and a resistance of 5e-6 (64 cells) every wave was asked to die out at 0.045. One round gave `RING`: triangle and square of the core at -0.03 and
  -0.05 instead of 0.02, for 1.5 % less pressure and a sixth more motion. New is mostly a pitch of 0.65 to 0.69 in the innermost sixth. Slow waves of the edge remain, a triangle at 0.02, turning at 0.17 per crest. In 3D what is left
  of the triangle sits there too, at the same size from time 0 to 94, and the core keeps still (speed of 3 to 5 parts in 10,000 on both grids).
- **Too little motion wakes the triangle again, and the search did not see it.** Asked for less motion, the search came to 25 % of the heat at the same pressure, with every core wave dying out in 2D. On 96 cells in 3D that ring held 39 % at a
  motion of 27 %, but from time 24 on a triangle grew in its core at 0.1, to 1.3 % at time 39. A third of the ring in round coordinates grew it at 0.06 to 0.08 on two grids. The viscosity and resistance of the search had hidden it:
  with 1e-6 for both and 80 cells, 2D gives 0.04 to 0.06 at the same turning. In `RING` that triangle
  dies out at 0.02 and the slowest one neither grows nor decays (0.00). The search now asks for calm with both.
- **On 96 cells all five rings with less motion near `RING` grow the same triangle; three of them really do.** It sits at a depth of 0.7 to 0.9 and turns with the plasma there, at 0.6 per crest. Pressure is 38 to 39 % in all; the search had called each calm.

  | Motion in 3D | Triangle on 96 cells | 2D on the settled profiles, core triangle, 88 cells, fourth-order slopes |
  | --- | --- | --- |
  | 40 % (`RING`) | calm for 164 times | -0.05 |
  | 35 % | 0.07 from time 44 on, also with time steps of less than half | -0.01 |
  | 34 % | grows at 0.035, seen only from time 60 on | 0.07 |
  | 29 % | 0.09 from time 26 on | 0.00 |
  | 27 % | 0.1 from time 24 on | 0.08 |
  | 24 % | 0.12 from time 24 on | 0.08 |

- **Three things had hidden it in 2D.** One or two percent of the core pressure decide, and the search had added the unevenness of another kind of ring. `GRAIN`, meant for waves a few cells long, held the triangle back; it now
  goes with the third power of the Laplacian. And 64 cells are too few: at 88 the rings with 27 and 34 % grow in 2D as well.
- **With 29 and 35 % motion most of the growth in 3D is an error of the grid.** A second code, written apart (spectral elements across the surfaces, waves the short way), gives the core triangle -0.01 or lower in `RING`, 0.00 and 0.01 with 35
  and 29 %, and 0.07 to 0.10 with 34, 27 and 24 %, like the 2D matrix. A third of the ring in Athena++ in round coordinates, with the balanced round part held still:

  | Cells to the wall | 29 % | 35 % | 24 % |
  | --- | --- | --- | --- |
  | 48 (as in 3D with 96) | 0.053 | 0.046 | 0.11 |
  | 64 (as in 3D with 128) | 0.040 | 0.034 | not run |
  | 96 | about 0 | -0.03 | 0.06 |

  So a check with 128 cells cannot see the error. These two rings sit on the limit without reserve: 2 to 3 % more core pressure and the first grows at 0.03 to 0.05. No full 3D run with 192 cells was made.
  All these rings are so sensitive that a change of the equations by about a thousandth makes the wave grow at 0.06. A round part averaged with radii that are off by a fraction of a cell halves the growth.
- **It belongs to a pitch of 2/3.** On the surfaces at 0.65 to 0.85 two crests the short way carry 63 to 89 % of it, in 2D and in 3D. Moving the core pitch of the ring with 24 % away from 2/3, up or down, takes 0.08 to about 0 in 2D.
  Mean square of 3 x pitch - 2 between 0.6 and 0.95, root: `RING` 0.27, the others 0.10 to 0.21. A first sieve, no proof: an older ring passed it and grew a triangle.
  More pressure there drives it, more spin calms it, shear of the spin hardly matters, more resistance calms it. A lower pressure in the core does not calm it and costs 7 to 50 % of the pressure held.
- **A core pitch of 0.80 to 0.85 removes the triangle but not the oval.** 36.6 % at a motion of 28 %, triangle at 0.13 % for 76 times. The oval grows at 0.04 from time 41 on, on 96 and on 128 cells, where the pitch is flat at 0.81 to 0.83.
  Half a ring in round coordinates with the round part held gives only 0.007 at the fineness of 128: that test is too kind. A resistance of 5e-5 in 2D hides the oval as well.
- **A dip in the pitch does part of what the spin does.** Pitch 0.83 at the edge, 0.57 at a depth of 0.35, 0.82 or more in the core. Without any spin at 34 % pressure and 18 % edge, tilt 0, oval 0.01, waves with 3 to 8 crests 0.04 to 0.07
  instead of 0.45 for `RING` without spin. The wave with 4 crests sits in the core (depth 0.72, pitch 3/4), 3 and 5 crests at the edge (depth 0.02 to 0.1). In 3D on the square grid 4 crests cannot be seen: the grid itself reads as 4 %.
- **Spin only in the rim fails.** 38.7 % at a motion of 3 %, but the tilt climbs from 0.8 to 5.9 % by time 69 (96 cells). With 6 % edge pressure: 31 %, tilt 7 %. The spin itself drives this tilt, where it falls to zero at the wall:
  in 2D 0.033 with edge spin 0.25, 0.016 with 0.05, exactly 0 without; resistance, viscosity, edge pressure and edge pitch hardly matter. That is not all: with the edge at rest and
  0.15 inside (motion 1 %) the tilt falls to 0.2 % by time 29 in 3D, then climbs to 1.2 % by 50. The core grows waves with 3 and 4 crests at 0.06 and 0.06 to 0.14.
- **Follow the field lines, small waves are not enough.** The dip ring without spin at 34 % on 96 square cells: by time 36 every wave stands (tilt 0.7 to 1.4 %, the rest below 0.5 %), the pressure falls only from 38.9 to 37.9 %. Yet its
  surfaces are gone. 12 lines from each depth, followed for 60 radii:

  | Ring in 3D | Lines lost from depth 0.2 to 0.7 | They wander in depth by |
  | --- | --- | --- |
  | `RING`, 128 cells, 170 times after the kick | none | 0.01 to 0.04 |
  | motion 35 %, 56 times | none | 0.03 to 0.07 |
  | motion 28 %, 76 times | none | 0.05 to 0.11 |
  | spinning rim, motion 3 %, 69 times | none | 0.14 to 0.37 |
  | edge at rest, some spin inside, motion 1 %, 34 times | none | 0.14 to 0.32 |
  | edge nearly at rest, moderate spin in the core (below), motion 18 %, 70 times | none | 0.05 to 0.06 |
  | no spin, 34 %, 36 times | 42 to 75 % | 0.42 to 0.63 |
  | no spin, 20 %, 26 times | 8 to 33 % | not noted |

- **A ring at rest feels the square grid as a fixed error field.** The one at 20 % (edge 7 %) fails on 96 square cells, square 3.5 % and tilt 4 % by time 26. On a round grid (Athena++, full circle, 48 cells to the wall, 64 around) its core waves
  with 1 to 8 crests stay below 0.7 % for 36 times and hardly any line leaves. Not equal yet: weaker kick, 64 cells around may damp 4 to 8 crests, no controllers. So no verdict on rings without spin from square grids.
- **Without spin growth rises smoothly with pressure, there is no sharp limit.** Edge at most 10 %, waves with 1 to 8 crests below a depth of 0.12, finest ripples included, own second code: held 11 % 0.018, 21 % 0.024, 28 % 0.040, 33 % 0.058, 36 % 0.087.
  At 28 % a ten times better conductor halves it. The 2D matrix, edge included, gives at most 0.013 at 21 % and 0.032 at 28 %. Pitch 0.95 near the edge, 0.61 in the dip, 1.09 on the axis.
- **Edge nearly at rest and moderate spin in the core: the first ring with clearly less spin that passes on 96 cells.** Spin 0.06 at the edge, 0.16 at a depth of 0.2, 0.36 at 0.47, 0.47 inside; pitch 0.86, 0.57 in the dip, 0.93 in the core.
  34.1 % at a motion of 18 % and about half the friction of `RING` (11 to 19, or 13 to 28 with the fall at the wall). For 70 times after a kick of 2 %: tilt 0.5 to 1.1 %, oval 0.2, triangle 0.2 to 0.4, all falling again.
  At time 70 no line leaves from depth 0.2 inwards, they wander by 0.02 to 0.06. Its edge is too warm (27 %): with 17 % the finest ripples grow at up to 0.2 between depths 0.09 and 0.2.
- **The finest ripples were never checked deeper than 0.75.** A ring without spin at 25 % with a peaked core passed everywhere else and grew at 0.2 there, seen as waves with 8 and 10 crests that grow faster on finer grids. The search now
  looks down to 0.91. `RING` passes.
- **Friction sets the price of spin, not motion.** Density times r^2 times the squared slope of the spin, over the heat, with the fall to zero at the wall: `RING` 28, spinning rim 24 (14 after a search), one body at 0.3 13.
  So 13 times less motion saves half of the drive at best.
- **A new wave first grows for three to five times, by a third to a half, whatever becomes of it.** Only what comes after counts, in 2D and in 3D.
- **The drift of the ions against the field does not calm that triangle at plant size:** 0.015 instead of 0.017 in 2D with 150 ion skin depths.
- **It lives by the shell.** When the shell in Athena++ leaked field by mistake, the ring tipped over at 0.06 within 86 times. In 2D the slip through a resistive shell grows at about 100 times the
  resistance: 0.001 at 1e-5, 0.008 at 1e-4, 0.055 at 1e-3. Copper in a plant has 3e-9, which gives about a second, or some 50 ms if it is only 1 cm thick. Coils behind it can catch that.
- **Crests that hardly move past the wall grow in 2D whatever is changed**: a tilt at 0.04 to 0.05, others with up to 6 crests at up to 0.055 (spin, pressure, pitch, height, shell at twice the
  distance; at a third of it 0.18). In 3D they stop at 2 % in both programs or do not show, so the search allows them.

Also learnt:
- **The same pitch everywhere is bad:** at 0.65 to 0.75 waves with 2 and 3 crests grow at 0.13 to 0.24. So is a steep change: pitch 0.95 to 0.56 or 0.64 to 1.06 gives 30 to 33 % coil and
  0.2 to 0.5 with 3 to 8 crests.
- A better conductor slows the tilt: from 0.09 to 0.054 to 0.02 with a resistance of 2e-4, 5e-5 and 1e-5.
- **A ring that has settled in 3D is less calm than the one that was drawn.** Growth differs by up to 0.09.
- With a pitch below 1/2 an oval grows in the core.
- **Different drift of ions and electrons does not save a cold edge at plant size** (150 ion skin depths). It calms ripples with more than about 18 waves in an edge that spins like a
  solid body, but hardly in one that does not, and it slows 8 waves only from 0.28 to 0.24.

**Traps.** Each was found because a ring that looked calm failed.
- **Check every number of crests.** The matrix covered 1 to 3, the ripple theory only very many. In between, all cold rings grew at 0.1 to 0.5 with 5 to 8 crests. The ripple theory
  also takes for granted that the pitch changes over the wave; where it hardly does, it says "calm" and is wrong.
- A quiet 3D run alone proves nothing for a plant. The first ring of the table is the example.
- A tilt that does not turn, 0.03 to 0.06 in 2D for every ring, is a stream along the axis in the outermost layer. Settled rings have none, 3D shows none, and the search ignores it.
- The search had put a hollow into the pressure at a third of the depth. Heat flows outwards, so none can last. The pressure now has to rise inwards; it costs 1 % coil.
- A search finds every gap in its own checks. Look at a result that improves suddenly with a second, independent measure before going on.
- A slope of the spin calms a ripple only if it moves it along the line fast enough against the shear of the field. If not, take the worst place of the wave.
- Too much viscosity in 2D hides slow deformations that grow in 3D. Judge at 1e-4.
- A search near a few turning speeds misses modes. Cover all speeds from zero to the fastest spin times n.
- In a good conductor the matrix grows waves of its own, a few cells long, at up to 0.6 on 48 to 72 cells. A weak damping of such waves (`GRAIN`) removes them. Check that it leaves the
  wanted waves alone.
- The few cells around the axis cannot tell three crests from one. The "triangle" of older 3D runs, always 0.44 times the tilt, was the tilt.
- With 9 waves and more the 2D matrix grows modes of its own at 48 cells. Use the ripple theory there.
- A calm layer does not show how close it is to rippling, so that the search runs blindly into the limit. Check each also with a steeper fall of pressure.
- The profiles are smoothed. Read edge pressures from `edge_share`, not from the numbers of the ring.
- With a perfectly conducting plasma outside, resistance makes the ring tilt slowly. The plasma there is cold and conducts badly.
- The gap to the wall decides the pressure over the coil field: 0.005 radii more or less change it by a sixth. Draw the ring with given trapped flux; with given
  outer radius there are two solutions.
- A metal cell must keep its field exactly. Check that first in any 3D program: one zeroing in the wrong branch of the code made a calm ring tip over.
- Calm for 120 times is not calm for good, and a coarse grid can look better than it is: the ring that tips over at time 240 on 96 cells is still there at time 480 on 64.
- The 3D simulation heated cell by cell. In a spinning ring the pressure grows outwards along each surface; evening that out bent the profile and woke a triangle at 0.04. It now
  heats whole surfaces. A weak control of the spin winds up at the edge and overshoots next to it.
- Growth at the same turning per crest with 1, 2, 3 crests is one lump turning with a layer, here where the pitch is flat at 3/4. 4 crests had not been checked.
- A deformation can sleep far below zero and wake within one step of the search. It now remembers those.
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
| The ring before `RING`, motion 33 % (interpolated) | impossible | about 100 | about 52 | 43 |
| `RING`, spin 0.15 to 1.0, motion 38 % | impossible | 158, only 775 MW net | 55 | 43 |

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
