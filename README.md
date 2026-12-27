# Hamming

A search, by computer alone, for a fusion reactor that is much better than the known ones: a new principle, not a somewhat better
machine. None found yet. The best candidate is a plasma ring whose core spins faster than its edge; in simulation it
holds 36 % pressure on the finest grid without any controller. But it needs a hot edge, which no real plasma would have; rings with a cold edge are being searched. The cost of the spin
and a check with a second code on a fine grid are open. All others are recorded with the reason why they failed.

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
python scripts/design_ring.py judge                           # is the best ring calm? one minute, in 2D
python scripts/design_ring.py follow --cells 64               # the same in 3D, without a controller
python scripts/design_ring.py breed rings.jsonl --minutes 60  # search for better ones
python scripts/steady_ring.py run --cells 64                  # an older ring, for use with controllers, 2 hours
python scripts/steady_ring.py ripples --cells 64              # does it stay calm when it is large?
python scripts/spin_ring.py --drive 1.3 --mass 2.5            # an older ring without controller
```

Stellarators (parked):

```
python scripts/operating_point.py hot8 --builds 0 1           # hot plasma, with and without building errors
python scripts/design_coils.py hot8 my_design --rounds 5 --pressure 3e5 3e5 0
python scripts/alpha_losses.py quasr_0890088 --builds 2       # empty field only
python scripts/evaluate_correction.py --builds 2              # correction loops
```
