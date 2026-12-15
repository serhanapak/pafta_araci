import os
import shutil
import stat
import tempfile
from pathlib import Path

import ezdxf
from pafta.dil import _m, _mf


def ayni_dosya_mi(yol1, yol2):
    """İki dosya yolunun aynı fiziksel dosyaya işaret edip etmediğini kontrol eder."""
    if not yol1 or not yol2:
        return False
    return Path(yol1).resolve() == Path(yol2).resolve()


def yedek_al(dosya_yolu):
    """
    Kaynak dosyanın üzerine yazmadan yedek oluşturur.
    Mevcut yedeklerin üzerine yazılmaz; gerektiğinde numara eklenir.
    """
    kaynak = Path(dosya_yolu)
    if not kaynak.exists() or not kaynak.is_file():
        return None

    temel = Path(str(kaynak) + ".bak")
    hedef = temel
    sira = 1

    while hedef.exists():
        hedef = Path(f"{temel}.{sira}")
        sira += 1

    fd = os.open(
        str(hedef),
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600,
    )

    try:
        with os.fdopen(fd, "wb") as hedef_dosya:
            with kaynak.open("rb") as kaynak_dosya:
                shutil.copyfileobj(kaynak_dosya, hedef_dosya)

            hedef_dosya.flush()
            os.fsync(hedef_dosya.fileno())

        shutil.copystat(kaynak, hedef)

    except Exception:
        try:
            hedef.unlink(missing_ok=True)
        except OSError:
            pass
        raise

    return hedef


def _beklenen_varlik_sayisi(doc) -> int:
    # The ENTITIES section holds model space and the active paper space.
    n = len(doc.modelspace())
    try:
        n += len(doc.paperspace())
    except Exception:  # noqa: BLE001 - no active layout: model space only
        pass
    return n


def _yazilan_dxf_dogrula(yol, doc) -> None:
    """Structural check of a DXF file ezdxf has just written.

    Every tag is parsed (group codes and typed values), sections must balance,
    the file must end with EOF and its ENTITIES section must hold exactly the
    entities of the document in memory: a truncated or partly written file
    fails. Cheaper than loading it again as a document.
    """
    from ezdxf.lldxf.tagger import ascii_tags_loader, tag_compiler

    kodlama = getattr(doc, "output_encoding", None) or "utf-8"
    bolumler: list = []
    varlik = 0
    son = None
    try:
        with open(yol, encoding=kodlama, errors="strict") as fp:
            for tag in tag_compiler(iter(ascii_tags_loader(fp))):
                if tag.code == 0:
                    deger = tag.value
                    if deger == "SECTION":
                        bolumler.append(None)
                    elif deger == "ENDSEC":
                        if not bolumler:
                            raise IOError(_m("Geçici DXF doğrulanamadı."))
                        bolumler.pop()
                    elif (bolumler and bolumler[-1] == "ENTITIES"
                          and deger not in ("VERTEX", "ATTRIB", "SEQEND")):
                        varlik += 1
                    son = deger
                elif tag.code == 2 and bolumler and bolumler[-1] is None:
                    bolumler[-1] = tag.value
    except (UnicodeDecodeError, ValueError, TypeError, ezdxf.DXFStructureError) as exc:
        raise IOError(_m("Geçici DXF doğrulanamadı.")) from exc
    if son != "EOF" or bolumler or varlik != _beklenen_varlik_sayisi(doc):
        raise IOError(_m("Geçici DXF doğrulanamadı."))


def guvenli_kaydet(doc, cikis_yolu, giris_yolu=None, yedekle=True):
    """
    DXF'yi geçici dosyaya kaydeder, yeniden açarak doğrular,
    gerekli durumda mevcut hedefi yedekler ve atomik olarak değiştirir.

    Yalnızca giriş ve çıkış aynı dosyaysa veya giriş belirtilmemişse
    mevcut hedef için otomatik yedek oluşturur.

    Var olan hedefin dosya izinlerini ve bellek içindeki DXF sürümünü korur.
    """
    cikis = Path(cikis_yolu).resolve()
    giris = Path(giris_yolu).resolve() if giris_yolu else None

    cikis.parent.mkdir(parents=True, exist_ok=True)

    mevcut_izinler = (
        stat.S_IMODE(cikis.stat().st_mode)
        if cikis.exists()
        else None
    )

    yedek_gerekli = (
        yedekle
        and cikis.exists()
        and (giris is None or ayni_dosya_mi(giris, cikis))
    )

    fd, temp_path = tempfile.mkstemp(
        dir=str(cikis.parent),
        prefix=".tmp_pafta_",
        suffix=".dxf",
    )
    os.close(fd)

    try:
        orijinal_surumu = getattr(doc, "dxfversion", None)

        try:
            if orijinal_surumu is not None and orijinal_surumu < "AC1015":
                doc.dxfversion = "AC1015"

            doc.saveas(temp_path)

        finally:
            # Kaydetme başarılı veya başarısız olsa da belge sürümünü geri yükle.
            if orijinal_surumu is not None:
                doc.dxfversion = orijinal_surumu

        if not os.path.isfile(temp_path) or os.path.getsize(temp_path) == 0:
            raise IOError(_m("Geçici DXF dosyası oluşturulamadı veya boş."))

        # Dosyanın gerçekten DXF olarak okunabildiğini doğrula: her etiket
        # ayrıştırılır, bölümler dengeli, dosya EOF ile biter ve ENTITIES
        # bölümündeki nesne sayısı bellekteki belgeninkiyle aynıdır.
        _yazilan_dxf_dogrula(temp_path, doc)

        # Hedefi ancak yeni dosya doğrulandıktan sonra yedekle.
        if yedek_gerekli:
            yedek_al(cikis)

        # Var olan hedefin dosya izinlerini koru.
        if mevcut_izinler is not None:
            os.chmod(temp_path, mevcut_izinler)

        # Aynı dosya sistemindeki atomik değiştirme.
        os.replace(temp_path, cikis)

    except Exception:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise

    return cikis
