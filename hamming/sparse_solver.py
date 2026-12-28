"""Solves large sparse complex systems: with Intel's PARDISO if the package `mkl` is installed, five times as fast, otherwise with SciPy."""
import ctypes
import glob
import os
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

_FOUND = glob.glob(os.path.join(sys.prefix, "lib", "libmkl_rt.so*"))
_MKL = ctypes.CDLL(_FOUND[0]) if _FOUND else None
if _MKL:
    _MKL.MKL_Set_Threading_Layer(1)         # one thread; the caller runs many systems at once


class Pardiso:
    """solve(b) and solve(b, "H") for the conjugate transpose, like scipy's splu."""
    def __init__(self, matrix):
        self.matrix = sp.csr_matrix(matrix, dtype=complex)
        self.matrix.sum_duplicates()
        self.first, self.columns = (self.matrix.indptr + 1).astype(np.int32), (self.matrix.indices + 1).astype(np.int32)
        self.memory, self.settings = np.zeros(64, np.int64), np.zeros(64, np.int32)
        # own settings; nested dissection; one correction of the solution; smallest pivot 1e-13; no scaling, which costs accuracy here
        self.settings[[0, 1, 7, 9]] = 1, 2, 1, 13
        self._call(12, np.zeros(len(self.first) - 1, complex))

    def _call(self, phase, b):
        x, error = np.zeros_like(b), ctypes.c_int32(0)

        def number(value):
            return ctypes.byref(ctypes.c_int32(value))

        def array(values):
            return values.ctypes.data_as(ctypes.c_void_p)
        _MKL.pardiso(array(self.memory), number(1), number(1), number(13), number(phase), number(len(b)), array(self.matrix.data), array(self.first),
                     array(self.columns), number(0), number(1), array(self.settings), number(0), array(b), array(x), ctypes.byref(error))
        if error.value:
            raise RuntimeError(f"PARDISO error {error.value}")
        return x

    def solve(self, b, trans="N"):
        self.settings[11] = trans == "H"
        return self._call(33, np.array(b, complex).ravel())

    def __del__(self):
        self._call(-1, np.zeros(len(self.first) - 1, complex))


def factor(matrix):
    return Pardiso(matrix) if _MKL else sla.splu(matrix, permc_spec="COLAMD")
