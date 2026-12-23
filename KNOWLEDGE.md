# What the known fusion concepts teach

Working memory for the search for a new concept: principles, not designs. Our own calculations are in
[EXPERIMENTS.md](EXPERIMENTS.md). Numbers with a link or an arXiv number were read there (a = abstract only); the rest is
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

## Ideas under test
| Idea | Why it could matter | State |
| --- | --- | --- |
| Rope coils: coils so shaped that they carry their load in pure tension, spun in place like the main cables of a suspension bridge | No machined bent structure; the magnetic force pulls the coil into its shape, so errors correct themselves | No such stellarator found in a first search. Next: can an optimiser find a good plasma with a small remainder? |
| Learn while building: reshape the coils not yet built to cancel the measured errors of the finished ones | Cheap, uses only computation | Only realignment and currents found in the literature |
| Polarised fuel that sends alphas along the field | Fewer trapped alphas, so looser demands on the shape | Known for tokamaks; not seen for stellarators |
| Low power, long life, few parts | Follows from principle 2; `hot8` with 300 MW would load its wall lightly | Economics unchecked |
