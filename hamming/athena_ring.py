"""The ring of designed_ring moved by Athena++ instead of fluid3d; start, metal and controllers stay in Python.

A second program checks the first, and its fifth-order scheme (in scripts/athena/ring.cpp) shows slow waves that ours damps. Build it with scripts/athena/build.sh.
"""
import os
import subprocess
import tempfile

import numpy as np

from hamming.designed_ring import DesignedRing
from hamming.spinning_ring import FLOOR

INPUT = """<job>
problem_id = ring
<time>
cfl_number = 0.45
nlim = -1
tlim = 1e9
integrator = vl2
xorder = 2
ncycle_out = 0
<mesh>
num_threads = {threads}
{mesh}
<meshblock>
{blocks}
<hydro>
gamma = 1.6666666667
dfloor = 0.05
pfloor = {floor}
<problem>
every = {every}
fastest = 3.0
shared = {shared}
"""
EVERY = 0.25        # Alfven times between two looks of the controllers


class AthenaRing(DesignedRing):
    def __init__(self, ring, cells, program, threads=4):
        super().__init__(ring, cells)
        self.program, self.threads, self.process = program, threads, None

    def _start(self):
        """Time, state and metal lie in a file that both programs map; two pipes say whose turn it is."""
        shape = self.box.shape
        self.sizes = 5 * int(np.prod(shape)), 3 * int(np.prod([n + 1 for n in shape]))
        self.folder = tempfile.TemporaryDirectory(dir="/dev/shm" if os.path.isdir("/dev/shm") else None)
        shared = os.path.join(self.folder.name, "ring")
        self.map = np.memmap(shared, np.uint8, "w+", shape=8 + 4 * (sum(self.sizes) + int(np.prod(shape))))
        self._put()
        self.map[8 + 4 * sum(self.sizes):] = np.frombuffer(self.box.sink.astype(np.float32).tobytes(), np.uint8)
        for end in (".go", ".done"):
            os.mkfifo(shared + end)
        split, half = (1, 2, 2) if self.threads == 4 else (1, 1, 1), [n * self.box.h / 2 for n in shape]
        mesh = "\n".join(f"nx{d + 1} = {shape[d]}\nx{d + 1}min = {-half[d]:.9f}\nx{d + 1}max = {half[d]:.9f}\nix{d + 1}_bc = outflow\nox{d + 1}_bc = outflow" for d in range(3))
        blocks = "\n".join(f"nx{d + 1} = {shape[d] // split[d]}" for d in range(3))
        with open(shared + ".in", "w") as f:
            f.write(INPUT.format(threads=np.prod(split), mesh=mesh, blocks=blocks, floor=FLOOR, every=EVERY, shared=shared))
        self.process = subprocess.Popen([self.program, "-i", shared + ".in", "-d", self.folder.name], stdout=subprocess.DEVNULL)
        self.done, self.go, self.clock = open(shared + ".done", "rb", buffering=0), open(shared + ".go", "wb", buffering=0), 0.0

    def _put(self):
        self.map[8:8 + 4 * sum(self.sizes)] = np.frombuffer(self.u.astype(np.float32).tobytes() + self.b.astype(np.float32).tobytes(), np.uint8)

    def step(self):
        """Moves on by EVERY and lets the controllers act."""
        if self.process is None:
            self._start()
        else:
            self._put()
            self.go.write(b"g")
        if self.done.read(1) != b"d":
            raise RuntimeError("Athena++ stopped")
        now = float(self.map[:8].view(np.float64)[0])
        self.time, self.clock, self.steps = self.time + now - self.clock, now, self.steps + 1
        state = np.array(self.map[8:8 + 4 * sum(self.sizes)].view(np.float32), float)
        self.u, self.b = state[:self.sizes[0]].reshape(5, *self.box.shape), state[self.sizes[0]:].reshape(3, *[n + 1 for n in self.box.shape])
        self._hold_profiles()
        self._hold_spin()
        if self.steps % 4 == 0:
            self._drive_poloidal(self.held["flux"])
            self._drive_pitch()

    def close(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process = None
            self.folder.cleanup()
