# Ideas

**The bar:** an idea must overturn a basic assumption of today's power plants or improve a decisive quantity (cost, size,
time to build) by about a factor of 3, on paper, before anything is simulated. A somewhat better stellarator is not enough.

One row per idea, best first. "Killer" is the cheapest fact that would end it. An idea that dies moves to the last table
with one line on why, so that nobody tries it again. "a" after an arXiv number: only the abstract was read.

## Alive
| Idea | Why it could matter | Killer | Already done elsewhere? | State |
| --- | --- | --- | --- | --- |
| Plant that burns only deuterium and has no steam cycle: D-D breeds helium-3, which burns with deuterium; the charged products give electricity directly | On paper 35 instead of 78 dollars per MWh at beta 40 % and 29 at 80 %. No lithium, no breeding blanket, 9 % of the energy in neutrons | No steady cage is known that holds 8 MPa at beta 40 % or more for 6 s, about 50 times the triple product of D-T ignition. With a poor, expensive converter, more ash and full buildings the gain is zero | Yes: helium-catalysed D-D (levitated dipole), pulsed at Helion. Open is a steady cage without a coil inside the plasma | The bare field-reversed configuration and the levitated dipole failed our check, see below. The one cage left is the plasma on a stake, next row. Tritium: 80 kg a year to store or burn |
| **Plasma on a stake:** a field-reversed plasma with flat core pressure around a post that carries about 80 MA, burning only deuterium | The first cage in our search that is not killed by theory and pays: 33 dollars per MWh at 1 GW against 78, with a plasma of 2.9 m radius and a 6.6 T outer field. The post adds a guide field that stops the ballooning modes and slows the tilt; it touches only the cold edge and can be cooled and held from both ends. It needs confinement of 1 to 2 times the tokamak scaling (H98) | Heat leaks out faster than H98 of 1 to 2 allows, for instance through slow resistive or kinetic modes; one disruption (5 GJ of heat) destroys the machine; the 22 T post does not survive behind 0.5 m of shield; the converter stays below 50 %. With middling assumptions everywhere 63 dollars, a gain of only 1.2 | Pieces, yes: TS-3 in Tokyo made such a plasma from a field-reversed one (beta 0.4 to 0.7, about 0.1 ms); beta-1 tokamaks are studied in theory (2208.05435); a D-He-3 spherical torus study with beta above 0.6 exists (OSTI 6985189 a). Not found: deuterium-only with this plasma | **Best lead so far.** Ideal modes (n = 1 to 8 and ballooning) and own current pass; but the stable window is narrow and the 3D run drifts out of it, see KNOWLEDGE.md. Next: check in 3D that a stronger post field holds it, price that, then turbulence and heat loss, then start-up |
| Rope coils: coils shaped so that they carry their load in pure tension, like the main cables of a suspension bridge | No machined bent structure; the force pulls the coil into its shape, so errors shrink by themselves | No good plasma fits such coils | None found | Weak with 8 coils (69 % of the load left in the best case). Open with 28 or more |
| Learn while building: reshape the coils not yet built so that they cancel the measured errors of the finished ones | Costs only computation | The last coils cannot reach the errors of the first | Only realignment and currents found | Untested |
| Polarised fuel that sends the alphas along the field | Fewer trapped alphas, so looser demands on the shape | Polarisation is lost before the fuel burns | For tokamaks (2607.25313 a, 2406.05970 a), not found for stellarators | Untested |
| Low power, long life, few parts | The wall outlives the plant (2605.04190 a) | Cost per kWh | The principle, yes | `hot8` with 300 MW would load its wall lightly; economics unchecked |

## Known elsewhere, useful as ingredients
Mirrors linked by stellarator corners (2610.33529 a, 2610.06085 a); gold made from mercury in the blanket as extra income
(2507.13461, 2604.02590 a), the only single lever we found that clears the bar, but Marathon Fusion works on it; small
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
| Small consumable core: copper coils right at the plasma, breeding blanket outside ("transposed stellarator", 2505.23485) | Steady at 1 GW the coils eat about 1 GW; 89 to 129 dollars per MWh against 78. Pulsed operation not calculated |
| Tritium-poor pellets that stop their own neutrons, with an MHD generator and a cheap pulser | Proposed by Logan in 2007 with an ion beam. With us 60 dollars per MWh, 36 if everything goes well: 1.3 to 2.1 times cheaper. See KNOWLEDGE.md |
| Muon-catalysed fusion | 150 fusions per muon measured, 500 to 600 hoped for (2605.26432); at 5 GeV per muon and 40 % efficiency electricity needs 700 just to break even, and the steam plant stays |
| Beam on an electron-free target (2601.09458) | Bare ions repel each other: at 10 T at most 1.3e17 per m3, about 10 W of fusion per m3 |
| Fusion plant that sells helium-3 | 1.9 times the income of electricity per neutron, but a single 1 GW plant would make over four times the world supply and break the price |
| Deuterium-only plant in a reversed-field pinch or spheromak | Radiation eats the gain below beta 20 % |
| Deuterium-only plant in a field-reversed plasma | 26 dollars per MWh only if a plasma about ten times beyond the known tilt limit is stable by itself. With beams that carry a quarter to half of the current, as in today's machine, 41 to 55 against 78. A needle shape avoids the tilt but probably brings the turbulence back. Its own fast fusion products did not stop the tilt in our 3D simulation. Only a large experiment can settle it, and TAE works on that. Comes back if a large one is shown stable with a tenth of the current or less in beams. Numbers in KNOWLEDGE.md |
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
