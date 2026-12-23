# Hamming

A search for stellarator designs that can be repaired after an imprecise build. The plan (in German) is
[here](https://claude.ai/artifact/9oV1RJmNvwYQhPoUeKb49o). Findings are in [EXPERIMENTS.md](EXPERIMENTS.md).

```
pip install -e .[test]
pytest
python scripts/evaluate_correction.py --builds 2
python scripts/alpha_losses.py quasr_0890088 --builds 2
python scripts/operating_point.py hot8
```
