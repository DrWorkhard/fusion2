"""Recompute data/response_matrix.npy, the effect of all 112 settings on the harmful modes (about 30 core minutes)."""
import numpy as np

from hamming.correction import Corrector
from hamming.geometry import DATA

corrector = Corrector()
columns = [corrector.response_column(i) for i in range(corrector.n_main + corrector.n_loops)]
np.save(DATA / "response_matrix.npy", np.stack(columns, 1))
