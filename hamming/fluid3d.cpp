// Solver behind fluid3d.py: piecewise linear reconstruction, HLLD fluxes (Miyoshi and Kusano 2005), constrained transport with the
// edge fields of Gardiner and Stone (2005), two-stage Runge-Kutta step. Single precision, OpenMP, vectorised along z.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <cstddef>
typedef float R;
static inline int mx3(int a, int b) { return a > b ? a : b; }
static inline int mn3(int a, int b) { return a < b ? a : b; }
static const int G = 2;
static inline R mx2(R a, R b) { return a > b ? a : b; }
static inline R mn2(R a, R b) { return a < b ? a : b; }
struct S {
  int n[3], m[3];
  size_t N, st[3];
  R h, gam, rf, pf, vamax;
  std::vector<R> U[5], b[3], W[8], F[3][5], Ef[3][2], Ee[3], U0[5], b0[3];
  std::vector<R> sink;
  std::vector<char> metal;
  std::vector<R> Em[3], Er[3], held[3];  // 0 on edges at metal; resistivity of the metal there; field its coils hold
  R resist;
};
static inline size_t ID(const S& s, int i, int j, int k) { return ((size_t)(i + G) * s.m[1] + (j + G)) * s.m[2] + (k + G); }
// Ghost cells: a conductor lets no electric field along its surface, so the plasma is at rest there wherever field lines enter.
static void bc(S& s) {
  for (int d = 0; d < 3; d++) {
    int a = (d + 1) % 3, c = (d + 2) % 3;
#pragma omp parallel for
    for (int u = -G; u < s.n[a] + G; u++)
      for (int v = -G; v < s.n[c] + G; v++)
        for (int g = 0; g < G; g++)
          for (int side = 0; side < 2; side++) {
            int x[3];
            x[a] = u;
            x[c] = v;
            x[d] = side ? s.n[d] + g : -1 - g;
            size_t q = ID(s, x[0], x[1], x[2]);
            x[d] = side ? s.n[d] - 1 - g : g;
            size_t p = ID(s, x[0], x[1], x[2]);
            for (int w = 0; w < 8; w++) s.W[w][q] = s.W[w][p] * (w >= 1 && w <= 3 ? -1.f : 1.f);
          }
  }
}
static void prim(S& s) {
  R*__restrict U0=s.U[0].data(),*__restrict U1=s.U[1].data(),*__restrict U2=s.U[2].data(),*__restrict U3=s.U[3].data(),*__restrict U4=s.U[4].data();
  R* __restrict W[8];
  for (int m = 0; m < 8; m++) W[m] = s.W[m].data();
  R* __restrict W0 = W[0], * __restrict W1 = W[1], * __restrict W2 = W[2], * __restrict W3 = W[3], * __restrict W4 = W[4], * __restrict W5 = W[5], * __restrict W6 = W[6], * __restrict W7 = W[7];
  const R *b0 = s.b[0].data(), *b1 = s.b[1].data(), *b2_ = s.b[2].data();
  const size_t s0 = s.st[0], s1 = s.st[1];
  const R rf = s.rf, pf = s.pf, g1 = s.gam - 1, iva = 1 / (s.vamax * s.vamax);
#pragma omp parallel for
  for (int i = 0; i < s.n[0]; i++)
    for (int j = 0; j < s.n[1]; j++) {
      size_t q = ID(s, i, j, 0);
#pragma omp simd
      for (int k = 0; k < s.n[2]; k++) {
        size_t p = q + k;
        R r = mx2(U0[p], rf);
        R f = 1.f / r;
        R bx = .5f * (b0[p] + b0[p + s0]), by = .5f * (b1[p] + b1[p + s1]), bz = .5f * (b2_[p] + b2_[p + 1]);
        R b2 = bx * bx + by * by + bz * bz;
        r = mx2(r, b2 * iva);
        f = 1.f / r;
        R vx = U1[p] * f, vy = U2[p] * f, vz = U3[p] * f;
        R pr = g1 * (U4[p] - .5f * r * (vx * vx + vy * vy + vz * vz) - .5f * b2);
        pr = mx2(pr, pf);
        U0[p] = r;
        U4[p] = pr / g1 + .5f * r * (vx * vx + vy * vy + vz * vz) + .5f * b2;
        W0[p] = r;
        W1[p] = vx;
        W2[p] = vy;
        W3[p] = vz;
        W4[p] = pr;
        W5[p] = bx;
        W6[p] = by;
        W7[p] = bz;
      }
    }
  bc(s);
}
static inline R sl(R a, R b) {
  R c = a * b;
  return c > 0 ? 2 * c / (a + b) : 0.f;
}
#define NP 272
#if defined(__AVX512F__)
#include <immintrin.h>
enum { VW = 16 };
#else
enum { VW = 4 };
#endif
typedef float V __attribute__((vector_size(VW * 4)));
typedef int M __attribute__((vector_size(VW * 4)));
static inline V LD(const R* p) {
  V v;
  memcpy(&v, p, sizeof v);
  return v;
}
static inline void SD(R* p, V v) { memcpy(p, &v, sizeof v); }
static inline V VX(V a, V b) { return a > b ? a : b; }
static inline V VN(V a, V b) { return a < b ? a : b; }
static inline V VA(V a) { return a > 0.f ? a : -a; }
#if defined(__AVX512F__)
static inline V VS(V a) { return (V)_mm512_sqrt_ps((__m512)a); }
#else
static inline V VS(V a) {
  V r;
  for (int i = 0; i < VW; i++) r[i] = sqrtf(a[i]);
  return r;
}
#endif
static void hlld(int n, R gam, R q[2][8][NP], const R* bn, R f[7][NP]) {  // q: rho vn v1 v2 p b1 b2
  const V Z = {}, O = Z + 1.f;
  for (int i = 0; i < n; i += VW) {
    V Bn = LD(bn + i), B2 = Bn * Bn;
    const float e = 1e-6f;
    V rl = LD(&q[0][0][i]), ul = LD(&q[0][1][i]), vl = LD(&q[0][2][i]), wl = LD(&q[0][3][i]), pl = LD(&q[0][4][i]),
      yl = LD(&q[0][5][i]), zl = LD(&q[0][6][i]);
    V rr = LD(&q[1][0][i]), ur = LD(&q[1][1][i]), vr = LD(&q[1][2][i]), wr = LD(&q[1][3][i]), pr = LD(&q[1][4][i]),
      yr = LD(&q[1][5][i]), zr = LD(&q[1][6][i]);
    V al = gam * pl, ar = gam * pr, bl = B2 + yl * yl + zl * zl, br = B2 + yr * yr + zr * zr;
    V cl = VS(.5f * (al + bl + VS(VX((al + bl) * (al + bl) - 4 * al * B2, Z))) / rl),
      cr = VS(.5f * (ar + br + VS(VX((ar + br) * (ar + br) - 4 * ar * B2, Z))) / rr);
    V cm = VX(cl, cr), sL = VN(ul, ur) - cm, sR = VX(ul, ur) + cm;
    V Pl = pl + .5f * bl, Pr = pr + .5f * br;
    V El = pl / (gam - 1) + .5f * rl * (ul * ul + vl * vl + wl * wl) + .5f * bl,
      Er = pr / (gam - 1) + .5f * rr * (ur * ur + vr * vr + wr * wr) + .5f * br;
    V dl = (sL - ul) * rl, dr = (sR - ur) * rr, den = O / (dr - dl);
    V sM = (dr * ur - dl * ul - Pr + Pl) * den, Pt = (dr * Pl - dl * Pr + rl * rr * (sR - ur) * (sL - ul) * (ur - ul)) * den;
    V rls = dl / (sL - sM), rrs = dr / (sR - sM);
    V ql = VS(rls), qr = VS(rrs);
    V sLs = sM - VA(Bn) / ql, sRs = sM + VA(Bn) / qr;
    // star states
    V tl = dl * (sL - sM) - B2, tr = dr * (sR - sM) - B2;
    M gl = VA(tl) > e * Pt, gr = VA(tr) > e * Pt;
    V il = gl ? 1.f / tl : Z, ir = gr ? 1.f / tr : Z;
    V fl = Bn * (sM - ul) * il, fr = Bn * (sM - ur) * ir;
    V hl = gl ? (dl * (sL - ul) - B2) * il : O, hr = gr ? (dr * (sR - ur) - B2) * ir : O;
    V vls = vl - yl * fl, wls = wl - zl * fl, vrs = vr - yr * fr, wrs = wr - zr * fr, yls = yl * hl, zls = zl * hl, yrs = yr * hr,
      zrs = zr * hr;
    V dbl = ul * Bn + vl * yl + wl * zl, dbr = ur * Bn + vr * yr + wr * zr, dls = sM * Bn + vls * yls + wls * zls,
      drs = sM * Bn + vrs * yrs + wrs * zrs;
    V Els = ((sL - ul) * El - Pl * ul + Pt * sM + Bn * (dbl - dls)) / (sL - sM),
      Ers = ((sR - ur) * Er - Pr * ur + Pt * sM + Bn * (dbr - drs)) / (sR - sM);
    V sg = Bn > 0.f ? O : -O, iq = O / (ql + qr);
    V vd = (ql * vls + qr * vrs + (yrs - yls) * sg) * iq, wd = (ql * wls + qr * wrs + (zrs - zls) * sg) * iq,
      yd = (ql * yrs + qr * yls + ql * qr * (vrs - vls) * sg) * iq, zd = (ql * zrs + qr * zls + ql * qr * (wrs - wls) * sg) * iq;
    V dd = sM * Bn + vd * yd + wd * zd;
    V Eld = Els - ql * (dls - dd) * sg, Erd = Ers + qr * (drs - dd) * sg;
    M L = sM >= 0.f;  // side
    V r = L ? rl : rr, u = L ? ul : ur, v = L ? vl : vr, w = L ? wl : wr, Pp = L ? Pl : Pr, y = L ? yl : yr, z = L ? zl : zr,
      E = L ? El : Er, db = L ? dbl : dbr;
    V F0 = r * u, F1 = r * u * u + Pp - B2, F2 = r * u * v - Bn * y, F3 = r * u * w - Bn * z, F4 = (E + Pp) * u - Bn * db,
      F5 = u * y - v * Bn, F6 = u * z - w * Bn;
    V sO = L ? sL : sR, sS = L ? sLs : sRs;
    M st = L ? (sL < 0.f) : (sR > 0.f), ds = L ? (sLs < 0.f) : (sRs > 0.f);
    V a = st ? sO : Z, c = (st & ds) ? sS : Z;
    V rs = L ? rls : rrs, vs = L ? vls : vrs, ws = L ? wls : wrs, ys = L ? yls : yrs, zs = L ? zls : zrs, Es = L ? Els : Ers,
      Ed = L ? Eld : Erd;
    SD(&f[0][i], F0 + a * (rs - r));
    SD(&f[1][i], F1 + a * (rs * sM - r * u));
    SD(&f[2][i], F2 + a * (rs * vs - r * v) + c * rs * (vd - vs));
    SD(&f[3][i], F3 + a * (rs * ws - r * w) + c * rs * (wd - ws));
    SD(&f[4][i], F4 + a * (Es - E) + c * (Ed - Es));
    SD(&f[5][i], F5 + a * (ys - y) + c * (yd - ys));
    SD(&f[6][i], F6 + a * (zs - z) + c * (zd - zs));
  }
}
static void flux(S& s) {
  for (int d = 0; d < 3; d++) {
    int a = (d + 1) % 3, c = (d + 2) % 3;
    int n = s.n[d];
    size_t sd = s.st[d];
    int map[7] = {0, 1 + d, 1 + a, 1 + c, 4, 5 + a, 5 + c};
    int lo[3] = {-1, -1, -1}, hi[3] = {s.n[0] + 1, s.n[1] + 1, s.n[2] + 1};
    lo[d] = 0;  // faces 0..n in d, cells -1..n across
#pragma omp parallel for schedule(static)
    for (int i = lo[0]; i < hi[0]; i++)
      for (int j = lo[1]; j < hi[1]; j++) {
        alignas(64) R w[2][8][NP], bn[NP], f[7][NP];
        int nk = hi[2] - lo[2];
        size_t o = ID(s, i, j, lo[2]);
        int ci = d == 0 ? i : mn3(mx3(i, 0), s.n[0] - 1), cj = d == 1 ? j : mn3(mx3(j, 0), s.n[1] - 1);
        {
          const R* p = &s.b[d][ID(s, ci, cj, lo[2])];
          for (int k = 0; k < nk; k++) bn[k] = p[k];
          if (d != 2) {
            bn[0] = bn[1];
            bn[nk - 1] = bn[nk - 2];
          }
        }
        for (int m = 0; m < 7; m++) {
          const R* p = &s.W[map[m]][o];
          R* __restrict wl = w[0][m], * __restrict wr = w[1][m];
#pragma omp simd
          for (int k = 0; k < nk; k++) {
            R A = p[k - (ptrdiff_t)(2 * sd)], B = p[k - (ptrdiff_t)sd], C = p[k], D = p[k + sd];
            wl[k] = B + .5f * sl(B - A, C - B);
            wr[k] = C - .5f * sl(C - B, D - C);
          }
          for (int k = nk; k < nk + 16; k++) wl[k] = wr[k] = 1;
        }
        for (int k = nk; k < nk + 16; k++) bn[k] = 1;
        if (!s.metal.empty()) {  // the same at metal inside the box: mirror the plasma cell, no slopes across the surface
          const char* t = &s.metal[o];
          for (int k = 0; k < nk; k++) {
            bool A = t[k - (ptrdiff_t)(2 * sd)], B = t[k - (ptrdiff_t)sd], C = t[k], D = t[k + sd];
            if (!(A | B | C | D) || (B && C)) continue;
            for (int m = 0; m < 7; m++) {
              const R* p = &s.W[map[m]][o + k];
              R turn = m >= 1 && m <= 3 ? -1.f : 1.f;
              if (B) {
                w[0][m][k] = turn * p[0];
                w[1][m][k] = p[0];
              } else if (C) {
                w[0][m][k] = p[-(ptrdiff_t)sd];
                w[1][m][k] = turn * p[-(ptrdiff_t)sd];
              } else {
                if (A) w[0][m][k] = p[-(ptrdiff_t)sd];
                if (D) w[1][m][k] = p[0];
              }
            }
          }
        }
        hlld(nk, s.gam, w, bn, f);
        for (int m = 0; m < 5; m++) memcpy(&s.F[d][map[m]][o], f[m], nk * sizeof(R));
        memcpy(&s.Ef[d][0][o], f[6], nk * sizeof(R));
        R* p2 = &s.Ef[d][1][o];
        for (int k = 0; k < nk; k++) p2[k] = -f[5][k];
      }
  }
  // edge fields: E_c on edges between directions d=(c+1)%3 and a=(c+2)%3
  for (int c = 0; c < 3; c++) {
    int d = (c + 1) % 3, a = (c + 2) % 3;
    size_t sd = s.st[d], sa = s.st[a];  // face d: a=(d+1)%3 -> E_c is Ef[d][1]; face a: (a+1)%3=c -> E_c is Ef[a][0]
    const R *W1 = s.W[1 + d].data(), *W2 = s.W[1 + a].data(), *B1 = s.W[5 + d].data(), *B2 = s.W[5 + a].data();
    const R *e1 = s.Ef[d][1].data(), *e2 = s.Ef[a][0].data();
    R* E = s.Ee[c].data();
    int hi[3];
    hi[c] = s.n[c];
    hi[d] = s.n[d] + 1;
    hi[a] = s.n[a] + 1;
#pragma omp parallel for
    for (int i = 0; i < hi[0]; i++)
      for (int j = 0; j < hi[1]; j++) {
        size_t q = ID(s, i, j, 0);
#pragma omp simd
        for (int k = 0; k < hi[2]; k++) {
          size_t p = q + k;
#define EC(z) (-(W1[z] * B2[z] - W2[z] * B1[z]))
          E[p] = .5f * (e1[p] + e1[p - sa] + e2[p] + e2[p - sd]) - .25f * (EC(p) + EC(p - sd) + EC(p - sa) + EC(p - sd - sa));
        }
      }
    if (!s.Em[c].empty()) {
      const R* M_ = s.Em[c].data();
#pragma omp parallel for
      for (int i = 0; i < hi[0]; i++)
        for (int j = 0; j < hi[1]; j++) {
          size_t q = ID(s, i, j, 0);
          for (int k = 0; k < hi[2]; k++) E[q + k] *= M_[q + k];
        }
      if (s.resist > 0) {  // in metal the electric field is resistivity times the current beyond that of the coils
        const R *Z = s.Er[c].data(), *Ba = s.b[a].data(), *Bd = s.b[d].data(), *Ha = s.held[a].data(), *Hd = s.held[d].data();
#pragma omp parallel for
        for (int i = 0; i < hi[0]; i++)
          for (int j = 0; j < hi[1]; j++) {
            size_t q = ID(s, i, j, 0);
            for (int k = 0; k < hi[2]; k++) {
              size_t p = q + k;
              E[p] += Z[p] / s.h * ((Ba[p] - Ha[p]) - (Ba[p - sd] - Ha[p - sd]) - (Bd[p] - Hd[p]) + (Bd[p - sa] - Hd[p - sa]));
            }
          }
      }
    }
    // perfectly conducting wall: tangential E = 0
    for (int w = 0; w < 2; w++) {
      int dd = w ? d : a;
      int oo = w ? a : d;
      for (int side = 0; side < 2; side++)
        for (int u = 0; u < hi[c]; u++)
          for (int v = 0; v < hi[oo]; v++) {
            int x[3];
            x[c] = u;
            x[oo] = v;
            x[dd] = side ? s.n[dd] : 0;
            E[ID(s, x[0], x[1], x[2])] = 0;
          }
    }
  }
}
static void add(S& s, R dt) {
  R l = dt / s.h;
#pragma omp parallel for
  for (int i = 0; i < s.n[0]; i++)
    for (int j = 0; j < s.n[1]; j++) {
      size_t q = ID(s, i, j, 0);
      for (int m = 0; m < 5; m++) {
        R* u = s.U[m].data();
        const R *fx = s.F[0][m].data(), *fy = s.F[1][m].data(), *fz = s.F[2][m].data();
#pragma omp simd
        for (int k = 0; k < s.n[2]; k++) {
          size_t p = q + k;
          u[p] -= l * (fx[p + s.st[0]] - fx[p] + fy[p + s.st[1]] - fy[p] + fz[p + 1] - fz[p]);
        }
      }
    }
  for (int d = 0; d < 3; d++) {
    int a = (d + 1) % 3, c = (d + 2) % 3;
    size_t sa = s.st[a], sc = s.st[c];
    int hi[3] = {s.n[0], s.n[1], s.n[2]};
    hi[d]++;
    R* b = s.b[d].data();
    const R *Ea = s.Ee[a].data(), *Ec = s.Ee[c].data();
#pragma omp parallel for
    for (int i = 0; i < hi[0]; i++)
      for (int j = 0; j < hi[1]; j++) {
        size_t q = ID(s, i, j, 0);
#pragma omp simd
        for (int k = 0; k < hi[2]; k++) {
          size_t p = q + k;
          b[p] -= l * ((Ec[p + sa] - Ec[p]) - (Ea[p + sc] - Ea[p]));
        }
      }
  }
}
static R dtmax(S& s, R cfl) {
  R mx = 0;
#pragma omp parallel for reduction(max : mx)
  for (int i = 0; i < s.n[0]; i++)
    for (int j = 0; j < s.n[1]; j++) {
      size_t q = ID(s, i, j, 0);
#pragma omp simd reduction(max : mx)
      for (int k = 0; k < s.n[2]; k++) {
        size_t p = q + k;
        R b2 = s.W[5][p] * s.W[5][p] + s.W[6][p] * s.W[6][p] + s.W[7][p] * s.W[7][p];
        R c = sqrtf((s.gam * s.W[4][p] + b2) / s.W[0][p]);
        mx = mx2(mx, 3 * c + fabsf(s.W[1][p]) + fabsf(s.W[2][p]) + fabsf(s.W[3][p]));
      }
    }
  return std::min(cfl * 3 * s.h / mx, s.resist > 0 ? s.h * s.h / (8 * s.resist) : 1e9f);
}
extern "C" int run(int nx, int ny, int nz, R h, R gam, R rf, R pf, R vamax, R cfl, R t1, int maxstep, R* U, R* b, const R* sink,
                   const R* eta, const R* held, R* tout) {  // U: 5 x nx x ny x nz conserved; b: 3 face arrays of (nx+1)(ny+1)(nz+1)
  S s;
  int n[3] = {nx, ny, nz};
  for (int d = 0; d < 3; d++) {
    s.n[d] = n[d];
    s.m[d] = n[d] + 2 * G + 1;
  }
  s.st[0] = (size_t)s.m[1] * s.m[2];
  s.st[1] = s.m[2];
  s.st[2] = 1;
  s.N = s.st[0] * s.m[0];
  s.h = h;
  s.gam = gam;
  s.rf = rf;
  s.pf = pf;
  s.vamax = vamax;
  s.resist = 0;
  for (size_t q = 0; q < (size_t)nx * ny * nz; q++)
    if (sink[q] < 0) s.resist = std::max(s.resist, eta[q]);
  for (int m = 0; m < 5; m++) {
    s.U[m].assign(s.N, 0);
    s.U0[m].assign(s.N, 0);
    for (int d = 0; d < 3; d++) s.F[d][m].assign(s.N, 0);
  }
  for (int m = 0; m < 8; m++) s.W[m].assign(s.N, 1.f);
  for (int d = 0; d < 3; d++) {
    s.b[d].assign(s.N, 0);
    s.b0[d].assign(s.N, 0);
    s.held[d].assign(s.N, 0);
    s.Ee[d].assign(s.N, 0);
    s.Ef[d][0].assign(s.N, 0);
    s.Ef[d][1].assign(s.N, 0);
  }
  auto io = [&](bool in) {
    for (int i = 0; i <= nx; i++)
      for (int j = 0; j <= ny; j++)
        for (int k = 0; k <= nz; k++) {
          size_t p = ID(s, i, j, k);
          size_t q = ((size_t)i * (ny + 1) + j) * (nz + 1) + k;
          size_t Q = (size_t)(nx + 1) * (ny + 1) * (nz + 1);
          for (int d = 0; d < 3; d++) {
            if (in) {
              s.b[d][p] = b[d * Q + q];
              s.held[d][p] = held[d * Q + q];
            } else
              b[d * Q + q] = s.b[d][p];
          }
          if (i < nx && j < ny && k < nz) {
            size_t c = ((size_t)i * ny + j) * nz + k, C = (size_t)nx * ny * nz;
            for (int m = 0; m < 5; m++) {
              if (in)
                s.U[m][p] = U[m * C + c];
              else
                U[m * C + c] = s.U[m][p];
            }
          }
        }
  };
  io(true);
  {
    bool any = false;
    for (size_t q = 0; q < (size_t)nx * ny * nz; q++) any |= sink[q] < 0;
    if (any) {
      s.metal.assign(s.N, 0);
      for (int i = 0; i < nx; i++)
        for (int j = 0; j < ny; j++)
          for (int k = 0; k < nz; k++) s.metal[ID(s, i, j, k)] = sink[((size_t)i * ny + j) * nz + k] < 0;
      for (int c = 0; c < 3; c++) {
        s.Em[c].assign(s.N, 1.f);
        s.Er[c].assign(s.N, 0.f);
        int d = (c + 1) % 3, a = (c + 2) % 3;
        for (int i = 0; i <= nx; i++)
          for (int j = 0; j <= ny; j++)
            for (int k = 0; k <= nz; k++) {
              int metal = 0;
              size_t p = ID(s, i, j, k);
              for (int u = 0; u < 2; u++)
                for (int v = 0; v < 2; v++) {
                  int x[3] = {i, j, k};
                  x[d] -= u;
                  x[a] -= v;
                  if (x[0] < 0 || x[1] < 0 || x[2] < 0 || x[0] >= nx || x[1] >= ny || x[2] >= nz) continue;
                  size_t o = ((size_t)x[0] * ny + x[1]) * nz + x[2];
                  if (sink[o] >= 0) continue;
                  s.Em[c][p] = 0;
                  s.Er[c][p] += eta[o];
                  metal++;
                }
              if (metal) s.Er[c][p] /= metal;
            }
      }
    }
  }
  prim(s);
  R t = 0;
  int it = 0;
  for (; it < maxstep && t < t1; it++) {
    R dt = std::min(dtmax(s, cfl), t1 - t);
    if (!(dt > 1e-6f)) break;

#pragma omp parallel for
    for (int i = 0; i < s.m[0]; i++) {
      size_t q = i * s.st[0];
      for (int m = 0; m < 5; m++) memcpy(&s.U0[m][q], &s.U[m][q], s.st[0] * sizeof(R));
      for (int d = 0; d < 3; d++) memcpy(&s.b0[d][q], &s.b[d][q], s.st[0] * sizeof(R));
    }

    flux(s);
    add(s, dt);
    prim(s);
    flux(s);
    add(s, dt);
#pragma omp parallel for
    for (int i = 0; i <= nx; i++)
      for (int j = 0; j <= ny; j++) {
        size_t q = ID(s, i, j, 0);
        for (int m = 0; m < 5; m++) {
          R* x = &s.U[m][q];
          const R* y = &s.U0[m][q];
          for (int k = 0; k <= nz; k++) x[k] = .5f * (x[k] + y[k]);
        }
        for (int d = 0; d < 3; d++) {
          R* x = &s.b[d][q];
          const R* y = &s.b0[d][q];
          for (int k = 0; k <= nz; k++) x[k] = .5f * (x[k] + y[k]);
        }
      }
    prim(s);
#pragma omp parallel for
    for (int i = 0; i < nx; i++)
      for (int j = 0; j < ny; j++)
        for (int k = 0; k < nz; k++) {
          R z = fabsf(sink[((size_t)i * ny + j) * nz + k]);
          if (z > 0) {
            size_t p = ID(s, i, j, k);
            R f = expf(-z * dt);
            R r = rf + (s.W[0][p] - rf) * f;
            if (r < rf) r = rf;
            R pr = pf + (s.W[4][p] - pf) * f;
            R e = pr / (gam - 1) + .5f * (s.W[5][p] * s.W[5][p] + s.W[6][p] * s.W[6][p] + s.W[7][p] * s.W[7][p]);
            for (int m = 0; m < 3; m++) {
              R v = s.W[1 + m][p] * f;
              s.U[1 + m][p] = r * v;
              e += .5f * r * v * v;
            }
            s.U[0][p] = r;
            s.U[4][p] = e;
          }
        }
    prim(s);
    t += dt;
  }
  io(false);
  *tout = t;
  return it;
}
