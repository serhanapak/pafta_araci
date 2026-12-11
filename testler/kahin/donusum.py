"""DXF block reference transform from its reference definition (no pafta, no ezdxf).

Definition used (AutoCAD DXF Reference, INSERT group codes 10/20/30, 41/42/43,
50, 210/220/230, 44/45, 70/71 and the BLOCK base point 10/20/30; "Arbitrary
Axis Algorithm"):

A point q given in block coordinates is placed at

    W(q) = OCS_to_WCS( P + Rz(theta) (cell offset) + Rz(theta) S (q - B) )

* B is the block's base point, S = diag(xscale, yscale, zscale);
* Rz(theta) the rotation by ``rotation`` degrees about the OCS z axis;
* P the insertion point, stored in the reference's OCS;
* cell offset (column * column_spacing, row * row_spacing, 0) for a MINSERT
  (rows/columns counted from 0). The array is laid out in the reference's
  OCS and turned with the reference's rotation; the spacings are distances
  in the space the reference lives in, NOT multiplied by the reference's
  scale (AutoCAD MINSERT: "distance between rows/columns" is asked in
  drawing units after the scale and rotation of the block);
* OCS_to_WCS by the arbitrary axis algorithm: N = extrusion / |extrusion|;
  Ax = Wy x N if |Nx| < 1/64 and |Ny| < 1/64, else Wz x N; Ax normalised;
  Ay = N x Ax normalised; (x, y, z)_OCS -> x Ax + y Ay + z N.

A reference inside block D maps D's coordinates; a nested path is the
composition W_top(W_child(...(q))). Everything is a Fraction; the only
inexact numbers are the square roots of the normalisation and cos/sin of the
rotation, both taken from ``sayi`` with errors far below 1e-50.

Convention here: column vectors, ``Afin(A, t)`` maps p -> A p + t.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from testler.kahin.sayi import cos_derece, karekok_kesir, kesir, sin_derece

SIFIR = Fraction(0)
BIR = Fraction(1)


def _v(p):
    p = tuple(p) + (0,) * (3 - len(tuple(p)))
    return tuple(kesir(c) for c in p[:3])


@dataclass(frozen=True)
class Afin:
    A: tuple          # 3x3, rows
    t: tuple          # 3

    def uygula(self, p):
        p = _v(p)
        return tuple(sum((self.A[i][j] * p[j] for j in range(3)), SIFIR) + self.t[i] for i in range(3))

    def yon(self, p):
        p = _v(p)
        return tuple(sum((self.A[i][j] * p[j] for j in range(3)), SIFIR) for i in range(3))

    def sonra(self, ust: "Afin") -> "Afin":
        """ust o self: first self, then ust."""
        A = tuple(tuple(sum((ust.A[i][k] * self.A[k][j] for k in range(3)), SIFIR) for j in range(3))
                  for i in range(3))
        t = tuple(sum((ust.A[i][k] * self.t[k] for k in range(3)), SIFIR) + ust.t[i] for i in range(3))
        return Afin(A, t)

    def mutlak(self) -> "Afin":
        """Entry-wise absolute values (for forward rounding-error bounds)."""
        return Afin(tuple(tuple(abs(x) for x in r) for r in self.A), tuple(abs(x) for x in self.t))


BIRIM = Afin(((BIR, SIFIR, SIFIR), (SIFIR, BIR, SIFIR), (SIFIR, SIFIR, BIR)), (SIFIR, SIFIR, SIFIR))


def _capraz(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _birimle(u):
    n = karekok_kesir(sum(c * c for c in u))
    return tuple(c / n for c in u)


def ocs_eksenleri(ekstruzyon=(0, 0, 1)):
    """(Ax, Ay, N) of the arbitrary axis algorithm; exact for (0, 0, +-1)."""
    e = _v(ekstruzyon)
    n2 = sum(c * c for c in e)
    if n2 == 0:
        raise ValueError("sifir ekstruzyon")
    if e[0] == 0 and e[1] == 0:
        s = 1 if e[2] > 0 else -1
        N = (SIFIR, SIFIR, Fraction(s))
        # Wy x N = (Nz, 0, -Nx) = (s, 0, 0); N x Ax = (0, s*s, 0)... computed below exactly
        Ax = (Fraction(s), SIFIR, SIFIR)
        Ay = _capraz(N, Ax)
        return Ax, Ay, N
    N = _birimle(e)
    # |Nx| < 1/64 and |Ny| < 1/64, decided exactly on the unnormalised vector
    if e[0] * e[0] * 4096 < n2 and e[1] * e[1] * 4096 < n2:
        Ax = (N[2], SIFIR, -N[0])            # Wy x N
    else:
        Ax = (-N[1], N[0], SIFIR)            # Wz x N
    Ax = _birimle(Ax)
    Ay = _birimle(_capraz(N, Ax))
    return Ax, Ay, N


def ocs_wcs(ekstruzyon=(0, 0, 1)) -> Afin:
    Ax, Ay, N = ocs_eksenleri(ekstruzyon)
    A = tuple((Ax[i], Ay[i], N[i]) for i in range(3))
    return Afin(A, (SIFIR, SIFIR, SIFIR))


def insert_donusumu(insert=(0, 0, 0), olcek=(1, 1, 1), donme=0.0, ekstruzyon=(0, 0, 1),
                    taban=(0, 0, 0), hucre=(0, 0), aralik=(0, 0)) -> Afin:
    """Block coordinates -> coordinates of the space the reference lives in.

    ``hucre`` = (row, column) counted from 0, ``aralik`` = (row_spacing, column_spacing).
    """
    c, s = cos_derece(donme), sin_derece(donme)
    sx, sy, sz = _v(olcek)
    R = ((c, -s, SIFIR), (s, c, SIFIR), (SIFIR, SIFIR, BIR))
    RS = tuple((R[i][0] * sx, R[i][1] * sy, R[i][2] * sz) for i in range(3))
    O = ocs_wcs(ekstruzyon)
    yerel = Afin(RS, (SIFIR, SIFIR, SIFIR))
    satir, sutun = hucre
    rs, cs = kesir(aralik[0]), kesir(aralik[1])
    off = yerel_off = (sutun * cs, satir * rs, SIFIR)
    off = tuple(sum((R[i][j] * yerel_off[j] for j in range(3)), SIFIR) for i in range(3))
    P = _v(insert)
    B = _v(taban)
    RSB = yerel.yon(B)
    ic = Afin(RS, tuple(P[i] + off[i] - RSB[i] for i in range(3)))
    return ic.sonra(O)


def zincir(*donusumler) -> Afin:
    """Innermost first: zincir(W_child, W_parent, W_top) = W_top o W_parent o W_child."""
    m = BIRIM
    for d in donusumler:
        m = m.sonra(d)
    return m


def elips_eksenleri_kare(A2, r):
    """(major^2, minor^2) of the image of a circle of radius r under the 2x2 linear map A2.

    The image of r (cos t, sin t) is r A2 (cos t, sin t); its semi-axes are r
    times the singular values of A2, whose squares are the eigenvalues of
    A2^T A2: (T +- sqrt(T^2 - 4 D^2)) / 2 with T = ||A2||_F^2, D = det A2.
    """
    (a, b), (c, d) = ((kesir(A2[0][0]), kesir(A2[0][1])), (kesir(A2[1][0]), kesir(A2[1][1])))
    r = kesir(r)
    T = a * a + b * b + c * c + d * d
    D = a * d - b * c
    kok = karekok_kesir(T * T - 4 * D * D) if T * T != 4 * D * D else SIFIR
    return r * r * (T + kok) / 2, r * r * (T - kok) / 2


def elips_kutusu_yaricap_kare(A2, r):
    """(hx^2, hy^2): half-extents squared of the image of a circle of radius r.

    x(t) = r (a cos t + b sin t) has maximum r sqrt(a^2 + b^2) (Cauchy-Schwarz,
    attained at (cos t, sin t) = (a, b)/sqrt(a^2 + b^2)); likewise for y.
    """
    (a, b), (c, d) = ((kesir(A2[0][0]), kesir(A2[0][1])), (kesir(A2[1][0]), kesir(A2[1][1])))
    r = kesir(r)
    return r * r * (a * a + b * b), r * r * (c * c + d * d)


def elips_eksenleri_kare_vektor(u, v, r):
    """(major^2, minor^2) of the curve C + r (cos t u + sin t v) for vectors u, v in 3D.

    Same singular-value argument with the Gram matrix [[u.u, u.v], [u.v, v.v]]:
    T = |u|^2 + |v|^2, det = |u|^2 |v|^2 - (u.v)^2.
    """
    u, v, r = _v(u), _v(v), kesir(r)
    uu, vv, uv = (sum(a * b for a, b in zip(x, y)) for x, y in ((u, u), (v, v), (u, v)))
    T, D = uu + vv, uu * vv - uv * uv
    ic = T * T - 4 * D
    kok = karekok_kesir(ic) if ic > 0 else SIFIR
    return r * r * (T + kok) / 2, r * r * (T - kok) / 2
