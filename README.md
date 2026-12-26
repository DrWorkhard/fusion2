# Hamming

A search, by computer alone, for a fusion reactor that is much better than the known ones: a new principle, not a somewhat better
machine. None found yet. The best candidate is a plasma ring whose core spins faster than its edge; in simulation it
holds 37 to 41 % pressure, calm down to the finest ripples. On the finest grid an oval and a triangle still grow slowly. The cost of the spin and a check with a
second code on a fine grid are open too. All others are recorded with the reason why they failed.

- [EXPERIMENTS.md](EXPERIMENTS.md): what our own simulations showed
- [KNOWLEDGE.md](KNOWLEDGE.md): what limits the known concepts and what each limit costs
- [IDEAS.md](IDEAS.md): every idea so far, alive and dead
- [Plan](https://claude.ai/artifact/9oV1RJmNvwYQhPoUeKb49o), in German

```
pip install -e .[test]
pytest
```

The spinning ring, in ideal 3D fluid theory (needs `g++` on an x86 Linux machine):

```
python scripts/steady_ring.py run --cells 64                  # the ring in its steady state, 2 hours
python scripts/steady_ring.py ripples --cells 64              # does it stay calm when it is large?
python scripts/spin_ring.py --drive 1.3 --mass 2.5            # an older ring without controller
python scripts/breed_plasma.py result.json --minutes 60       # search for better ones
```

Stellarators (parked):

```
python scripts/operating_point.py hot8 --builds 0 1           # hot plasma, with and without building errors
python scripts/design_coils.py hot8 my_design --rounds 5 --pressure 3e5 3e5 0
python scripts/alpha_losses.py quasr_0890088 --builds 2       # empty field only
python scripts/evaluate_correction.py --builds 2              # correction loops
```
