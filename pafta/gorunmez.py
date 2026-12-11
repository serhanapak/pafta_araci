"""Entities with the DXF invisible flag are not part of the drawing the user sees (docs section 84.1).

Group code 60 = 1 hides one entity. Such an entity was read like any other, so
a hidden column outline was counted as a column. ``gorunmezleri_ayir`` takes
every entity whose flag is exactly 1 out of the model space and out of the
block definitions for the time of the analysis, and keeps a record of each for
the report. A hidden block reference goes with everything it shows; a hidden
entity inside a block definition is hidden in every reference of that block.

Nothing is deleted: the entities stay in the document's database and
``geri_koy`` links them back before an output file is written, so the output
holds everything the source did. Layer visibility (off/frozen) is a different
mechanism and is not touched here. An entity whose flag cannot be read is left
in place: only a confirmed flag excludes.
"""
from __future__ import annotations

from collections import Counter

KAYIT_SINIRI = 1000


def _gorunmez_mi(entity) -> bool:
    try:
        return int(entity.dxf.get("invisible", 0) or 0) == 1
    except (AttributeError, TypeError, ValueError):
        return False


class GorunmezKaydi:
    """What was taken out, and how to put it back."""

    def __init__(self):
        self.kayitlar = []          # up to KAYIT_SINIRI dicts: tur, handle, katman, yer, blok
        self.sayim = Counter()      # dxftype -> count (never truncated)
        self._ayrilan = []          # (container, entity); container is a layout or an INSERT (for ATTRIB)
        self._ayrik = False
        self._siralar = []          # original index of each entity in its container

    def __bool__(self):
        return bool(self._ayrilan)

    def _kaydet(self, entity, yer):
        tur = entity.dxftype()
        self.sayim[tur] += 1
        if len(self.kayitlar) < KAYIT_SINIRI:
            self.kayitlar.append({
                "tur": tur, "handle": str(entity.dxf.get("handle", "") or ""),
                "katman": str(entity.dxf.get("layer", "0")), "yer": yer,
                "blok": str(entity.dxf.get("name", "")) if tur == "INSERT" else "",
            })

    def ayir(self):
        if self._ayrik:
            return
        for kap, entity in self._ayrilan:
            _cikar(kap, entity)
        self._ayrik = True

    def geri_koy(self):
        if not self._ayrik:
            return
        # in the order they were taken out: each lands on its original index
        for (kap, entity), sira in zip(self._ayrilan, self._siralar):
            _ekle(kap, entity, sira)
        self._ayrik = False

    def ozet(self) -> dict:
        return {"adet": sum(self.sayim.values()), "turler": dict(self.sayim),
                "kayitlar": list(self.kayitlar), "kayit_sinirli": sum(self.sayim.values()) > len(self.kayitlar)}


def _cikar(kap, entity):
    if kap.dxftype() == "INSERT" if hasattr(kap, "dxftype") else False:
        if entity in kap.attribs:
            kap.attribs.remove(entity)
    else:
        kap.unlink_entity(entity)


def _ekle(kap, entity, sira=None):
    """Link ``entity`` back, at its original position when that is known."""
    if kap.dxftype() == "INSERT" if hasattr(kap, "dxftype") else False:
        if entity not in kap.attribs:
            kap.attribs.insert(len(kap.attribs) if sira is None else min(sira, len(kap.attribs)), entity)
        return
    kap.add_entity(entity)
    if sira is None:
        return
    try:
        liste = kap.entity_space.entities
        if liste and liste[-1] is entity and sira < len(liste) - 1:
            liste.insert(sira, liste.pop())
    except (AttributeError, TypeError):   # an entity space without a plain list: appended, as before
        pass


def gorunmezleri_ayir(doc) -> GorunmezKaydi:
    """Take confirmed-invisible entities out of ``doc`` (model space and block definitions)."""
    kayit = GorunmezKaydi()
    yerler = [("MODEL", doc.modelspace())]
    for blok in doc.blocks:
        try:
            if blok.is_any_layout:
                continue
        except AttributeError:
            continue
        yerler.append((f"BLOK:{blok.name}", blok))
    for yer, layout in yerler:
        for sira, entity in enumerate(list(layout)):
            if _gorunmez_mi(entity):
                kayit._kaydet(entity, yer)
                kayit._ayrilan.append((layout, entity))
                kayit._siralar.append(sira)
                continue
            if entity.dxftype() == "INSERT":
                for etiket_sirasi, attrib in enumerate(list(getattr(entity, "attribs", ()) or ())):
                    if _gorunmez_mi(attrib):
                        kayit._kaydet(attrib, yer)
                        kayit._ayrilan.append((entity, attrib))
                        kayit._siralar.append(etiket_sirasi)
    kayit.ayir()
    return kayit
