"""The beam pairing golden records (tools/kiris_altin_kayit*.sha256) match this engine.

No test compared them before 2026-12-15, so two deliberate changes left them stale without a
failing test: 682f08a (2026-12-12, symmetric beam face pairing: faces projected on their common
bisector, the long rail as reference for partial spans, no order priority between ambiguous
rail claims) changed 1,157 of the 3,000 inputs and 369 of the 400 larger-scene digests, and
e727b14 (2026-12-13, the beam end-contact list names its column-role scope) changed the other
200 whole-engine digests by one added field and one longer note. Every difference was traced
and explained before the records were rewritten (OPUS_BETA3_MOTOR_RAPORU.md). A change that
alters the pairing now fails here: rewrite a record only after its differences are explained.

The digests carry floats bit for bit, so they are compared only on the recording platform.
"""
from testler.altin_platformu import yalniz_kayit_platformunda
from tools import kiris_altin_kayit as kayit


@yalniz_kayit_platformunda
def test_esleme_islevi_3000_tohumlu_girdide_kayitla_ayni():
    assert kayit.main(["--karsilastir"]) == 0


@yalniz_kayit_platformunda
def test_hedefli_17_girdi_kayitla_ayni():
    assert kayit.main(["--ek"]) == 0


@yalniz_kayit_platformunda
def test_buyuk_200_sahne_islev_ve_motor_kayitla_ayni():
    assert kayit.main(["--buyuk"]) == 0
