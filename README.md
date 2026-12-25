# Hamming

A search for stellarator designs that can be repaired after an imprecise build. The plan (in German) is
[here](https://claude.ai/artifact/9oV1RJmNvwYQhPoUeKb49o). Findings are in [EXPERIMENTS.md](EXPERIMENTS.md),
the principles behind all known concepts and shapes in [KNOWLEDGE.md](KNOWLEDGE.md), new ideas in [IDEAS.md](IDEAS.md).

```
pip install -e .[test]
pytest
python scripts/evaluate_correction.py --builds 2
python scripts/alpha_losses.py quasr_0890088 --builds 2
python scripts/operating_point.py hot8 --builds 0 1
python scripts/design_coils.py hot8 my_design --rounds 5 --pressure 3e5 3e5 0
```

Calm large plasmas without coils in the middle, in ideal 3D fluid theory (needs `g++` on an x86 Linux machine):

```
python scripts/spin_ring.py --drive 1.3 --mass 2.5            # follow one spinning ring
python scripts/breed_plasma.py result.json --minutes 60       # search for better ones
```
