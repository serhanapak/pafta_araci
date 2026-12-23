from dataclasses import dataclass, field
import unicodedata
import re

from pafta.hata import Bulgu
from pafta.isaret import (
    isaretli_mi,
    ISARET_AKS,
    ISARET_KIRIS_EKSEN,
    ISARET_PERDE_EKSEN,
    ISARET_HATA,
)
from pafta.dil import _m, _mf


KATEGORILER = ("KOLON", "KIRIS", "AKS", "PERDE")

# Structural-drawing vocabulary of the target languages (TR + EU). Terms are
# whole tokens of the normalised layer name (accents removed: STÜTZE ->
# STUTZE). Sources and verification status: docs/terim_sozlugu.md, section
# "Katman adı sözlüğü". Words for any wall (es MURO, de WAND) are left out:
# on the 128-sheet benchmark MUROS / AR-MUROS were architectural walls.
ESLESMELER = {
    "KOLON": ("KOLON", "KOLONLAR", "SUTUN", "SUTUNLAR", "COLUMN", "COLUMNS",
              "COLUMNA", "COLUMNAS",            # es (Latin America), es
              "PILAR", "PILARES",               # es (Spain), pt
              "PILASTRO", "PILASTRI",           # it
              "STUTZE", "STUTZEN",              # de (Stütze)
              "POTEAU", "POTEAUX",              # fr
              "STUP",                           # hr/sr
              "PELARE", "PELARNA"),             # sv (pelare)
    "KIRIS": ("KIRIS", "BEAM", "BEAMS", "KIRISLER",
              "VIGA", "VIGAS",                  # es, pt
              "TRAVE", "TRAVI",                 # it
              "BALKEN", "UNTERZUG", "UNTERZUGE",  # de (Balken, Unterzug)
              "POUTRE", "POUTRES",              # fr
              "GREDA", "GREDE",                 # hr/sr
              "BALK", "BALKAR"),                # sv (balk), also nl
    "AKS": ("AKS", "AXIS", "GRID", "GRIDS", "AXE", "AXES", "EJE", "EJES",
            "ACHSE", "ACHSEN",                  # de
            "ASSE", "ASSI",                     # it
            "EIXO", "EIXOS",                    # pt
            "AXEL", "AXLAR", "AXELSYSTEM"),     # sv (axel, axlar); not checked on a real Swedish sheet
    "PERDE": ("PERDE", "SHEARWALL", "SHEAR_WALL", "WALL",
              "PANTALLA", "PANTALLAS",          # es (muro: any wall, not used)
              "SETTO", "SETTI",                 # it
              "VOILE", "VOILES",                # fr
              "ZID"),                           # hr/sr
    # sv "vägg" is any wall (like es "muro"): not used for the wall layer.
}

# EN 1998-1 profile only: layer names that say "reinforced-concrete wall",
# not just "wall" (sv vägg / es muro name any wall and stay out). Gated so
# that Turkish results cannot change.
AB_PERDE_ESLESMELERI = ("BETONGVAGG", "BETONGVAGGAR")      # sv betongvägg
AB_PERDE_BILESIK = (("MURO", "MUROS"), ("HA",))           # es muro + HA (hormigón armado)


def _avrupa_profili():
    from pafta import yonetmelik
    return yonetmelik.aktif().kod == "EN1998-1"


# EN 1998-1 profile only (public dataset, docs/teknik_denetim_20261206.md
# §90): "WALL" names any wall. On seven downloaded international sheets the
# layers chosen as structural-wall layers included architectural, masonry or
# partition walls (A-WALL, AR-wall, I-WALL, L-SITE-WALL, Brick Wall, BLOCK
# WALL, parapet wall), and on one of them the structural "S-Walls" layer was
# not chosen (plural). Under EN 1998-1 such a wall layer is not taken
# automatically (it is reported, the user can still select it). The plural
# WALLS is taken only when the name itself says structural (S- designator or
# a structural word): a bare WALLS layer on a real sheet held architectural
# walls and only added uncertain items. Gated so that Turkish results cannot change.
AB_PERDE_COGUL = ("WALLS",)
# EN 1998-1 profile only: Tekla Structural Designer exports name layers
# S-_COLN----_E (column outlines), S-_ANOTGRID_E (grid lines); the tokens
# COLN and ANOTGRID were not recognised, so a real TSD general arrangement
# had no column or grid layer (public dataset, §90).
AB_TAM_ESLESME = {"KOLON": ("COLN", "COLNS"), "AKS": ("ANOTGRID",)}
YAPISAL_DUVAR_ANAHTARLARI = {"SHEAR", "SHEARWALL", "SHEARWALLS", "STRUCTURAL", "STRUCT", "STR", "RC",
                             "CONCRETE", "CONC", "BEARING", "LOADBEARING"}
# Material and role words that always mean a non-RC or non-structural wall.
MIMARI_DUVAR_ANAHTARLARI = {
    "BRICK", "BRICKS", "MASONRY", "CMU", "PARTITION", "PARTITIONS", "PARAPET", "PARAPETS",
    "PARAPHET", "CURTAIN", "GLASS", "GLAZING", "GYPSUM", "DRYWALL", "STUD", "STUDS",
    "CLADDING", "PLASTER", "FURRING",
}
# Words with a second meaning: BLOCK is also a building block ("SHEAR WALL
# BLOCK A"), LINING also an RC lining wall, FINISH a finished level. They
# count only when the name has no structural word of its own.
MIMARI_DUVAR_IKI_ANLAMLI = {"BLOCK", "BLOCKS", "LINING", "FINISH", "FINISHES"}
# Discipline designators that mean "not the structural engineer's wall":
# US National CAD Standard A- architectural, I- interiors, L- landscape
# (A-WALL, I-WALL, L-SITE-WALL; two-letter codes such as AD-, AR- too); A- is
# also the architect in the Swedish SB11 naming. Other letters are left alone
# on purpose: K- is "konstruktion" (structural) in SB11 (K-BETONGVÄGG), S- is
# structural in NCS. The designator is read on the name after an
# external-reference prefix (ARCH|A-WALL, PLAN$0$S-WALL).
_DISIPLIN_ONEKI = re.compile(r"^([A-Z])[A-Z]?[-_][A-Z]")
MIMARI_DISIPLINLER = {"A", "I", "L"}


def _disiplin_harfi(ad):
    """First letter of a one- or two-letter discipline designator, read after any xref prefix."""
    kok = normalize(ad).strip().rsplit("|", 1)[-1]
    kok = re.split(r"\$\d+\$", kok)[-1].strip()
    eslesme = _DISIPLIN_ONEKI.match(kok)
    return eslesme.group(1) if eslesme else None


def _yapisal_duvar_adi(ad, tokens):
    """The layer name itself says structural: S- designator or a structural word."""
    return bool(_disiplin_harfi(ad) == "S" or set(tokens) & YAPISAL_DUVAR_ANAHTARLARI)


def _mimari_duvar_baglami(ad, tokens):
    """Tokens saying a wall layer is architectural/masonry/partition (EN profile only).

    Material words decide on their own (S-WALL-MASONRY is a masonry wall).
    A two-meaning word or an A-/I-/L- designator decides only when the name
    has no structural word of its own (L-SHAPED SHEAR WALL, SHEAR WALL BLOCK A).
    """
    if not _avrupa_profili():
        return set()
    tokens = set(tokens)
    isaret = tokens & MIMARI_DUVAR_ANAHTARLARI
    if not _yapisal_duvar_adi(ad, tokens):
        isaret |= tokens & MIMARI_DUVAR_IKI_ANLAMLI
        harf = _disiplin_harfi(ad)
        if harf in MIMARI_DISIPLINLER:
            isaret.add(f"{harf}-")
    return isaret


TAM_ESLESME = {
    "KOLON": ("COL", "COLS"),
    "AKS": ("OSI",),
}

# Layer names are hints for selecting source geometry, not evidence that an
# entity is a physical structural member. These view/annotation suffixes are
# deliberately kept out of automatic geometry-layer selection.
GORUNUS_EKLERI = {
    "CORTE", "CORTES", "KESIT", "KESITLER", "SECCION", "SECCIONES", "SECTION", "SECTIONS",
    "ELEVACION", "ELEVACIONES", "ELEVATION", "ELEVATIONS", "DETALLE",
    "DETALLES", "DETAIL", "DETAILS", "ARMADO", "ARMADURA", "REFUERZO",
    "ESTRIBO", "ESTRIBOS", "STIRRUP", "STIRRUPS",
    "GOR", "GORUNUS", "DONATI", "DONATISI", "ETRIYE", "REBAR", "REINFORCEMENT",
    "TEXT", "TEXTO", "LABEL", "LABELS", "ETIKET", "ETIKETLER", "SIMBOLO", "SYMBOL",
    # it / de / fr view and annotation words
    "SEZIONE", "SEZIONI", "DETTAGLIO", "DETTAGLI", "ARMATURA", "ARMATURE", "STAFFE", "TESTO",
    "SCHNITT", "SCHNITTE", "ANSICHT", "BEWEHRUNG", "BUGEL",
    "COUPE", "COUPES", "FERRAILLAGE", "CADRES", "TEXTE",
}
# Section and detail views: drawn at their own scale, so shapes there are no
# evidence of the plan scale (etiket_olcek). Narrower than GORUNUS_EKLERI on
# purpose: Turkish pen layers such as "GOR 02" also carry plan geometry.
# SEC/SECC/SECT: CYPECAD SEC_CONTORNOS, SEC_DIM_VIGA.
KESIT_DETAY_ANAHTARLARI = {
    "SEC", "SECC", "SECT", "KESIT", "KESITLER", "DETAY", "DETAYLAR",
    "SECTION", "SECTIONS", "DETAIL", "DETAILS", "ELEVATION", "ELEVATIONS",
    "SECCION", "SECCIONES", "CORTE", "CORTES", "DETALLE", "DETALLES", "ALZADO",
    "SEZIONE", "SEZIONI", "DETTAGLIO", "DETTAGLI",
    "SCHNITT", "SCHNITTE", "ANSICHT",
    "COUPE", "COUPES",
}
_KESIT_DETAY_ONEKLERI = ("DET", "SECCION", "SECTION", "ELEVACION", "ELEVATION", "CORTE")


def kesit_detay_katmani_mi(ad):
    """True when a layer name marks a section, detail or elevation view."""
    tokens = set(re.findall(r"[A-Z0-9]+", normalize(ad)))
    return bool(tokens & KESIT_DETAY_ANAHTARLARI) or any(
        t.startswith(_KESIT_DETAY_ONEKLERI) for t in tokens)


KIRIS_GRAFIK_EKLERI = {"LLENA", "LLENO", "HATCH", "FILL", "FILLED", "TARAMA"}
KOLON_GRAFIK_EKLERI = {"LLENA", "LLENO", "HATCH", "FILL", "FILLED", "TARAMA"}
AKS_ANOTASYON_EKLERI = {
    "SIMBOLO", "SIMBOLOS", "SYMBOL", "SYMBOLS", "TEXTO", "TEXT", "TEXTOS",
    "COTA", "COTAS", "DIMENSION", "DIMENSIONS", "BALON", "BALOON", "BUBBLE",
    "YAZI", "YAZISI", "ETIKET", "ETIKETLER", "ROTULO", "ROTULOS", "LABEL", "LABELS",
}
BELIRSIZ_KIRIS_IPUCLARI = {"CADENA", "CADENAS", "CHAIN", "CHAINS"}
SADECE_ANOTASYON_TURLERI = {"TEXT", "MTEXT", "ATTRIB", "ATTDEF", "DIMENSION", "LEADER", "MLEADER"}


@dataclass
class KatmanSonuc:
    katmanlar: dict = field(default_factory=dict)
    tanimsiz: list = field(default_factory=list)
    bulgular: list = field(default_factory=list)


def normalize(ad):
    ad = str(ad).upper().replace("İ", "I").replace("Ş", "S")
    ad = ad.replace("Ğ", "G").replace("Ü", "U")
    ad = ad.replace("Ö", "O").replace("Ç", "C")
    return "".join(
        char for char in unicodedata.normalize("NFKD", ad)
        if not unicodedata.combining(char)
    )


def katmanlari_listele(doc):
    katmanlar = {layer.dxf.name for layer in doc.layers}
    try:
        for e in doc.modelspace():
            if hasattr(e.dxf, "layer"):
                katmanlar.add(e.dxf.layer)
    except Exception:
        pass
    return sorted(katmanlar)


def _katman_turleri(doc):
    turler = {}
    try:
        for collection in (doc.layouts, doc.blocks):
            for layout in collection:
                for entity in layout:
                    layer = entity.dxf.get("layer")
                    if layer:
                        turler.setdefault(layer, set()).add(entity.dxftype())
    except Exception:
        return {}
    # Definitions removed before parsing (dxf_onfiltre) still count, so the
    # pre-filter never changes layer detection.
    for layer, types in getattr(doc, "_ayiklanan_katman_turleri", {}).items():
        turler.setdefault(layer, set()).update(types)
    return turler


def _siniflandir(ad):
    temiz = normalize(ad)
    # CAD layer names are token hints. Prefix matching makes unrelated names
    # such as AKSAM, AKSESUAR and WALLPAPER look structural.
    parcalar = re.findall(r"[A-Z0-9]+", temiz)
    bulunan = []

    for kategori, anahtarlar in ESLESMELER.items():
        if kategori in ("KIRIS", "PERDE") and "EKSEN" in parcalar:
            continue

        tam_set = {normalize(t) for t in TAM_ESLESME.get(kategori, ())}
        if any(p in tam_set or any(p.startswith(t) and p[len(t):].isdigit()
                                   for t in tam_set if len(p) > len(t)) for p in parcalar):
            bulunan.append(kategori)
            continue

        for anahtar in anahtarlar:
            anahtar = normalize(anahtar)
            if any(p == anahtar or (p.startswith(anahtar) and p[len(anahtar):].isdigit())
                   for p in parcalar):
                bulunan.append(kategori)
                break

    if _avrupa_profili():
        for kategori, tamlar in AB_TAM_ESLESME.items():
            if kategori not in bulunan and any(p in tamlar for p in parcalar):
                bulunan.append(kategori)

    if "PERDE" not in bulunan and "EKSEN" not in parcalar and _avrupa_profili():
        duvar, beton = AB_PERDE_BILESIK
        if (any(p in AB_PERDE_ESLESMELERI for p in parcalar)
                or (any(p in AB_PERDE_COGUL for p in parcalar) and _yapisal_duvar_adi(ad, parcalar))
                or (any(p in duvar for p in parcalar) and any(p in beton for p in parcalar))):
            bulunan.append("PERDE")

    return bulunan


def _katman_baglam(ad, kategoriler):
    """Return contextual reason when a name is annotation/view-only or ambiguous."""
    tokens = set(re.findall(r"[A-Z0-9]+", normalize(ad)))
    structural = set(kategoriler) & {"KOLON", "KIRIS", "PERDE"}
    # SEC/SECC/SECT: CYPECAD section layers (SEC_DIM_PILAR holds section
    # dimension geometry, not plan columns). 0 layers changed on 128 sheets.
    # ARM: CYPECAD reinforcement layers (ARM_DENTRO_VIGA held beam rebar and
    # was taken as a beam layer on E06). 0 layers changed on 128 sheets.
    view_tokens = tokens & (GORUNUS_EKLERI | {"SEC", "SECC", "SECT", "ARM"})
    view_tokens.update(token for token in tokens
                       if token.startswith(("DET", "DETAIL", "SECCION", "SECTION", "ELEVACION", "ELEVATION", "CORTE")))
    if structural and view_tokens:
        return "GORUNUS", sorted(view_tokens)
    if "PERDE" in kategoriler:
        mimari = _mimari_duvar_baglami(ad, tokens)
        if mimari:
            return "MIMARI", sorted(mimari)
    if "KIRIS" in kategoriler and tokens & KIRIS_GRAFIK_EKLERI:
        return "GRAFIK", sorted(tokens & KIRIS_GRAFIK_EKLERI)
    if "KOLON" in kategoriler and tokens & KOLON_GRAFIK_EKLERI:
        return "GRAFIK", sorted(tokens & KOLON_GRAFIK_EKLERI)
    if "AKS" in kategoriler and tokens & AKS_ANOTASYON_EKLERI:
        return "ANOTASYON", sorted(tokens & AKS_ANOTASYON_EKLERI)
    return None


def _kiris_katmani_adayi(ad):
    tokens = set(normalize(ad).replace("-", "_").replace(" ", "_").split("_"))
    return bool(tokens & BELIRSIZ_KIRIS_IPUCLARI)




PROGRAM_ETIKETLERI = (
    ISARET_AKS,
    ISARET_KIRIS_EKSEN,
    ISARET_PERDE_EKSEN,
    ISARET_HATA,
)


def _program_uretimi_katmanlari(doc):
    """
    Yalnızca bütün nesneleri program etiketi taşıyan katmanları döndürür.
    Model alanı, kağıt alanları ve bloklar kontrol edilir.
    Herhangi bir tarama hatasında hiçbir katman gizlenmez.
    """
    durumlar = {}

    try:
        koleksiyonlar = (doc.layouts, doc.blocks)

        for koleksiyon in koleksiyonlar:
            for layout in koleksiyon:
                for entity in layout:
                    if not hasattr(entity, "dxf"):
                        continue

                    katman = entity.dxf.layer
                    isaretli = any(
                        isaretli_mi(entity, etiket=etiket)
                        for etiket in PROGRAM_ETIKETLERI
                    )

                    durumlar.setdefault(katman, []).append(isaretli)

    except Exception:
        return set()

    for katman, isaretler in getattr(doc, "_ayiklanan_katman_isaretleri", {}).items():
        durumlar.setdefault(katman, []).extend(isaretler)

    return {
        katman
        for katman, durumlar_listesi in durumlar.items()
        if durumlar_listesi and all(durumlar_listesi)
    }


def katman_tani(doc, secimler=None):
    mevcut = katmanlari_listele(doc)
    turler = _katman_turleri(doc)
    program_katmanlari = _program_uretimi_katmanlari(doc)
    secimler = secimler or {}
    # Supplying a category is an explicit selection for that category: the
    # selected set replaces automatic suggestions there. Unspecified roles
    # continue to use automatic hints.
    manuel_kategoriler = {str(k).upper() for k in secimler}

    sonuc = KatmanSonuc(katmanlar={k: [] for k in KATEGORILER})
    secilmis = {}

    for kategori, adlar in secimler.items():
        kategori = kategori.upper()
        if kategori not in KATEGORILER:
            raise ValueError(_mf("Bilinmeyen kategori: {0}", kategori))
        if isinstance(adlar, str):
            adlar = [adlar]
        for ad in adlar:
            if ad not in mevcut:
                raise ValueError(_mf("DXF içinde katman bulunamadı: {0}", ad))
            secilmis.setdefault(ad, []).append(kategori)

    for ad in mevcut:
        if ad in secilmis:
            # One source layer can contain geometry consumed independently by
            # multiple analysis engines (for example beams plus grid lines).
            # An explicit role mapping is authoritative; layer names remain
            # hints and do not force the engines to classify each entity alike.
            for kategori in dict.fromkeys(secilmis[ad]):
                sonuc.katmanlar[kategori].append(ad)
            continue

        kategoriler = [kategori for kategori in _siniflandir(ad)
                       if kategori not in manuel_kategoriler]

        # User selection is explicit and remains authoritative. Context filters
        # only prevent uncertain name-only auto-classification.
        context = None if ad in secilmis else _katman_baglam(ad, kategoriler)
        if context:
            kind, tokens = context
            sonuc.tanimsiz.append(ad)
            sonuc.bulgular.append(Bulgu(
                "KATMAN_BAGLAMI_BELIRSIZ", "UYARI",
                _mf("{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.", ad, kind.lower()),
                detay={"katman": ad, "ad_kategorileri": kategoriler, "baglam": kind,
                       "baglam_anahtarlari": tokens},
            ))
            continue

        if (kategoriler and turler.get(ad)
                and turler[ad] <= SADECE_ANOTASYON_TURLERI):
            sonuc.tanimsiz.append(ad)
            sonuc.bulgular.append(Bulgu(
                "KATMAN_YALNIZ_ANOTASYON", "UYARI",
                _mf("{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.", ad),
                detay={"katman": ad, "ad_kategorileri": kategoriler,
                       "kaynak_turler": sorted(turler[ad]),
                       "neden": _m("katman adı geometri nesnesi varlığını kanıtlamaz")},
            ))
            continue

        if not kategoriler and _kiris_katmani_adayi(ad):
            sonuc.tanimsiz.append(ad)
            sonuc.bulgular.append(Bulgu(
                "KATMAN_ADAYI_BELIRSIZ", "UYARI",
                _mf("{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.", ad),
                detay={"katman": ad, "kategori_adayi": "KIRIS",
                       "neden": _m("CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi")},
            ))
            continue

        if len(kategoriler) == 1:
            sonuc.katmanlar[kategoriler[0]].append(ad)
        elif len(kategoriler) > 1:
            sonuc.bulgular.append(
                Bulgu(
                    "KATMAN_BELIRSIZ",
                    "UYARI",
                    _mf("{0} birden fazla kategoriyle eşleşiyor: {1}", ad, ', '.join(kategoriler)),
                )
            )
            sonuc.tanimsiz.append(ad)
        else:
            if ad not in program_katmanlari:
                sonuc.tanimsiz.append(ad)

    if sonuc.tanimsiz:
        sonuc.bulgular.append(
            Bulgu(
                "KATMAN_TANIMSIZ",
                "BILGI",
                _mf("{0} katman otomatik tanınamadı.", len(sonuc.tanimsiz)),
            )
        )

    for kategori in KATEGORILER:
        if not sonuc.katmanlar[kategori]:
            sonuc.bulgular.append(
                Bulgu(
                    f"{kategori}_KATMANI_BULUNAMADI",
                    "UYARI",
                    _mf("{0} kategorisinde tanınan katman yok.", kategori),
                )
            )

    return sonuc
