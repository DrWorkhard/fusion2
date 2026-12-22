"""Shared geometry, error model and corrector model. All lengths in units of the major radius R=1 m."""
from pathlib import Path
import numpy as np, simsopt, jax, jax.numpy as jnp
jax.config.update('jax_enable_x64', True)
from simsopt.field import BiotSavart
from simsopt.geo import SurfaceRZFourier, GaussianSampler
VMEC = str(Path(__file__).parent/"data"/"input.LandremanPaul2021_QA")
MU0 = 4e-7*np.pi

def surface(nphi=64, ntheta=32, offset=0.0):
    s = SurfaceRZFourier.from_vmec_input(VMEC, range="full torus", nphi=nphi, ntheta=ntheta)
    if offset: s.extend_via_normal(offset)
    return s

def load(fn="coils.json"):
    """Return nominal coil points X[c,q,3], tangents, currents (normalised to mean |B|=1 T on the plasma)."""
    bs = simsopt.load(fn); cs = bs.coils
    X = np.array([c.curve.gamma() for c in cs]); T = np.array([c.curve.gammadash() for c in cs])
    I = np.array([c.current.get_value() for c in cs])
    s = surface(); B = field(s.gamma().reshape(-1,3), X, T, I)
    return X, T, I/np.linalg.norm(B,axis=1).mean()

@jax.jit
def _field(P, X, T, I):
    def one(p):
        d = p-X; r3 = (d**2).sum(-1)**1.5
        return MU0/4/np.pi*jnp.einsum('c,cqk->k', I, jnp.cross(T, d)/r3[...,None])/X.shape[1]
    return jax.lax.map(one, P, batch_size=64)

def field(P, X, T, I):
    """Biot-Savart of closed filaments; P (n,3), X,T (coils,quad,3)."""
    return np.asarray(_field(jnp.asarray(P), jnp.asarray(X), jnp.asarray(T), jnp.asarray(I)))

@jax.jit
def _unit(P, X, T):
    def one(p):
        d = p-X; r3 = (d**2).sum(-1)**1.5
        return MU0/4/np.pi*(jnp.cross(T, d)/r3[...,None]).mean(1)
    return jax.lax.map(one, P, batch_size=64)

def loops(P, centers, normals, a, nq=24):
    """Field at P of unit-current circular loops of radius a -> (n, K, 3)."""
    ph = 2*np.pi*np.arange(nq)/nq
    Xs, Ts = [], []
    for c, n in zip(centers, normals):
        u = np.cross(n,[0,0,1.]); u /= np.linalg.norm(u); v = np.cross(n,u)
        Xs.append(c + a*(np.cos(ph)[:,None]*u+np.sin(ph)[:,None]*v))
        Ts.append(2*np.pi*a*(-np.sin(ph)[:,None]*u+np.cos(ph)[:,None]*v))
    return np.asarray(_unit(jnp.asarray(P), jnp.asarray(np.array(Xs)), jnp.asarray(np.array(Ts))))

class Errors:
    """Independent smooth random deformation of every coil (Wechsung et al. 2022 model), std sigma per component."""
    def __init__(self, X, length=0.5, seed=0):
        self.X=X; self.rng=np.random.default_rng(seed); nq=X.shape[1]
        self.s = GaussianSampler(np.arange(nq)/nq, 1.0, length, n_derivs=1)
        self.L = np.linalg.cholesky(self._cov(nq,length)+1e-9*np.eye(nq))
        self.k = np.fft.fftfreq(nq,1/nq)
    def _cov(self,nq,l):
        d = (np.arange(nq)[:,None]-np.arange(nq)[None])/nq
        return sum(np.exp(-(d+i)**2/l**2) for i in range(-5,6))/sum(np.exp(-i**2/l**2) for i in range(-5,6))
    def sample(self, sigma):
        g = sigma*np.einsum('qp,cpk->cqk', self.L, self.rng.standard_normal(self.X.shape))
        dg = np.fft.ifft(2j*np.pi*self.k[None,:,None]*np.fft.fft(g,axis=1),axis=1).real
        return g, dg

def corrector_grid(offset, nphi, ntheta):
    """Loop centres/normals on a surface `offset` outside the plasma, axis along the surface normal."""
    s = surface(48, 48, offset); i = np.arange(nphi)*48//nphi; j = np.arange(ntheta)*48//ntheta
    return s.gamma()[np.ix_(i,j)].reshape(-1,3), s.unitnormal()[np.ix_(i,j)].reshape(-1,3)
