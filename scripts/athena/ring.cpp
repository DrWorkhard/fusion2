// The ring in its metal can: state, walls and controllers come from Python through a shared file; Athena++ only moves the plasma.
#include <fcntl.h>
#include <immintrin.h>
#include <sys/mman.h>
#include <unistd.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "../athena.hpp"
#include "../athena_arrays.hpp"
#include "../bvals/bvals.hpp"
#include "../coordinates/coordinates.hpp"
#include "../eos/eos.hpp"
#include "../field/field.hpp"
#include "../hydro/hydro.hpp"
#include "../mesh/mesh.hpp"
#include "../parameter_input.hpp"

namespace {
int N1, N2, N3;
const int P = 6;
float *U, *B, *S;
double *clock_;
std::vector<char> metal, near_[3], edge_[3];
Real every, next_, lowest, coldest, fastest, gm1;
FILE *to, *from;
ParameterInput *input;
inline size_t M(int i, int j, int k) { return ((size_t)(k + P) * (N2 + 2 * P) + j + P) * (N1 + 2 * P) + i + P; }
inline size_t C(int i, int j, int k) { return ((size_t)i * N2 + j) * N3 + k; }
inline size_t F(int i, int j, int k) { return ((size_t)i * (N2 + 1) + j) * (N3 + 1) + k; }
struct At { int i, j, k; };
At start(MeshBlock *p) {
  return {(int)p->loc.lx1 * p->block_size.nx1 - p->is, (int)p->loc.lx2 * p->block_size.nx2 - p->js, (int)p->loc.lx3 * p->block_size.nx3 - p->ks};
}

void Copy(MeshBlock *p, bool in) {
  At o = start(p);
  size_t cells = (size_t)N1 * N2 * N3, faces = (size_t)(N1 + 1) * (N2 + 1) * (N3 + 1);
  AthenaArray<Real> *f[3] = {&p->pfield->b.x1f, &p->pfield->b.x2f, &p->pfield->b.x3f};
  for (int d = 0; d < 3; d++)
    for (int k = p->ks; k <= p->ke + (d == 2); k++) for (int j = p->js; j <= p->je + (d == 1); j++) for (int i = p->is; i <= p->ie + (d == 0); i++) {
      float &x = B[d * faces + F(i + o.i, j + o.j, k + o.k)];
      if (in) (*f[d])(k, j, i) = x; else x = (*f[d])(k, j, i);
    }
  const int name[5] = {IDN, IM1, IM2, IM3, IEN};
  for (int n = 0; n < 5; n++)
    for (int k = p->ks; k <= p->ke; k++) for (int j = p->js; j <= p->je; j++) for (int i = p->is; i <= p->ie; i++) {
      float &x = U[n * cells + C(i + o.i, j + o.j, k + o.k)];
      if (in) p->phydro->u(name[n], k, j, i) = x; else x = p->phydro->u(name[n], k, j, i);
    }
}

// absorbing layer, metal and the fastest wave
void Walls(MeshBlock *p, const Real time, const Real dt, const AthenaArray<Real> &w, const AthenaArray<Real> &, const AthenaArray<Real> &bcc,
           AthenaArray<Real> &u, AthenaArray<Real> &) {
  At o = start(p);
  for (int k = p->ks; k <= p->ke; k++) for (int j = p->js; j <= p->je; j++) for (int i = p->is; i <= p->ie; i++) {
    Real s = S[C(i + o.i, j + o.j, k + o.k)];
    Real b2 = SQR(bcc(IB1, k, j, i)) + SQR(bcc(IB2, k, j, i)) + SQR(bcc(IB3, k, j, i));
    if (s < 0) {
      Real r = std::max((Real)1.0, b2 / SQR(fastest));
      u(IDN, k, j, i) = r;
      u(IM1, k, j, i) = u(IM2, k, j, i) = u(IM3, k, j, i) = 0;
      u(IEN, k, j, i) = coldest / gm1 + b2 / 2;
      continue;
    }
    Real v2 = SQR(w(IVX, k, j, i)) + SQR(w(IVY, k, j, i)) + SQR(w(IVZ, k, j, i)), r = w(IDN, k, j, i);
    if (s > 0) {
      Real f = -s * dt, m = f * (2 * r - lowest);
      u(IDN, k, j, i) += f * (r - lowest);
      for (int d = 0; d < 3; d++) u(IM1 + d, k, j, i) += m * w(IVX + d, k, j, i);
      u(IEN, k, j, i) += f * ((w(IPR, k, j, i) - coldest) / gm1 + 0.5 * v2 * (3 * r - lowest));
    }
    Real missing = std::max((b2 + (gm1 + 1) * w(IPR, k, j, i)) / SQR(fastest), lowest) - u(IDN, k, j, i);
    if (missing > 0) {
      u(IDN, k, j, i) += missing;
      for (int d = 0; d < 3; d++) u(IM1 + d, k, j, i) += missing * w(IVX + d, k, j, i);
      u(IEN, k, j, i) += missing * v2 / 2;
    }
  }
}
}  // namespace

// value at the face right of the middle one of five cells: fifth order (WENO-Z), without the switches of PPM that turn rounding errors into noise
static inline Real Smooth(Real a, Real b, Real c, Real d, Real e) {
  const Real s0 = 13. / 12 * SQR(a - 2 * b + c) + 0.25 * SQR(a - 4 * b + 3 * c), s1 = 13. / 12 * SQR(b - 2 * c + d) + 0.25 * SQR(b - d);
  const Real s2 = 13. / 12 * SQR(c - 2 * d + e) + 0.25 * SQR(3 * c - 4 * d + e), t = std::abs(s0 - s2), tiny = 1e-10;
  const Real w0 = 0.1 * (1 + SQR(t / (s0 + tiny))), w1 = 0.6 * (1 + SQR(t / (s1 + tiny))), w2 = 0.3 * (1 + SQR(t / (s2 + tiny)));
  return (w0 * (2 * a - 7 * b + 11 * c) + w1 * (-b + 5 * c + 2 * d) + w2 * (2 * c + 5 * d - e)) / (6 * (w0 + w1 + w2));
}

void MirrorAtMetal(MeshBlock *p, int dir, int k, int j, int il, int iu, AthenaArray<Real> &w, AthenaArray<Real> &bcc, AthenaArray<Real> &wl, AthenaArray<Real> &wr, int order) {
  At o = start(p);
  const int a = dir == 0, b = dir == 1, c = dir == 2, t1 = (dir + 1) % 3, t2 = (dir + 2) % 3;
  for (int i = il; i <= iu; i++) {
    const int x = i + o.i, y = j + o.j, z = k + o.k;
    if (!near_[dir][M(x, y, z)]) {
      if (order > 1) for (int n = 0; n < NWAVE; n++) {
        Real q[6];
        for (int m = 0; m < 6; m++) {
          const int kk = k + (m - 3) * c, jj = j + (m - 3) * b, ii = i + (m - 3) * a;
          q[m] = n < NHYDRO ? w(n, kk, jj, ii) : bcc(IB1 + (n == IBY ? t1 : t2), kk, jj, ii);
        }
        wl(n, i) = Smooth(q[0], q[1], q[2], q[3], q[4]);
        wr(n, i) = Smooth(q[5], q[4], q[3], q[2], q[1]);
        if (n == IDN || n == IPR) wl(n, i) = std::max(wl(n, i), (Real)0.3 * q[2]), wr(n, i) = std::max(wr(n, i), (Real)0.3 * q[3]);
      }
      continue;
    }
    bool L = metal[M(x - a, y - b, z - c)], R = metal[M(x, y, z)];
    if (L && R) continue;
    bool LL = metal[M(x - 2 * a, y - 2 * b, z - 2 * c)], RR = metal[M(x + a, y + b, z + c)];
    // near the metal take a line through three cells
    auto line = [&](int m, AthenaArray<Real> &to, Real side) {  // m: steps from the cell right of the face
      auto at = [&](int n, int q) {
        const int kk = k + q * c, jj = j + q * b, ii = i + q * a;
        return n < NHYDRO ? w(n, kk, jj, ii) : bcc(IB1 + (n == IBY ? t1 : t2), kk, jj, ii);
      };
      for (int n = 0; n < NWAVE; n++) {
        Real u = at(n, m) - at(n, m - 1), v = at(n, m + 1) - at(n, m);
        to(n, i) = at(n, m) + side * (u * v > 0 ? u * v / (u + v) : 0);
      }
    };
    if (order > 1 && !L && !LL && !R) line(-1, wl, 1);
    if (order > 1 && !R && !RR && !L) line(0, wr, -1);
    if (!L && (R || LL)) {
      for (int n = 0; n < NHYDRO; n++) wl(n, i) = w(n, k - c, j - b, i - a);
      wl(IBY, i) = bcc(IB1 + t1, k - c, j - b, i - a);
      wl(IBZ, i) = bcc(IB1 + t2, k - c, j - b, i - a);
    }
    if (!R && (L || RR)) {
      for (int n = 0; n < NHYDRO; n++) wr(n, i) = w(n, k, j, i);
      wr(IBY, i) = bcc(IB1 + t1, k, j, i);
      wr(IBZ, i) = bcc(IB1 + t2, k, j, i);
    }
    if (R) { for (int n = 0; n < NWAVE; n++) wr(n, i) = wl(n, i); for (int q = 0; q < 3; q++) wr(IVX + q, i) *= -1; }  // at rest at the metal, where field lines enter
    if (L) { for (int n = 0; n < NWAVE; n++) wl(n, i) = wr(n, i); for (int q = 0; q < 3; q++) wl(IVX + q, i) *= -1; }
  }
}

void StillInMetal(MeshBlock *p, EdgeField &e) {
  At o = start(p);
  for (int k = p->ks; k <= p->ke + 1; k++) for (int j = p->js; j <= p->je + 1; j++) for (int i = p->is; i <= p->ie + 1; i++) {
    const int x = i + o.i, y = j + o.j, z = k + o.k;
    const size_t q = M(x, y, z);
    if (i <= p->ie && edge_[0][q]) e.x1e(k, j, i) = 0;
    if (j <= p->je && edge_[1][q]) e.x2e(k, j, i) = 0;
    if (k <= p->ke && edge_[2][q]) e.x3e(k, j, i) = 0;
  }
}

void Mesh::InitUserMeshData(ParameterInput *pin) {
  input = pin;
  N1 = mesh_size.nx1; N2 = mesh_size.nx2; N3 = mesh_size.nx3;
  every = pin->GetReal("problem", "every");
  fastest = pin->GetReal("problem", "fastest");
  lowest = pin->GetReal("hydro", "dfloor");
  coldest = pin->GetReal("hydro", "pfloor");
  gm1 = pin->GetReal("hydro", "gamma") - 1;
  next_ = every;
  std::string name = pin->GetString("problem", "shared");
  size_t cells = (size_t)N1 * N2 * N3, faces = (size_t)(N1 + 1) * (N2 + 1) * (N3 + 1);
  int fd = open(name.c_str(), O_RDWR);
  void *all = mmap(nullptr, 8 + 4 * (6 * cells + 3 * faces), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
  if (fd < 0 || all == MAP_FAILED) { std::perror("shared file"); std::exit(1); }
  clock_ = (double *)all; U = (float *)(clock_ + 1); B = U + 5 * cells; S = B + 3 * faces;
  metal.assign((size_t)(N1 + 2 * P) * (N2 + 2 * P) * (N3 + 2 * P), 1);
  for (int i = 0; i < N1; i++) for (int j = 0; j < N2; j++) for (int k = 0; k < N3; k++) metal[M(i, j, k)] = S[C(i, j, k)] < 0;
  const size_t one[3] = {1, (size_t)(N1 + 2 * P), (size_t)(N1 + 2 * P) * (N2 + 2 * P)};
  for (int d = 0; d < 3; d++) {
    near_[d].assign(metal.size(), 1);
    edge_[d].assign(metal.size(), 1);
    const size_t a = one[d], b = one[(d + 1) % 3], c = one[(d + 2) % 3];
    for (size_t q = 3 * one[2]; q < metal.size() - 2 * one[2]; q++) {
      near_[d][q] = metal[q] || metal[q - a] || metal[q - 2 * a] || metal[q + a] || metal[q - 3 * a] || metal[q + 2 * a];
      edge_[d][q] = metal[q] || metal[q - b] || metal[q - c] || metal[q - b - c];
    }
  }
  to = fopen((name + ".done").c_str(), "w");
  from = fopen((name + ".go").c_str(), "r");
  _mm_setcsr(_mm_getcsr() | 0x8040);  // tiny numbers are zero
#pragma omp parallel num_threads(GetNumMeshThreads())
  _mm_setcsr(_mm_getcsr() | 0x8040);
  EnrollUserExplicitSourceFunction(Walls);
}

void MeshBlock::ProblemGenerator(ParameterInput *pin) { Copy(this, true); }

void Mesh::UserWorkInLoop() {
  if (time + dt < next_ - 1e-9) return;
  *clock_ = time + dt;
#pragma omp parallel for
  for (int n = 0; n < nblocal; n++) Copy(my_blocks(n), false);
  fputc('d', to); fflush(to);
  if (fgetc(from) != 'g') std::exit(0);
#pragma omp parallel for
  for (int n = 0; n < nblocal; n++) Copy(my_blocks(n), true);
  Initialize(1, input);
  next_ += every;
}
