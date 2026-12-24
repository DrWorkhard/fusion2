# Ideas

**The bar:** an idea must overturn a basic assumption of today's power plants or improve a decisive quantity (cost, size,
time to build) by about a factor of 3, on paper, before anything is simulated. A somewhat better stellarator is not enough.

One row per idea, best first. "Killer" is the cheapest fact that would end it. An idea that dies moves to the last table
with one line on why, so that nobody tries it again. "a" after an arXiv number: only the abstract was read.

## Alive
| Idea | Why it could matter | Killer | Already done elsewhere? | State |
| --- | --- | --- | --- | --- |
| Plant that burns only deuterium and has no steam cycle: D-D breeds helium-3, which burns with deuterium; the charged products give electricity directly | On paper 35 instead of 78 dollars per MWh at beta 40 % and 29 at 80 %. No lithium, no breeding blanket, 9 % of the energy in neutrons | No steady cage is known that holds 8 MPa at beta 40 % or more for 6 s, about 50 times the triple product of D-T ignition. With a poor, expensive converter, more ash and full buildings the gain is zero | Yes: helium-catalysed D-D (levitated dipole), pulsed at Helion. Open is a steady cage without a coil inside the plasma | The bare field-reversed configuration and the levitated dipole failed our check, see below. The one cage left is the plasma on a stake, next row. Tritium: 80 kg a year to store or burn |
| Rope coils: coils shaped so that they carry their load in pure tension, like the main cables of a suspension bridge | No machined bent structure; the force pulls the coil into its shape, so errors shrink by themselves | No good plasma fits such coils | None found | Weak with 8 coils (69 % of the load left in the best case). Open with 28 or more |
| Learn while building: reshape the coils not yet built so that they cancel the measured errors of the finished ones | Costs only computation | The last coils cannot reach the errors of the first | Only realignment and currents found | Untested |
| Polarised fuel that sends the alphas along the field | Fewer trapped alphas, so looser demands on the shape | Polarisation is lost before the fuel burns | For tokamaks (2607.25313 a, 2406.05970 a), not found for stellarators | Untested |
| Low power, long life, few parts | The wall outlives the plant (2605.04190 a) | Cost per kWh | The principle, yes | `hot8` with 300 MW would load its wall lightly; economics unchecked |

## Known elsewhere, useful as ingredients
Mirrors linked by stellarator corners (2610.33529 a, 2610.06085 a); gold made from mercury in the blanket as extra income
(2507.13461, 2604.02590 a), see the last table; small
stellarators as neutron sources for isotopes (Eos by Thea Energy); irregular fields that localise turbulence (2604.08321); coils further out (2611.20601 a) and reversed
toroidal coils (2610.14396 a); coils and supports optimised together (2607.05749 a).
Machines whose coils are all the same part: 22,560 coil sets in Zenodo 25127497 have one coil shape (the mirrored coil is
the same part turned over). Best with a strong twist: `QUASR_0802433`, 6 coils, twist 0.9, 3.1 m from the plasma at 1.7 m
minor radius, symmetry error 3 %, probably too high as it stands. Simple to make, but it saves only part of the coil cost.

## Dead
| Idea | Why |
| --- | --- |
| Vary the currents in time so that errors average out | No gain over the best constant setting |
| Necklace: 8 to 12 identical round coils on a twisted chain | With twist the effective ripple stays at 12 to 25 %, about 20 times too high; without twist it is a bumpy torus |
| Aim the realignment at the alpha orbits instead of the field | No better than matching the field |
| Few-coil quasi-isodynamic, where the ripple of 10 to 12 shaped coils is the mirror this type needs | Effective ripple 5 to 10 % after a short search, needed about 1 % |
| Few-coil quasi-helical, optimised hot (16 coils) | Works better than `hot8`, but below the bar: a better stellarator, not a new kind of power plant. See the log |
| Switch turbulence off: keep the temperature flat and let only the density fall off, in a maximum-J stellarator | On paper about 6 times cheaper for a first burning machine, if confinement triples. But the flat temperature is not what helps: no consistent gain over a temperature gradient of the same size. The shape helps, and that is known. See the log |
| Many small plants from a factory instead of few large ones | In our cost model 300 MW plants stay 1.25 to 1.6 times dearer per kWh than 1 GW plants for the same fleet, even if costs fall 25 % with every doubling of the units built; with 15 % it is 1.6 to 2.0 |
| First burning machine as a cheap stellarator | A tokamak of SPARC's size costs a fifth in the same model |
| First burning machine with a very tall plasma (height 3.5 to 5 times the width) inside a thick, cold copper shell that holds it for a few seconds | Designed by General Atomics in 1985 (Ohkawa, US4734246; "ETI", OSTI 6171452 a). Stable in our ideal calculation, but the promised factor of 6 to 30 comes from stretching the tokamak heat-loss law; extra height does not keep the heat longer. See KNOWLEDGE.md |
| Small consumable core: copper coils right at the plasma, breeding blanket outside ("transposed stellarator", 2505.23485) | Steady at 1 GW the coils eat about 1 GW; 89 to 129 dollars per MWh against 78. Pulsed operation not calculated |
| Tritium-poor pellets that stop their own neutrons, with an MHD generator and a cheap pulser | Proposed by Logan in 2007 with an ion beam. With us 60 dollars per MWh, 36 if everything goes well: 1.3 to 2.1 times cheaper. See KNOWLEDGE.md |
| Muon-catalysed fusion | 150 fusions per muon measured, 500 to 600 hoped for (2605.26432); at 5 GeV per muon and 40 % efficiency electricity needs 700 just to break even, and the steam plant stays |
| Beam on an electron-free target (2601.09458) | Bare ions repel each other: at 10 T at most 1.3e17 per m3, about 10 W of fusion per m3 |
| Fusion plant that sells helium-3 | 1.9 times the income of electricity per neutron, but a single 1 GW plant would make over four times the world supply and break the price |
| Deuterium-only plant in a reversed-field pinch or spheromak | Radiation eats the gain below beta 20 % |
| Deuterium-only plant in a field-reversed plasma | 26 dollars per MWh only if a plasma about ten times beyond the known tilt limit is stable by itself. With beams that carry a quarter to half of the current, as in today's machine, 41 to 55 against 78. A needle shape avoids the tilt but probably brings the turbulence back. Its own fast fusion products did not stop the tilt in our 3D simulation. Only a large experiment can settle it, and TAE works on that. Comes back if a large one is shown stable with a tenth of the current or less in beams. Numbers in KNOWLEDGE.md |
| Plasma on a stake: deuterium-only field-reversed plasma with a flat core around a post that carries about 80 to 100 MA | Plan B at most: 32 to 39 dollars per MWh if everything goes well, 60 to 76 with middling assumptions, against 78. Ideal theory finds a narrow stable window, but in 3D a slow n = 1 bulge grows in the core whatever the post field, resistivity or noise. A disruption (5 GJ) would destroy the machine. Pieces known: TS-3 in Tokyo, 2208.05435, OSTI 6985189 a. See KNOWLEDGE.md |
| Post-free ring plasma found by machine: any mix of field-reversed plasma and spheromak, free profiles and vessel shape, wall at 1.3 radii | About 1,500 shapes tried. Those that pass both the large (n = 0 to 3, 5) and the fine ballooning test hold a pressure of at most 8 % of the coil field's. Deuterium-only then costs about 130 dollars per MWh; even at 120 % it would be 31. A search, not a proof. See KNOWLEDGE.md |
| Gold plant in an old coal plant: ordinary D-T machine that takes over turbine and buildings and makes gold from mercury in its blanket | Looked like 19 dollars per MWh against 78. But the mercury in the machine holds so much volatile, radioactive Hg-197 that a light building near a town is out: 35 to 47 with a fission-grade building. Each part is known (Type One Energy, Marathon Fusion). See KNOWLEDGE.md |
| D-T blanket that glows onto thermophotovoltaic cells instead of boiling water | Cells at 0.3 dollars per watt and 40 %: 1.3 times cheaper, 1.5 with half the buildings, 1.2 if the hot blanket costs twice as much. Three times only together with every other improvement we could think of, all guesses. Whether others proposed it: not checked |
| Plasma spun so fast that centrifugal force plugs its ends (centrifugal mirror), deuterium-only | Four times the sound speed means 960 keV of motion per ion and about 115 MV across the plasma, and the rotation presses 16 times harder on the field than the heat does. With D-T 6 MV, but then the steam plant stays |
| Many thin pinches side by side instead of one thick one | Each still needs about 40 ion orbits across. See KNOWLEDGE.md |
| Pulsed deuterium-only Z-pinch without coils, held straight by its own flow, energy returned directly as electricity | 18 to 20 dollars per MWh if everything goes well, 32 to 39 with fair assumptions, 155 with middling ones. Needs about 40,000 times the pressure Zap Energy has shown, several times more ion orbits across than any calm pinch so far, and a pulser that fires billions of times. Pure-deuterium pinches: Winterberg (0812.0394 title only). See KNOWLEDGE.md |
| Stabilise a large field-reversed plasma with stellarator-like 3D coils | To first order a weak 3D field makes one of the two tilt directions worse. Strong shaping leaves the kink around the null line untouched |
| Compact levitated dipole: outer coils make a field null at the edge so that the vessel can shrink | Looked 2 times cheaper with the empty field. With plasma pressure the gain is gone: 100 dollars per MWh with the null, 79 without. See KNOWLEDGE.md |
| Proton-boron in a steady hot plasma | Whatever the cage, fusion yields only 0.8 to 1.2 times what is lost as X-rays (electrons at 40 % of the ion temperature, rate of Nevins and Swain, up to 30 % higher). At best it needs over ten times the density times time of deuterium |
| Deuterium-only tandem mirror, or a simple mirror that recycles its losses | 1 km long and 300 dollars per MWh; recycling would need a 93 to 98 % round trip |
| Dipole cage held by a ring beam of fast protons instead of a metal ring | The beam needs a core at 1 % of the plasma density. Without a metal surface nothing removes the inflowing plasma; pumping it out costs over 1 GW at the usual losses. Ring beams in FIREX lasted six turns |
| Pulsed D-T shots inside a full lithium blanket that turns into hot gas and drives an MHD generator, no steam. Vaporising blankets are Velikhov's and Logan's idea (Fusion Technology 21, 1992, title only); new would be today's cheap pulsed-power drivers, 6 dollars per joule (2504.10680) | 84 dollars per MWh with middling assumptions, 46 if everything goes well, 276 if not. Enough blanket to stop the neutrons means shots of about 16 GJ, one every 7 s, each worth only 110 dollars of electricity |
| Deuterium-only corkscrew stellarator at beta 20 to 40 % | Heat loss decides, not pressure: 53 dollars per MWh with losses three times below normal. The pressure itself would need a plasma far beyond the first ballooning limit. See KNOWLEDGE.md |
| Plant built in a shipyard and sunk to the sea bed: water as shield, containment and heat sink, worn core swapped in port | About 1.4 times cheaper at 1 GW (buildings to 30 %, indirect costs from 60 to 25 % on top, as for gas plants); 2.8 only if turbine, coils and blanket halve as well, which the sea does not bring. For fission, DCNS put its own submerged Flexblue at 100 euros per MWh against 90 for a large land plant |
| Deuterium-only racetrack: two straight high-beta tubes joined by slim high-field corners | The corners need 30 T or more. 62 to 73 dollars per MWh at best, over 100 with realistic heat losses |
| Pulsed deuterium-only plasma that returns its energy to the coils (Helion's cycle without helium-3 from outside) | Needs pulses of 0.1 s or more and losses 100 to thousands of times below gyro-Bohm |
| Hold the pressure with a steel wall and use a weak field only as heat insulation | The field is needed for the insulation as much as for the pressure: at 1 T losses would have to be about 70 times below gyro-Bohm (estimate) |
| Sell very hot heat instead of electricity: neutrons heat the inside of a block beyond its walls | 28 to 54 dollars per MWh of heat at 2.7 GW, two to four times that at 1 GW. Proposed before (Brookhaven in the 1970s; 2504.11072). A business case, not a new reactor |
| Steady D-T with a gas turbine instead of steam, or inside an old power plant | Gas turbine alone 1.25 times cheaper, but dearer than steam if the hot blanket costs twice as much and its wall lasts half as long. Old plant plus cheaper coils, buildings and construction: 2.6. Below the bar, and firms already plan it |
