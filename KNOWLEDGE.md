# What the known fusion concepts teach

Working memory for the search for a new concept: principles, not designs. Ideas that
come out of it are in [IDEAS.md](IDEAS.md), our own calculations in [EXPERIMENTS.md](EXPERIMENTS.md). Numbers with a link or an arXiv number were read there (a = abstract only); the rest is
textbook knowledge and must be checked before anything is built on it.

## Every concept pays somewhere
Charged particles follow field lines, field lines need a cage, and each cage moves the difficulty to a different place.

| Concept | What it does well | Where it pays | Principle worth stealing |
| --- | --- | --- | --- |
| Tokamak | Simple coils, best confinement so far | A large plasma current must be driven and can break off | Symmetry confines orbits for free |
| Spherical tokamak | High beta, small | No room for shield and coil in the centre | Good curvature dominates when the hole is small |
| Stellarator, quasi-axisymmetric | Compact, no driven current | Own current grows with pressure and moves the twist (our main problem) | Only the strength of the field must be symmetric |
| Stellarator, quasi-isodynamic (W7-X, Stellaris) | Almost no own current; 15 kA in a [SQuID](https://conferences.iaea.org/event/392/contributions/36282/attachments/20255/34311/Plunk_TH_C.pdf) | Large, 40 or more complex coils, beta target only 2 % | Turbulence is weak where trapped particles sit in good curvature (maximum J) |
| Planar-coil stellarator (Helios, 2512.08027) | 12 large convex coils, 324 small ones as actuators, sectors come out between the coils | 20 T at the coil, 6.6 % of the alpha power hits the wall | Put the shape into software |
| Tandem mirror (Hammir, 2411.06644) | Straight, round coils, beta about 0.55 | Q 6 to 9 needs 25 T plugs and 15 to 20 MW of beams; flute stability assumed | Power scales with length, not with radius |
| Linked mirrors (2610.33529 a, SLAM 2610.06085 a) | No end losses, long simple straight parts | Orbits and stability in the bends | Concentrate the complexity in a few corners |
| Levitated dipole (2602.20564) | One ring coil, peak beta 2.9 | The 23 T coil floats in the neutrons; outer radius 21 to 26 m for 75 to 208 MW electric | Turbulence that piles the plasma up in the middle instead of emptying it |
| Field-reversed configuration | Beta near 1, straight machine, direct conversion | Short lifetime, stability from fast ions | Let the plasma carry its own cage |
| Z-pinch with sheared flow | No coils at all | Electrodes, short pulses | Flow can replace a magnetic well |
| Magnetised target (LM26, 2610.11890 a) | Liquid wall is blanket and driver | Pulses, symmetric compression | Protect the wall with something that cannot break |
| Laser fusion | Gain above 4 shown | Driver efficiency, targets at 10 Hz | Separates the driver from the reactor |

## Principles across all concepts
1. **The difficulty is conserved, but its kind is not.** Good places for it: geometry that is computed once. Bad places:
   active control that must never fail, and parts that live in the neutron flux.
2. **The wall limits the power, not the plasma.** Steel survives a certain neutron dose, so beyond 1 to 2 MW/m2 a better
   plasma mainly shortens the life of the wall. A low-power design at 0.7 MW/m2 can outlive the plant (2605.04190 a).
   What counts is cost per wall area, its lifetime and how fast it can be swapped (2604.07367 a).
3. **The blanket sets the size.** About 1.3 m between plasma and superconductor, whatever the concept. Field details of
   the coils fade over this distance, so fine shaping needs huge currents. Coils further out can still work:
   25 cm more cuts neutron heating a hundredfold with 1 cm of change in the plasma (2611.20601 a).
4. **Pressure is capped by twist.** The pressure shifts a toroidal plasma outwards; the limit scales roughly with
   twist squared over aspect ratio. Long thin rings with a weak twist fail first. We saw this in published
   quasi-isodynamic shapes: twist 0.4 tears at 1.2 % beta, twist 0.8 does not.
5. **Requirements on orbits were relaxed again and again, and each step opened new shapes**: symmetric, quasi-symmetric,
   omnigenous, piecewise omnigenous (2601.14886 a). What is really needed is weaker still: few alphas lost, no large
   own current, weak turbulence. Nobody needs a named symmetry (2608.20042).
6. **Turbulence can be shaped.** Maximum J, a volume that expands outwards (dipole), even irregular fields that localise
   the waves like electrons in a disordered crystal (2604.08321).
7. **Smooth errors shift, resonant errors tear.** Low twist fractions such as 1/2 or 2/3 amplify tiny errors. Either stay
   between them with almost constant twist, or cross them quickly.
8. **A hot plasma is a different machine from an empty one.** Optimise the operating point.
9. **Loads want to be carried in tension.** Tokamak coils are D-shaped so that they do not bend. Stellarator coils bend:
   in 8,600 published coil sets a constant pull along the coil balances only a small part of the load (median
   remainder 72 %, best 25 %; `hot8` 90 %).

## What theory settled in autumn 2026
Preprints, abstracts read, none checked by us. Several were written with AI help.

- **Smooth equilibria without any symmetry exist.** Grad's conjecture of 1967 is refuted several times (2609.24739,
  2609.26742, 2611.21574 for every knot type), partly with explicit formulas that can test equilibrium codes. None of the
  papers treats stability or coils.
- **Perfect quasisymmetry exists only in a tokamak.** Two preprints claim the proof (2612.23286 a, 2612.27180 a). Every
  quasisymmetric stellarator is therefore an approximation; the question is how small the error can get for a given shape.
  First steps: 2612.28015 a.
- Such questions now fall within weeks. Search arXiv again before starting on one.

## What each limit is worth
Own rough cost model: remove one limit, optimise the plant again, compare the cost of electricity. Good for ranking only.

| Limit removed | 1 GW plant | 300 MW plant |
| --- | --- | --- |
| Heat loss of the plasma | 1.06 times cheaper | 1.7 |
| Pressure limit (beta 20 %) | 1.0 | not computed |
| Distance from plasma to coil, 0.3 m | 1.4 | 1.8 |
| Coils for free | 1.25 | 1.5 |
| Wall that never wears out, four times the load | 1.3 | not computed |
| All of the above except free coils | 2.1 | 3.0 |

- **No single plasma breakthrough makes a large plant much cheaper.** Turbine, buildings and indirect costs dominate.
- **No two free items are enough for D-T either.** At 1 GW, with coils and turbine for free, 39 dollars per MWh are left; with
  buildings and turbine 38; with coils and buildings 47. Only all three together (23) clear the factor of 3.
- **The first plant is different: there the plasma decides.** Capital of the cheapest stellarator that delivers net electricity,
  same model:

  | Assumption | Capital, billion dollars | Net power |
  | --- | --- | --- |
  | Normal heat loss (H 1.2) | 4.2 | 540 MW |
  | Half the heat loss (H 2.4) | 1.8 | 140 MW |
  | Also blanket and shield 0.9 instead of 1.5 m | 1.4 | 90 MW |
  | H 5, 0.7 m, beta 20 %, twice the wall load | 0.9 | 20 MW |

  But an ordinary pulsed tokamak costs 2.2 in the same model (20 MW) or 2.7 (300 MW), and about 0.7 are fixed costs. So a
  factor of 3 against the tokamak is out of reach here too.

- **A factor of 3 needs many improvements at once.** Assumed package: 1.6 times the confinement, coils at half price and
  25 cm closer, wall lasting twice as long, factory-built standard plant (lower indirect costs, half the buildings),
  cheaper turbine side. Alone each gives 1.0 to 1.5, factory building the most. Together: 2.3 for 1 GW, 3.0 for 300 MW.
  The size of each step is a guess.
- **Steam sets a floor.** If the whole fusion core were free, 1 GW would still cost 38 instead of 78 dollars per MWh, only
  2.1 times cheaper (300 MW: 3.0). Without the steam plant the floor falls to 15. So a winner must drop the steam plant
  *and* have a cheap core, or sell something else than heat. D-T alone cannot: 80 % of its energy leaves as neutrons.
- **Outside the plasma the levers are longer.** Same model, 1 GW, cost of electricity:

  | Assumption turned round | Cheaper by |
  | --- | --- |
  | Also sell a by-product worth 200 million dollars per GW of fusion and year | 3.3 times |
  | Move into an old coal plant: turbine side free, half the buildings (and lower indirect costs) | 1.7 (2.0) |
  | Capital at 4.5 % instead of 8 % a year | 1.4 |

  Only the by-product clears the bar alone. Gold from mercury would bring about 2 t per GW and year (2507.13461), at
  160,000 dollars/kg (2512.09242) 320 million dollars. Our figure leaves out enriching and handling the mercury, and the
  price would fall with many plants. The model demands ignition, so it cannot judge fission hybrids.
  The gold is slightly radioactive (Au-195, half-life 186 days) and counts as ordinary goods only after 14 to 18 years; each
  tenfold removal of Hg-196 saves 1.7 years (2507.13461). At 8 % interest that wait eats two thirds of its value. Best 2.5 GW (heat)
  plant in our model, income over cost: 0.65 without gold, 1.55 with gold sold at once, 1.25 after 5 years, 0.94 after 14.
  So gold clears the bar only if somebody pays nearly the full price for gold that stays locked away. Marathon Fusion
  reported first atoms in October 2026, without a published yield.
- **Gold in an old power plant fails on safety, not on physics.** Dollars per MWh at 1 GW, against 78 today: old plant alone 42, gold
  after 14 years alone 56, both 19; 34 if the old plant replaces only 70 % of the turbine side and 30 % of the buildings. One blanket can make fuel and
  gold (1.19 tritons per neutron at 2 t of gold per GW and year, 2507.13461). Keeping the mercury free of Hg-196 could cut the wait to about 9
  years (our estimate). But every gold atom is first a radioactive Hg-197 atom with a half-life of 64 hours: 4e20 Bq sit in the mercury of
  such a plant. Breathed in, that is 20 to 30 times the dose of all iodine-131 in a fission reactor of about 1 GW (dose factors 4.4e-9 and 2.0e-8 Sv/Bq,
  ICRP 119), and mercury boils at 357 °C. Less than a millionth may escape. With a fission-grade building (1.5 times today's fusion building, a
  guess) the price is 47, or 35 after the shorter wait. Dissolving the mercury in lithium lowers its vapour pressure; how far is unchecked.
  We found no published figure for this hazard.
- **What a D-T neutron earns, compared with its electricity at 50 dollars per MWh:** gold 1.7 times as much, helium-3 from
  surplus tritium 1.9 times (0.3 surplus tritons per neutron, 20 million dollars/kg), fission fuel about the same (0.6
  atoms per neutron and 70,000 dollars/kg, both guesses). Medical isotopes earn up to thousands of times more, but one 10 MW machine would
  supply the world (2603.00835). One GW would make 17 kg of helium-3 a year; the world supply is below 4 kg (Belfer Center,
  October 2026). So only gold has both a high price and a large market.
- **For a first burning machine pressure hardly matters, current does.** With the tokamak heat-loss law (H98 = 1) the size for a gain of 5
  changes by only 7 % when the pressure drops eightfold, while the heating power falls from 500 to 11 MW. What makes a
  machine small in this law is much current in little space.
- **But the law must not be stretched to very tall plasmas.** At elongation 3.5 instead of 1.8 it promises 6 to 30 times less magnet
  energy. Yet heat leaves sideways, through the thin direction: beyond elongation 2 or so, extra height adds current and
  volume but no confinement time (at most a factor of 1.3 by geometry). TCV measured just that: between 2.2 and 2.7
  no dependence on elongation, and above 2.3 no higher current (ResearchGate 231102033, read only in part).
  If both are taken at face value, nothing is left of the gain at 3.5 and about a factor of 2 at 2.5.
- **A close conducting shell does make tall plasmas ideally stable.** Own calculation, aspect ratio 3, shell at 1.12 plasma radii, elongation
  4: n = 0 to 3 stable down to an edge twist q of 1.5 and up to normalised beta 3; unstable at 4.6. Current per radius and field is six
  times that of a nearly round plasma. Useful if a concept ever needs much current rather than long confinement.
- **A stellarator is not the cheap way to the first burning plasma.** For its core to cost what a tokamak of SPARC's size
  costs in the same model (about 300 million dollars, against 1,700), its confinement would have to triple.

## Which cage could burn deuterium only?
Same cost model, 1 GW, direct conversion at 65 %, helium-3 bred by the plasma itself. D-T with steam costs 78.

| Cage | What the calculation shows | Dollars per MWh |
| --- | --- | --- |
| Stellarator at beta 5 %, tokamak | Too little pressure: at beta 15 % and 2.5 times normal confinement still | 94 |
| Spherical tokamak | High beta, but a weak field: only 2.5 % of the field pressure at the coil. Radiation and the density limit do the rest | 104 or more |
| Compact stellarator with very high beta | A family with a high stability limit was published in 2002 (Ware, PRL 89(12), abstract without a number). If it held 20, 25, 30 % and lost heat 3 to 3.6 times more slowly than normal | 63, 50, 43 |
| Levitated dipole: a superconducting ring floats inside the plasma | High beta without a tilt problem, shown at small scale (RT-1: local beta 70 %, cold ions). But the vessel is huge and the ring can only radiate away the heat it catches | 56 to 110 (local beta 2 to 3, edge of 4 to 10 keV, already optimistic) |
| Torus with beta 40 to 80 % | No steady version known without a coil inside the plasma | 29 to 35 |
| Reversed-field pinch, spheromak | The coil sees only the plasma's edge field, but most of the field sits inside: at beta 10 % radiation eats the gain, at 20 % four fifths of it. 140 to 180 MA of own current | no net power, 208 or more; 48 at beta 40 % |
| Field-reversed configuration, 1.7 m radius, 15 m long, 10 T | Uses the field almost fully, exhaust leaves at the ends, magnets about 300 million dollars | 26 if it needs no beams, 32 to 55 with them (below); 58 without beams but with a poor converter and full buildings |
| Tandem mirror: a long straight tube, held at the ends by the voltage of dense plugs | Needs 40 T end magnets, 80 % efficient beams and about 1 km length for 1 GW. The plugs eat a third of the fusion power. With 60 % efficient beams no net power was found. A design study for D-He-3 agrees that pure deuterium does not close (2612.35571 a) | 300 or more |

- **No known cage brings the factor of 3.** The best torus stops at 2.7 even with beta 80 %, and the one cage below 27 dollars
  is the bare field-reversed plasma, which tilts. Closest was a field-reversed plasma around a post (2.3 at best, but it bulges in 3D, below).
- **What sizes a dipole is its edge.** The plasma stays calm only if pressure falls no faster than (flux-tube volume)^(-5/3),
  so the vessel must be about three times as wide as the ring for the plasma to cool down.
- **Never judge a high-beta cage by its empty field.** A field null at the edge, made by outer coils, seemed to shrink the
  dipole's building 6 to 10 times and to halve the price. With the plasma pressure included the plasma pushes the field away
  where it is hottest, and the swelling of the flux tubes towards the edge drops from 230 to about 38 times (null at 2.4
  ring radii, local beta 1). At the same edge pressure the building is still 2.3 times smaller, but the outer coils weaken the
  field at the plasma's peak and the plant gets dearer (100 against 79 dollars per MWh). The edge itself stays stable up to
  the known pressure slope (ideal theory, many short waves around the ring; beta 1). The shaping coils of LDX already showed
  the effect on the edge (LDX proposal 2007).
- **What a new cage would have to do:** hold about 8 MPa or more for 2 to 6 s, with a plasma pressure of at least 40 % of the
  field pressure at the coil, with less than about 5 % of the fusion power spent on beams, and without a solid part inside
  the hot plasma. Mechanics does not forbid it: by the virial theorem the structure for 5 GJ of plasma energy needs only
  about 160 t of steel at 500 MPa, or a few times that. Only instabilities and collisions stand in the way.
- **A leaky cage does not get away with recycling its losses.** A simple mirror would have to recover and reinject the lost
  energy with a round-trip efficiency of 93 to 98 % at 60 to 150 keV. Neutral beams alone are at 60 to 80 %.
- **Compare pressure with the field at the coil, not with the field in the plasma.** That is what the magnet costs.
- **The field-reversed plasma fails on the tilt, not on the heat.** S\* is its radius in ion skin depths, E its length over
  its diameter. All costs include the pressure of the fast fusion products (20 to 30 % of the total).
  - Heat: the plant needs losses 100 to 130 times below gyro-Bohm. TAE's Norman is already there by a rough estimate (50 to
    100 times: 13 kJ, at most 6.5 MW, about 1 keV, 0.42 m, 0.1 T), but only about 6 ion orbits across. Its core is quiet
    because field lines are short and orbits large (Nature Communications 13860, sun.ps.uci.edu/zlin/bib/lau19.pdf).
  - Tilt: experiments were stable up to S\*/E of 3 to 4, the plant sits at about 30. Staying within the limit takes a needle of
    0.75 m radius and 30 m length (27 dollars per MWh). But the same simulations find turbulence once the plasma is
    stretched by more than about five, and the needle needs losses 770 times below gyro-Bohm.
  - Beams: in Norman they carry about half the current (0.59 in one fit) and hold the plasma. If a plant needs the same
    share, 1 MeV beams of 250 MW raise the price to 55; a quarter of the current gives 41, a tenth 32. Simulations at S\*/E of
    18 were stable only with beams and a close metal shell (IAEA FEC 2006, TH/P3-16). Which share a large plasma needs is unknown.
  - Best evidence so far that beams hold a larger plasma: TAE's 3D simulation of 2025 (Groenewald, Physics of Plasmas 32, 072503) stays calm
    for hundreds of Alfvén times at S\*/E = 4.3 (S\* = 16). That is just above the known limit of 3; the plant needs about 30. Even if
    it scaled, the beams cost too much: 29 dollars per MWh with 5 % of the current in beams, 27 if they have 3 MeV and cost half.
  - Other calming agents in the literature do not reach the plant: in the Large s Experiment (1 to 8 ion orbits) confinement followed the
    density profile, not the size (OSTI 5835551 a); at large size simulations see the tilt slow down but not stop (OSTI 820209 a); flow around the
    axis at half the sound speed only delays it (2506.20443 a).
  - The plasma's own fusion products cannot replace the beams: at 10 T a 14.7 MeV proton circles with 6 cm radius, so both
    directions stay confined and hardly any net current is left (estimate).
  - Nor do they stop the tilt by their mere presence. A short, thick plasma (length 1 to 1.5 times the diameter) would cost only
    30 to 34 dollars per MWh, because fast protons make up almost 2 % of it for free. In our own 3D simulation (WarpX,
    kinetic ions, S\* = 10, length 1.2 times the diameter) it turned over after about 5 Alfvén times. With 5 % isotropic fast protons on orbits
    several times larger relative to the plasma than in the plant it lasted about half an Alfvén time longer without a close wall, and
    no longer with one. Coarse grid, one run each. A beam along the current did not save it here either, although published
    runs with better prepared beams did, so this is strong evidence, not proof.
- **For a deuterium-only stellarator the heat loss is the limit, not the pressure.** With losses three times below normal a 1 GW
  plant never uses more than beta 25 % (53 dollars per MWh), even if 50 % is allowed.
- **How much pressure a corkscrew shape can hold** (expansion around the axis, 3 to 8 field periods). Interchange modes can be avoided
  up to a central beta of 60 to 80 %: a fast twist weakens the harmful term and the pressure digs its own well. But the
  ballooning drive then is about ten times the usual first limit. Rule of thumb: central beta = alpha (N/A)^2 / (2 d), with N effective
  twist, A aspect ratio, d field ripple at the edge, alpha about 0.5. That gives 6 to 8 % for these shapes; reaching
  80 % would take a very fast twist and hardly any ripple. The full equilibrium code confirms twist and well of a thin tube. Its geodesic
  Mercier term is numerical noise at the resolution we used, so it neither confirms nor refutes the 60 to 80 %.
- **Along a field line the pressure is the same everywhere, so a closed cage is as strong as its weakest stretch.** Two straight
  tubes at a local beta of 80 %, joined by slim corners that hold 10 to 15 %, look like a cheap way out (linked mirrors, 2610.33529,
  2610.06085; old name: Drakon). But a deuterium-only plant needs about 50 MPa on the axis of such a slim tube, so the
  corners need 30 to 35 T: 62 to 73 dollars per MWh, and 116 or more if heat is lost no more than 3 times slower than normal.
- **A post with current and a flat core can hold a field-reversed plasma.** The axis of such a plasma lies on its edge, so a post
  there does not touch the hot part. Its field (F/r) leaves the equilibrium unchanged. "Guide field" is its value at 0.7 of
  the plasma radius, relative to the outer field; post radius 0.2 to 0.35 of the plasma's. A flat core pressure means little current in
  the core, so the twist q stays above 2.7 even there.
  - Tilt (3D simulation, kinetic ions, S\* = 10): bare plasma lost after 5 Alfvén times. Post and guide field 0.6 with a peaked
    pressure: still lost, after 6. Thick post, flat core and guide field 1.1: the n = 1 mode grows from 3 to only 5 % of the field in 12
    Alfvén times. Runs with a close wall show no single mode in 18, only growing noise. Coarse grid, small plasma.
  - A larger plasma does worse (S\* = 16, twice as fine relative to the ion orbits, current driven by the pressure alone): a slow
    n = 1 bulge starts after about 6 Alfvén times and reaches 12 % of the field at 12. With a wall at 1.25 instead of 1.6 radii it also
    reaches 13 %. With guide field 1.7 it is at 4 % after 8, against 5 % otherwise.
  - Ideal modes with low n (own energy principle code, grid up to 120 x 360; checked on an analytic kink and on the bare plasma,
    growth 1.3 per Alfvén time): with guide field 1.1 and a flat core, n = 1, 2, 3, 4, 6 and 8 are stable, n = 1 and 2 also with the
    wall at 2.2 radii. With guide field 0.8 weakly unstable (0.2), at 0.5 strongly (0.5 to 0.9), and with a half-flat core also unstable
    (0.4 to 0.5). So the bulge above is not an ideal mode. The grid needs a penalty on its finest waves, otherwise it invents modes.
  - Resistivity is not the cause either: in the linear code a resistive n = 1 mode grows with roughly its cube root (0.26 per Alfvén time
    at 1e-3), but in 3D the bulge grows at about 0.3 whether the artificial resistivity is four times larger or four times smaller. It is
    no noise either (three times more particles, same growth), and it sits in the hot core.
  - Possible cause: the 3D run does not keep the designed plasma. Within a fraction of an Alfvén time the guide field in the core falls
    to 0.6 of its edge value instead of 0.8, and the pressure rounds off. The ideal code finds such plasmas unstable at 0.25 to 0.4,
    which fits. The grid (one cell per ion skin depth) hardly resolves the edge, so part of this is numerical.
  - A stronger post field does not cure it in 3D: at 1.4 the bulge starts later (4 % of the field after 11 Alfvén times instead of 9 %) but
    then grows just as fast, again in the core. So drifting out of the ideal window explains at most part of it, and the cause is open.
    With Alfvén times of about a microsecond any such growth is far too fast unless it saturates. Verdict: not a power plant we can defend.
  - The stable window is narrow at guide field 1.1: a slightly more peaked core (hollow 0.7 instead of 0.9) or a deeper dip of the guide
    field already makes n = 1 unstable. At 1.4 the half-flat core (0.5) is just stable, at 1.7 clearly. Price at 1 GW
    with a thicker post at 22 T: 35 dollars per MWh at 1.4 and 39 at 1.7 (32 at 1.0). With everything middling: 68 and 76 (60 at
    1.0), so the reserve eats most of the gain. The pressure and stability of plasmas with posts above 0.35 radii are assumed, not computed.
  - Ballooning modes (ideal, infinitely short waves): stable on every surface tested from guide field 0.8 (thin post) to 1.0 (thick
    post), at a mean pressure 1.35 times that of the outer field. At 0.6 unstable, and with a peaked pressure even at 1.0.
  - Own current: with a constant F the pressure drives 40 % (temperature gradient) to 70 % (density gradient) of what the shape needs. If
    F may dip by 10 to 20 % in the core, equilibria exist that need no driven current at all, and at guide field 1.1 they are
    ballooning stable with 50 to 60 % more mean pressure than the outer field has.
  - Post (rough): vertical pull about 0.8 GN on 1.6 m2, so an outer frame must share the load. With 0.5 m of shield the
    superconductor lasts an estimated 1.5 to 5 years.
  - A disruption releases about 5 GJ of heat, 20 MJ per m2 of wall, plus 10 to 20 GJ from the current. Tungsten melts at a tenth
    of that within a millisecond. It must never happen, or the wall must be a thick liquid film.
  - Price at 1 GW: 33 dollars per MWh. Converter at 50 % and dearer: 44. Full nuclear buildings: 42. Half the pressure: 45. Wall heat
    limited to 1.5 instead of 3 MW/m2: 43. Copper post: 45. Everything middling: 63. D-T with steam: 78.
  - Needed confinement: 1.1 to 2.4 times the tokamak scaling, far outside its data. A published study of beta-1 tokamaks finds weaker
    turbulence towards the edge and more in the core, which would itself flatten the core (2208.05435).
- **Pulsing does not save the field-reversed plasma for deuterium only.** We gave it 95 % energy recovery and copper coils. Within
  the known tilt limit it breaks even only with pulses longer than about 0.5 s at 20 to 40 T and losses thousands of times
  below gyro-Bohm. With three times that limit: 0.1 to 1 s and 100 to 300 times. Helion's pulses last milliseconds or less.
- **A cage that a single collision opens is out.** Even without turbulence a deuteron is deflected 8 to 40 times (at 160 to
  60 keV) before it has paid its share of the losses. Plain mirrors, cusps and probably straight high-beta traps, whose
  particles leave as soon as their direction changes, therefore miss by about a factor of 10. What remains are closed
  field lines or a voltage of several temperatures at the ends. Spinning the plasma for that voltage takes about 24
  million volts across half a metre at 8 T.
- **A pinch without coils is too strong to run steadily.** At the 1.5 to 3 million amperes it needs, a flow of a tenth of the
  thermal speed carries 50 to 200 GW through the electrodes, whatever its radius. That leaves short pulses.
- **A pulsed pinch without coils is the first idea whose price clears the bar, but only on paper and only if everything goes well.**
  Deuterium only, no steam, own balance: 8 to 20 MA through a thread 0.07 to 0.15 mm thin and 5 to 50 cm long, 30 to 50 shots a second.
  - Heat loss is no obstacle (30 times gyro-Bohm still gives net power). The plasma lasts as long as it needs to flow out.
  - Price at 1 GW: 32 to 39 dollars per MWh; all good 18 to 20; everything middling 155; flow as fast as the ions, at 1e5 GPa, 84.
  - Pressure: 1e5 GPa or more. At 1e4 it costs 107. Zap Energy reported 2.4 GPa in December 2026, about 40,000 times less.
  - Stability: at least 30, better 45 to 120 ion orbits across the thread, against roughly 10 in today's machines (our estimate for
    0.5 MA and 2 keV). Theory finds that only a flow near the Alfvén speed stops the kink, that this flow brings its own
    instabilities, and that what is left rests on large orbits (2608.00291 a; 2011.02767 a finds no full linear stability either).
  - Electrodes lose 0.01 to 0.1 mg per coulomb (2511.00354 a), which is tolerable.
- **Coil-free plasmas share one wall: the number of ion orbits across.** Field-reversed plasmas and pinches are calm in
  experiments with few orbits, and a deuterium-only plant needs several to ten times more. Whoever finds what calms a
  high-pressure plasma with many orbits opens both.
- **Many thin threads do not get round it.** A plant made of many pinches with at most 30 ion orbits across costs at least 41
  dollars per MWh with everything going well; with 20 it makes no net power. About 40 orbits are needed. Radio waves, moving metal walls and the
  plasma's own fusion products were also considered as calming agents and dropped by estimate.
- **A pulser must fire a billion times.** One joule of stored energy that brings one joule of electricity per shot earns 1.4e-8
  dollars at 50 dollars per MWh. At 10 dollars per joule it takes 7e8 shots to pay for itself, before interest. With a life of
  1e8 shots the pinch above costs 319 dollars per MWh. Either the gain per shot is far above 1 or the pulser hardly wears.
- **Ring plasmas without a post trade pressure for stability.** Our search kept shapes close to a spheromak: pressure up to
  36 % of the nearby field passes the large modes n = 1 to 3 and 5 but not the fine ones; with both tests on, 8 % of the coil field's
  pressure is the best. Measure pressure against the strongest outside field: the search first "won" by placing a weak spot
  where we measured. Deuterium-only price: 132 dollars per MWh at 10 %, 43 at 40 %, 36 at 70 %, 31 at 120 %.
- **Twist, a close wall and driven rotation together keep a large ring calm in ideal fluid theory; none of them does alone.** Own 3D
  simulation (`scripts/spin_ring.py --drive 1.3 --mass 2.5`): the ring holds 43 to 47 % of the strongest field pressure at the
  wall up to 40 Alfven times, with 85 % of its trapped flux left, on 72 cells and after a triple push. Leaving things out (48 cells,
  24 Alfven times):
  - no twist: lost after 3, also with the same energy of motion; no rotation: lost after 15; rotation not driven: tilts slowly;
  - too little rotation: it tips where the energy of motion falls below about a third of the heat;
  - much twist costs pressure (32 % at 0.43), very little (0.1) does not hold; too much rotation costs flux;
  - at a wall 1.08 plasma radii away calm, at 1.2 only with more rotation, at 1.35 and 1.5 lost;
  - two or three-fold coils and a helical field made it worse; sheared flow and flow along the field changed little.
- **Behind a wall with resistance the ring tilts again, slowly.** The tilt grows per Alfven time by 0.26, 0.19, 0.12, 0.07 for wall times
  (radius times thickness over resistivity) of 30, 100, 300, 1000, by about 0.01 behind a perfect wall (40 cells, the axisymmetric
  field held by coils). That is about 5 times the square root of the resistivity in units of radius times Alfven speed. More
  rotation delays it but does not stop it. Stretched by five powers of ten to copper, 2 m and 5 T, it would grow within
  milliseconds. Tokamaks catch motions of that speed with controlled coils; for this ring that is not simulated.
  - Not in the model: heat and momentum losses, ion orbits, how to drive the spin. The slow loss of flux and mass is partly the grid's.
  - Known before: rotation at 2.4 times the sound speed does not calm a flat ring without twist (PPPL-3500), and a close shell
    plus a fast beam calms the large modes (PPPL-4150). The combination with twist was not found in a short search.
  - Trap: a conductor lets no electric field along its surface, so the plasma must stand still where field lines enter it. Letting it slide
    there passed energy through the wall.
- **Weak 3D shaping cannot cure a tilt.** The tilt has two equal directions. A small non-axisymmetric field splits them, so
  to first order one always becomes more unstable. The cure must come from fast ions, rotation or conductors nearby.
- **Strong 3D shaping does not help either.** Close to a line where the field vanishes, the plasma is a pinch without a
  guide field, which always kinks in ideal theory (Kadomtsev), whatever the shape further out. Only large ion orbits save it.

## Dense pellets that slow down their own neutrons
The one known way round both steam and lithium with D-T physics. Not a cage: the fuel holds itself for less than a nanosecond.

- A ball of deuterium with 1 % tritium and an areal density (density times radius) of 15 to 20 g/cm2 lets only 7 to 11 % of its
  energy out as neutrons and regains about 85 % of its tritium. Our burn model is crude (uniform ball, one temperature; for
  D-T at 3 g/cm2 it burns 30 %, the usual formula says 33 %). At 10 g/cm2 it does not light with 1 % tritium.
- Logan proposed the whole plant in 2007 (OSTI 928304): heavy-ion driver, 10 g/cm2, 86 % of the yield caught in target and
  shell, MHD generator, 29 dollars per MWh by his own model. Never built or tested.
- In our cost model with a 6 dollars per joule pulser: 60 dollars per MWh at gain 100, 52 at gain 200, 36 if everything goes
  well. Expendable parts and the MHD generator dominate, not the driver. With a laser at 100 dollars per joule: 177 or more.
- Nobody has shown such densities with a cheap pulser.

## The public plasma shapes
193,348 stellarator shapes with coils (161,192 QUASR, 32,156 ConStellaration, both in Zenodo 25127497), sorted into 118
groups and looked at, plus 158,685 ConStellaration shapes with up to 5 % pressure. All values are medians of the computed
fields unless a range is given.

**It is one family.** Every shape is a flattened tube that turns while it goes round the ring. What differs is where the
twist of the field comes from and where the tube is bent:

| | Quasi-axisymmetric | Quasi-helical | Quasi-isodynamic |
| --- | --- | --- | --- |
| Look | Almost flat ring, the ellipse rolls over | Corkscrew: the centre line itself winds, the ellipse follows it | Polygon: straight pieces joined by bent, flat corners |
| Twist per field period | 0.10 to 0.15, 0.4 for one period | 0.3 to 0.5 | 0.2 |
| Field strength | Weak on the outside, like a tokamak | Weak side winds round with the corkscrew | Strong in the corners, weak in the straights |
| Pays with | Low pressure limit, own current | Hard coils, length | Many coils, stretched sections (6 to 1) |
| Fewest coils with a good field | 8 (4 with a 4 % symmetry error) | 8 to 16 | 24, or 12 with one period |

**Laws visible across all of them**
- *The pressure limit follows the effective twist, not the twist.* In a quasi-symmetric shape the pressure shift scales as
  A² d / N², with aspect ratio A, field ripple d and effective twist N = twist for the axisymmetric kind, but
  N = periods − twist for the helical kind. A helical shape with four periods has N = 2.6 and should carry about five times
  the pressure of `hot8`'s family. A helical shape whose twist approaches its number of periods loses that gift, however
  impressive the twist looks. (Estimate, calibrated on `hot8`; not yet confirmed by a hot calculation.)
- *An empty plasma almost never sits in a magnetic well.* 0.7 % of the QUASR shapes do. Among those with a symmetry error below 1 %
  the well costs a cross-section stretched 7 to 10 times, or a helical shape with a long corkscrew.
- *High pressure sorts the quasi-isodynamic shapes.* Of 158,685 only 26,729 still have a computed equilibrium at 5 %: 0 % of those
  with one period, 33 % with four, 48 % with five. Low twist fails, as expected, but so do shapes with much twist per period
  (above 0.3) and strongly varying field. Those that survive keep their quality, and the pressure itself digs most of
  the missing well (median −10 % at 1 % pressure, −2 % at 5 %).
- *Scaled to a power plant* (1.5 m for blanket and shield, 20 T at the coil, rough confinement scaling), 44 % of
  the helical shapes pass, but only 2 % of the axisymmetric ones; major radius from 5.6 m, 12 to 30 coils.

**What these databases do not contain:** a quasi-isodynamic shape with fewer than 12 coils; coils that are linked with each other (the
databases forbid it, although the four-coil CNT family is built that way and has a well); one coil system around two
plasma strands.
