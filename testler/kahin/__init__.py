"""Independent mathematical oracle for the geometry layer (EXPERIMENT, not released).

Nothing here imports ``pafta`` or ezdxf's math. Every routine works on exact
rationals (``fractions.Fraction``; a float converts to a Fraction exactly) or,
where a square root, sine or cosine is unavoidable, on ``decimal.Decimal`` with
``HASSASIYET`` significant digits and its own Newton / Taylor routines whose
error bounds are stated in ``sayi``.

Modules:

* ``sayi``    exact/decimal number helpers: Newton square root, pi (Machin),
              sine/cosine of degrees (Taylor with remainder bound), ULP.
* ``duzlem``  plane geometry on Fractions: orientation, point/segment and
              segment/segment squared distance, segment intersection, line
              intersection point, parallelism and angle tests, interval
              overlap, polygon area/orientation, exact point-in-polygon with a
              boundary class, segment against closed box, box against a simple
              polygon (inside/outside/partial) with its clearance.
* ``donusum`` the DXF INSERT transform from its reference definition
              (arbitrary axis algorithm, base point, scale, rotation,
              insertion point, MINSERT cell offsets), nested composition,
              circle under an affine map -> ellipse parameters.

Synthetic oracle agreement is not engineering accuracy on real drawings.
"""
