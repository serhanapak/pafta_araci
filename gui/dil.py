"""Interface language for the desktop application (tr / en / de / fr / it / es / sv).

English is the source text in ``gui/app.py``; ``_t`` returns its Turkish
translation when Turkish is active and falls back to the English text for any
string without an entry. Templates use ``str.format`` placeholders so that the
translated sentence may order its values freely.

The language is chosen once at start-up, in this order: ``--dil tr|en|de`` on the
command line (also fr, it, es, sv), the ``SCA_DIL`` environment variable, the saved preference
(View → Language), then the system language (Turkish if it starts with ``tr``).
Changing it in the menu is saved and applies at once: the main window is
rebuilt in the new language with the open drawing, view and region.
"""
from __future__ import annotations

import locale
import os
import sys

DILLER = ("tr", "en", "de", "fr", "it", "es", "sv")
# Each language except Turkish and English has its own catalogue module
# gui/dil_<code>.py with a dict named after the upper-case code.
_KATALOGLAR = {"de": "DE", "fr": "FR", "it": "IT", "es": "ES", "sv": "SV"}
# Names in the language menu, each in its own language.
DIL_ADLARI = (("tr", "Türkçe"), ("en", "English"), ("de", "Deutsch"), ("fr", "Français"),
              ("it", "Italiano"), ("es", "Español"), ("sv", "Svenska"))
_AYAR_ORG, _AYAR_UYGULAMA, _AYAR_ANAHTAR = "SCA", "Structural CAD Analyzer", "arayuz/dil"


def _argv_dili(argv):
    for i, arg in enumerate(argv):
        if arg == "--dil" and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith("--dil="):
            return arg.split("=", 1)[1]
    return None


def ayarlar():
    """Application preferences; ``SCA_AYAR_DOSYASI`` redirects them (tests)."""
    from PySide6.QtCore import QSettings
    path = os.environ.get("SCA_AYAR_DOSYASI")
    if path:
        return QSettings(path, QSettings.Format.IniFormat)
    return QSettings(_AYAR_ORG, _AYAR_UYGULAMA)


def _kayitli_dil():
    try:
        return ayarlar().value(_AYAR_ANAHTAR, None)
    except Exception:  # noqa: BLE001 - a preference must never stop start-up
        return None


def _sistem_dili():
    try:
        from PySide6.QtCore import QLocale
        name = QLocale.system().name()
    except Exception:  # noqa: BLE001
        name = locale.getlocale()[0] or os.environ.get("LANG", "")
    name = str(name).lower()
    return next((kod for kod in DILLER if kod != "en" and name.startswith(kod)), "en")


def dil_sec(argv=None):
    for value in (_argv_dili(sys.argv if argv is None else argv), os.environ.get("SCA_DIL"), _kayitli_dil()):
        if isinstance(value, str) and value.lower() in DILLER:
            return value.lower()
    return _sistem_dili()


def dili_kaydet(dil):
    if dil not in DILLER:
        raise ValueError(f"unsupported language: {dil}")
    ayarlar().setValue(_AYAR_ANAHTAR, dil)


DIL = dil_sec()
# An engine language fixed from outside (tests, scripts) is never overridden.
_MOTOR_DILI_DISARIDAN = "SCA_MOTOR_DILI" in os.environ
# The engine speaks the interface language. Set before ``pafta`` is imported,
# because a few engine messages are module-level constants; an explicit
# SCA_MOTOR_DILI (e.g. the test suite's) wins.
# The engine has a catalogue for every interface language (pafta/dil_*.py).
_MOTOR_DILLERI = DILLER


def _motor_dili(dil):
    return dil if dil in _MOTOR_DILLERI else "en"


os.environ.setdefault("SCA_MOTOR_DILI", _motor_dili(DIL))


def dil_degistir(dil):
    """Switch the interface language now (and the engine's, unless fixed)."""
    global DIL
    if dil not in DILLER:
        raise ValueError(f"unsupported language: {dil}")
    DIL = dil
    if not _MOTOR_DILI_DISARIDAN:
        from pafta import dil as motor_dili
        motor_dili.dil_ayarla(_motor_dili(dil))


def _t(text, dil=None):
    """Translate one fixed interface string."""
    dil = dil or DIL
    if dil == "tr":
        return TR.get(text, text)
    ad = _KATALOGLAR.get(dil)
    if ad is not None:
        import importlib
        katalog = getattr(importlib.import_module(f"gui.dil_{dil}"), ad)
        return katalog.get(text, text)
    return text


def _tf(template, *args, dil=None):
    """Translate a template, then fill its positional placeholders."""
    return _t(template, dil).format(*args)


TR = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} kolon",
    "untitled plan":
        "başlıksız plan",
    " · same title, {0} of {1} from the left":
        " · aynı başlık, soldan {0}/{1}",
    "Unlabeled":
        "Etiketsiz",
    "Candidate":
        "Aday",
    "Source geometry has not been classified as an axis":
        "Kaynak geometri aks olarak sınıflandırılmadı",
    "Inclined line not supported":
        "Eğik çizgi desteklenmiyor",
    "Inclined axis geometry not supported":
        "Eğik aks geometrisi desteklenmiyor",
    "Axis piece joined to a bubble; unresolved":
        "Balona bağlı aks parçası; belirsiz",
    "Header unit not supported":
        "Başlık birimi desteklenmiyor",
    "User calibration":
        "Kullanıcı kalibrasyonu",
    "Calibration: several consistent references":
        "Kalibrasyon: birden çok tutarlı referans",
    "Calibration: single reference":
        "Kalibrasyon: tek referans",
    "Overlap of vertical outlines not decidable":
        "Düşey konturların örtüşmesi karara bağlanamadı",
    "Same vertical outline drawn more than once":
        "Aynı düşey kontur birden çok kez çizilmiş",
    "System check…":
        "Sistem denetimi…",
    "System check":
        "Sistem denetimi",
    "Item":
        "Öğe",
    "Value":
        "Değer",
    "Vertical outlines overlap in plan":
        "Düşey konturlar planda üst üste biniyor",
    "Vertical elements form separate groups":
        "Düşey elemanlar ayrı kümelerde",
    "Group is a scaled copy of another":
        "Küme başka bir kümenin ölçekli kopyası",
    "Same element layout repeated":
        "Aynı eleman düzeni tekrarlanıyor",
    "Group separation on the threshold":
        "Küme ayrımı eşik üstünde, belirsiz",
    "Section label differs from drawn section":
        "Kesit etiketi çizilen kesitle uyuşmuyor",
    "Section labels differ by a common factor":
        "Kesit etiketleri ortak bir çarpanla ayrılıyor",
    "Section labels could not be related to detected elements":
        "Kesit etiketleri tespit edilen elemanlarla ilişkilendirilemedi",
    "Vertical-element count is an interval":
        "Düşey eleman sayımı bir aralıktır",
    "overlapping outlines: {0} to {1} separate elements":
        "üst üste binen konturlar: {0} ile {1} arasında ayrı eleman",
    "unknown":
        "bilinmiyor",
    "{0:.1f} GB":
        "{0:.1f} GB",
    "Low (8 GB class or ≤ 2 cores)":
        "Düşük (8 GB sınıfı veya ≤ 2 çekirdek)",
    "Medium":
        "Orta",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Yüksek (≥ 16 GB ve ≥ 6 çekirdek)",
    "No OpenGL graphics context (headless or driver missing)":
        "OpenGL grafik bağlamı yok (ekransız ortam veya sürücü eksik)",
    "software renderer (drawn by the processor)":
        "yazılım çizici (işlemci çiziyor)",
    "Operating system":
        "İşletim sistemi",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Bellek (toplam / boş)",
    "Memory used by SCA":
        "SCA'nın kullandığı bellek",
    "Processor cores":
        "İşlemci çekirdeği",
    "Graphics (GPU)":
        "Grafik (GPU)",
    "Machine class":
        "Makine sınıfı",
    "Single-core speed score":
        "Tek çekirdek hız puanı",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} milyon işlem/s (yalnız makineleri karşılaştırır)",
    "Memory of the open drawing":
        "Açık çizimin belleği",
    "the open drawing is released before another is read":
        "başka çizim okunmadan önce açık çizim bırakılır",
    "memory is returned to the system after each analysis":
        "her analizden sonra bellek sisteme geri verilir",
    "the analysis runs at low priority so the window stays responsive":
        "pencere donmasın diye analiz düşük öncelikte çalışır",
    "a warning is shown when an analysis may not fit in free memory":
        "analiz boş belleğe sığmayabilecekse uyarı gösterilir",
    "Adaptations in force":
        "Etkin uyarlamalar",
    "Graphics use":
        "Grafik kullanımı",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "Çizim her makinede Qt'nin raster motoruyla boyanır; analiz sonuçları ekran kartına hiçbir zaman bağlı değildir.",
    "Low memory":
        "Bellek az",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "Bu çizimin analizi yaklaşık {0:.1f} GB ek bellek gerektirebilir; {1:.1f} GB boş. Bilgisayar ciddi biçimde yavaşlayabilir. Devam etmeden önce diğer programları kapatın.\n\nAnaliz yine de başlatılsın mı?",
    'Work area':
        'Çalışma alanı',
    'Switch between light and dark work area':
        'Açık ve koyu çalışma alanı arasında geç',
    'source drawing axes':
        'kaynak çizimdeki akslar',
    'estimated from column centres':
        'kolon merkezlerinden tahmin',
    'Whole element inside the region':
        'Eleman bütünüyle bölge içinde',
    'Whole sheet; carrier blocks flattened':
        'Tüm pafta; taşıyıcı bloklar açıldı',
    'not reported':
        'bildirilmedi',
    'Conditional pre-screen':
        'Koşullu ön tarama',
    'Not assessed':
        'Değerlendirilemedi',
    'raw CAD units':
        'ham CAD birimleri',
    'single reference':
        'tek referans',
    'several consistent references':
        'birbiriyle tutarlı birden çok referans',
    'Sheet type':
        'Pafta türü',
    'Not a formwork plan?':
        'Kat kalıp planı değil mi?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "Paftanın kendi başlıkları kat kalıp planını değil kesit, detay ya da başka çizimleri gösteriyor (ör. '{0}'). Birimi elle seçerseniz analiz yine yapılır, ama sayılara mobilya ya da merdiven çizgileri gibi taşıyıcı olmayan şekiller de girer.",
    'Theme':
        'Tema',
    'Follow the system':
        'Sistemi izle',
    'Light':
        'Açık',
    'Dark':
        'Koyu',
    'The file was not found. It may have been moved, renamed or deleted.':
        'Dosya bulunamadı. Taşınmış, adı değişmiş ya da silinmiş olabilir.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'Dosya okunamıyor: izin yok. Kendi klasörünüze kopyalayıp kopyayı açın.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        'Bu çizimi okumak için bellek yetmiyor. Diğer programları kapatın ya da yalnız gereken planı yeni bir dosyaya kaydedin.',
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        "DWG dosyası okunamadı. CAD programınızda DXF olarak kaydedin (önce AUDIT / RECOVER çalıştırabilirsiniz) ve DXF'i açın.",
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        'Dosya bozuk ya da bir DXF çizimi değil. CAD programınızda AUDIT / RECOVER çalıştırın, yeniden kaydedin ve tekrar deneyin.',
    'Technical detail:':
        'Teknik ayrıntı:',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nDWG okuyucu: ACadSharp {0}; durum {1}; bildirim {2}; inceleme gerekli={3}\n",
    " Cancellation requested for the running analysis.":
        " Çalışan analiz için iptal istendi.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} okuyucu bildirimi",
    "(handle unavailable)":
        "(handle yok)",
    "(source INSERT handle unavailable)":
        "(kaynak INSERT handle'ı yok)",
    "(source handle unavailable)":
        "(kaynak handle'ı yok)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) ham birim",
    "1 · Select region":
        "1 · Bölge seç",
    "2 · Analyze region":
        "2 · Bölgeyi analiz et",
    ": review the original source geometry and the technical details panel.":
        ": özgün kaynak geometriyi ve teknik ayrıntılar panelini inceleyin.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        "; özel kalibrasyon {0}: 1 {1} = {2:.12g} ham CAD birimi; fiziksel ölçek kullanıcı tarafından verildi, bağımsız doğrulanmadı",
    "; geometry matching tolerances: {0}":
        "; geometri eşleştirme toleransları: {0}",
    "; physical prescreen: {0}":
        "; fiziksel ön kontrol: {0}",
    "; text override {0!r}":
        "; metin geçersiz kılma {0!r}",
    "A CAD drawing is already loading":
        "Bir CAD çizimi zaten yükleniyor",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "Bu dosya özeti için başka bir WCS bölgesine ait kayıtlı kalibrasyon var; yüklenmedi.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Dosyanın önceki bir özeti için kayıtlı kalibrasyon var; yüklenmedi.",
    "A valid SHA-256 digest is required":
        "Geçerli bir SHA-256 özeti gerekli",
    "Absolute uncertainty (same unit)":
        "Mutlak belirsizlik (aynı birim)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "Etkin kalibrasyon başka bir WCS bölgesine ait; analiz durduruldu",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Etkin kalibrasyon temizlendi. Kayıtlı kalibrasyon geçmişi incelemek için duruyor.",
    "Add checked proposals":
        "İşaretli önerileri ekle",
    "Add entered reference":
        "Girilen referansı ekle",
    "Add largest consistent group":
        "En büyük tutarlı grubu ekle",
    "Add largest local group":
        "En büyük yerel grubu ekle",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "Çizimden türetilmiş {0} öneri eklendi. Tutarlılığı kontrol edin; bunlar fiziksel doğruluk kanıtı değildir.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "En büyük sayısal ölçek grubundaki kullanılabilir tüm DIMENSION'ları ekler; ölçeği uygulamaz.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Yalnız tanım noktaları seçili WCS bölgesinde olan kullanılabilir DIMENSION önerilerini ekler. Ölçeği uygulamaz ve fiziksel olarak doğrulamaz.",
    "Advanced: enter WCS coordinates manually":
        "Gelişmiş: WCS koordinatlarını elle gir",
    "Analysis":
        "Analiz",
    "Analysis DXF exported: {0}":
        "Analiz DXF'i dışa aktarıldı: {0}",
    "Analysis cancelled; partial output discarded":
        "Analiz iptal edildi; kısmi çıktı atıldı",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Analiz tamamlandı · aday anlamları ve birim uyarıları aşağıda",
    "Analysis error":
        "Analiz hatası",
    "Analysis failed; details are in the results panel":
        "Analiz başarısız; ayrıntılar sonuç panelinde",
    "Analysis handle":
        "Analiz handle'ı",
    "Analysis handles":
        "Analiz handle'ları",
    "Analysis input does not match the verified source content":
        "Analiz girdisi doğrulanmış kaynak içerikle eşleşmiyor",
    "Analysis input; independent of visibility":
        "Analiz girdisi; görünürlükten bağımsız",
    "Analysis layer inputs":
        "Analiz katman girdileri",
    "Analysis region changed; previous results were cleared.":
        "Analiz bölgesi değişti; önceki sonuçlar temizlendi.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Analiz bölgesi değişti; önceki bölge kalibrasyonu temizlendi.",
    "Analysis region selected in WCS coordinates":
        "Analiz bölgesi WCS koordinatlarında seçildi",
    "Analysis results":
        "Analiz sonuçları",
    "Analysis running in background…":
        "Analiz arka planda çalışıyor…",
    "Analysis stopped":
        "Analiz durduruldu",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Analiz durduruldu: kalibrasyon referansları çelişiyor ya da yetersiz",
    "Analysis stopped: unit could not be selected safely":
        "Analiz durduruldu: birim güvenle seçilemedi",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Analiz bölgesi kırpması yalnız gösterim için; motor kaynak çizgi uçlarını değil bir koordinat verdi",
    "Analyze selected region":
        "Seçili bölgeyi analiz et",
    "Analyze whole drawing as one floor plan":
        "Tüm çizimi tek kat planı olarak analiz et",
    "Apply calibration":
        "Kalibrasyonu uygula",
    "Approximate geometry measurement":
        "Yaklaşık geometri ölçümü",
    "Approximate label evidence":
        "Yaklaşık etiket kanıtı",
    "Approximate section-note evidence":
        "Yaklaşık kesit notu kanıtı",
    "Aspect ratio":
        "En/boy oranı",
    "Auto (safe)":
        "Otomatik (güvenli)",
    "Automatic":
        "Otomatik",
    "Automatic geometry choice; header recognized":
        "Otomatik geometri seçimi; başlık tanındı",
    "Automatic geometry choice; header unavailable":
        "Otomatik geometri seçimi; başlık yok",
    "Automatic geometry-based selection":
        "Otomatik geometri tabanlı seçim",
    "Automatic layer detection":
        "Otomatik katman tanıma",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "Otomatik mod birim belirsizliğinde durur. Açıkça seçilen birimler kullanıcı varsayımı olarak işaretli kalır.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "Otomatik birim güvenliği analizi durdurdu. Kaynağı inceleyin ve yalnız uygunsa açık bir birim seçin; oluşan rapor çelişki uyarısını korur. ",
    "Axes":
        "Akslar",
    "Axis finding":
        "Aks bulgusu",
    "Axis origin":
        "Aks kaynağı",
    "Axis symbol":
        "Aks sembolü",
    "Axis {0}; source label: {1}":
        "Aks {0}; kaynak etiketi: {1}",
    "Beam candidate":
        "Kiriş adayı",
    "Beam geometry":
        "Kiriş geometrisi",
    "Beam geometry {0:03d}":
        "Kiriş geometrisi {0:03d}",
    "Beam-axis diagnostics":
        "Kiriş ekseni tanıları",
    "Beams":
        "Kirişler",
    "Boundary review required":
        "Sınır incelemesi gerekli",
    "CAD drawing could not be opened":
        "CAD çizimi açılamadı",
    "CAD drawings (*.dxf *.dwg)":
        "CAD çizimleri (*.dxf *.dwg)",
    "CAD load failed":
        "CAD yükleme başarısız",
    "Calibrate":
        "Kalibre et",
    "Calibrate custom scale…":
        "Özel ölçek kalibrasyonu…",
    "Calibrate drawing scale":
        "Çizim ölçeğini kalibre et",
    "Calibration":
        "Kalibrasyon",
    "Calibration analysis region must be finite WCS bounds":
        "Kalibrasyon analiz bölgesi sonlu WCS sınırları olmalı",
    "Calibration applied and saved for this {0}":
        "Kalibrasyon uygulandı ve şunun için kaydedildi: {0}",
    "Calibration applied but could not be saved: {0}":
        "Kalibrasyon uygulandı ama kaydedilemedi: {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Kalibrasyon uygulandı; kaynak özeti yok, bu yüzden kaydedilmedi",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "Kalibrasyon seçili bir bölgeye ait; temizleyin ya da o bölgeyi analiz edin",
    "Calibration consistency tolerance":
        "Kalibrasyon tutarlılık toleransı",
    "Calibration history unavailable: {0}":
        "Kalibrasyon geçmişi kullanılamıyor: {0}",
    "Calibration invalid: {0}":
        "Kalibrasyon geçersiz: {0}",
    "Calibration is inconsistent; analysis stopped":
        "Kalibrasyon tutarsız; analiz durduruldu",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Kalibrasyon uygulanmadı: her referans ucu seçili WCS bölgesinin içinde olmalı.",
    "Calibration point selection cancelled":
        "Kalibrasyon nokta seçimi iptal edildi",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Kalibrasyon referans uçları seçili WCS bölgesinin içinde olmalı",
    "Calibration references":
        "Kalibrasyon referansları",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Kalibrasyon kapsamı: seçili WCS analiz bölgesi. Bölge dışındaki ölçüler bağlam için görünür kalır ve toplu öneri işlemlerine katılmaz.",
    "Calibration status":
        "Kalibrasyon durumu",
    "Calibration store contains a non-object record":
        "Kalibrasyon deposunda nesne olmayan bir kayıt var",
    "Calibration store contains a non-object reference":
        "Kalibrasyon deposunda nesne olmayan bir referans var",
    "Calibration store contains an invalid reference: {0}":
        "Kalibrasyon deposunda geçersiz bir referans var: {0}",
    "Calibration store contains an invalid source record":
        "Kalibrasyon deposunda geçersiz bir kaynak kaydı var",
    "Calibration store has an unsupported or invalid format":
        "Kalibrasyon deposunun biçimi desteklenmiyor ya da geçersiz",
    "Calibration store physical-evidence metadata conflicts":
        "Kalibrasyon deposundaki fiziksel kanıt bilgileri çelişiyor",
    "Calibration store physical-verification flag is invalid":
        "Kalibrasyon deposundaki fiziksel doğrulama işareti geçersiz",
    "Calibration store reference has an unsupported source type":
        "Kalibrasyon deposundaki referansın kaynak türü desteklenmiyor",
    "Calibration store reference has invalid WCS coordinates":
        "Kalibrasyon deposundaki referansın WCS koordinatları geçersiz",
    "Calibration store reference has invalid physical distance":
        "Kalibrasyon deposundaki referansın fiziksel mesafesi geçersiz",
    "Calibration store reference has invalid uncertainty":
        "Kalibrasyon deposundaki referansın belirsizliği geçersiz",
    "Calibration store reference has invalid unit or source provenance":
        "Kalibrasyon deposundaki referansın birimi ya da kaynak bilgisi geçersiz",
    "Calibration store reference is missing required fields":
        "Kalibrasyon deposundaki referansta zorunlu alanlar eksik",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "Pencere açıkken seçili WCS bölgesi değiştiği için kalibrasyon uygulanmadı.",
    "Cancel active interaction":
        "Etkin etkileşimi iptal et",
    "Cancel analysis":
        "Analizi iptal et",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "İptal istendi; iş bir sonraki güvenli noktada duracak ve kısmi sonuçlar atılacak",
    "Cancelled":
        "İptal edildi",
    "Category":
        "Kategori",
    "Class confidence":
        "Sınıf güveni",
    "Classification categories; not verified physical member counts":
        "Sınıflandırma kategorileri; doğrulanmış fiziksel eleman sayıları değil",
    "Clear active calibration":
        "Etkin kalibrasyonu temizle",
    "Clear calibration":
        "Kalibrasyonu temizle",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Etkin ölçek varsayımını ve eskimiş analizi temizle; kayıtlı kalibrasyon geçmişi korunur",
    "Closed axis-bubble cycle {0:03d}":
        "Kapalı aks balonu çevrimi {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Kapalı aks balonu çevrimi {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Kapalı kaynak WCS dış çizgisi; aks etiketi {0} #{1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Kapalı kaynak kontur; yalnız geometrik şekil adayı · ham CAD birimi",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Geçerli okuma ya da analiz güvenli iptal noktasına ulaşınca kapanıyor…",
    "Column candidate":
        "Kolon adayı",
    "Column-center reference":
        "Kolon merkezi referansı",
    "Columns":
        "Kolonlar",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Yalnız kaynak çizimin görünürlüğünü denetler. Analiz girdi katmanları yukarıda seçilir; analiz katmanları sonuç panelinden ayrıca denetlenir.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Koordinat referansı {0:03d} · geçici etiket {1}",
    "Coordinates":
        "Koordinatlar",
    "Counters":
        "Sayaçlar",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0}; katman {1}; stil {2}; {3}{4}; yalnız çizimden türetilmiş öneri",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (etkin model alanı çarpanı {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}); geometrik varsayım: {2}; analiz birimi: {3}; geometri ve koordinatlar {4} kalır",
    "DXF definition points; type unsupported":
        "DXF tanım noktaları; tür desteklenmiyor",
    "DXF drawings (*.dxf)":
        "DXF çizimleri (*.dxf)",
    "DXF file to open":
        "Açılacak DXF dosyası",
    "DXF type":
        "DXF türü",
    "Details":
        "Ayrıntılar",
    "Dim source drawing behind results":
        "Sonuçların arkasında kaynak çizimi soluklaştır",
    "Dimension diagnostics":
        "Ölçü tanıları",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Ölçü tabanlı ölçek önerileri · her grubu ve çelişkiyi inceleyin",
    "Displayed extent":
        "Gösterilen kapsam",
    "Distinct WCS reference spans":
        "Ayrı WCS referans açıklıkları",
    "Drag a rectangle to select a region in world coordinates":
        "Dünya koordinatlarında bölge seçmek için dikdörtgen sürükleyin",
    "Drawing changed while a read-only working snapshot was being created":
        "Salt okunur çalışma kopyası oluşturulurken çizim değişti",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "Çizim yüklenirken değişti; yüklenen veri atıldı",
    "Drawing content changed during analysis; the result was discarded":
        "Analiz sırasında çizim içeriği değişti; sonuç atıldı",
    "Drawing header and geometry disagree on units":
        "Çizim başlığı ile geometri birimde uyuşmuyor",
    "Drawing information":
        "Çizim bilgisi",
    "Drawing information…":
        "Çizim bilgisi…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "Çizim yüklenene kadar çizimden nokta seçilemez.",
    "Drawing scale requires unit review":
        "Çizim ölçeği birim incelemesi gerektiriyor",
    "Drawing-derived section dimensions":
        "Çizimden türetilmiş kesit ölçüleri",
    "ESTIMATE · not source CAD":
        "TAHMİN · kaynak CAD değil",
    "End support evidence":
        "Uç mesnet kanıtı",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "Görünür geometri yakınında uç nokta ve orta nokta yakalama kullanılabilir. Ölçü önerileri çizimden türetilmiş varsayımlardır, bağımsız fiziksel kanıt değildir. {0}",
    "Engine layer mapping":
        "Motor katman eşlemesi",
    "Enter both X and Y coordinates":
        "Hem X hem Y koordinatını girin",
    "Enter one or more known physical distances between raw WCS points":
        "Ham WCS noktaları arasında bilinen bir ya da daha çok fiziksel mesafe girin",
    "Enter the source of the independently known physical distance.":
        "Bağımsız olarak bilinen fiziksel mesafenin kaynağını girin.",
    "Error":
        "Hata",
    "Estimate · {0} column centers":
        "Tahmin · {0} kolon merkezi",
    "Evidence":
        "Kanıt",
    "Evidence class":
        "Kanıt sınıfı",
    "Evidence level":
        "Kanıt düzeyi",
    "Exact geometry measurement":
        "Kesin geometri ölçümü",
    "Explicit analysis layer mapping":
        "Açık analiz katman eşlemesi",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Yalnız kullanıcı beyanı. Çizim ölçüleri ve DIMLFAC önerileri bu düzeye çıkamaz.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Doğrulanmamış kolon merkezi referanslarını ayrı AKS_TAHMIN katmanına kesikli geometri olarak açıkça aktar",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Patlatılmış LINE/TEXT ölçü adayları · kaynak geometriyi inceleyin; kalibrasyon kanıtı değil",
    "Export analysis DXF":
        "Analiz DXF'ini dışa aktar",
    "Export analysis DXF…":
        "Analiz DXF'ini dışa aktar…",
    "Export failed":
        "Dışa aktarma başarısız",
    "Extent meaning":
        "Kapsamın anlamı",
    "File":
        "Dosya",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "Dosya: {0}\nDXF sürümü: {1}\n$INSUNITS ham başlık kodu: {2!r} (yalnız bilgi; birim çıkarımı yapılmaz)\n\nModel alanı nesneleri: {3:,}\nGösterilen geometri örnekleri: {4:,}\nGösterilen katmanlar: {5}\nYükleme: {6:.3f} s ayrıştırma + {7:.3f} s sahne kurulumu\nRSS artışı / süreç tepesi: {8} / {9} MiB\n\n{10}\nGösterilen türler: {11}\n\nÇizilmeyen / desteklenmeyen sayılar: {12}\n\nGösterim sınırları: eğri parçalama yaklaşıktır; yazı glifleri yerel sistem yazı tipi ölçülerini kullanır; nesne çizgi tipi/kalınlığı ve bazı ölçekli/dinamik blok davranışları tam yansıtılmaz. Bu, salt okunur bir inceleme görünümüdür; CAD düzenleyicisi ya da analiz sonucu değildir.",
    "Filter layers…":
        "Katmanları süz…",
    "Finding":
        "Bulgu",
    "Fit drawing":
        "Çizimi sığdır",
    "Fit drawing (F)":
        "Çizimi sığdır (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Başlığından (… KALIP PLANI) ve üstündeki kolonlardan bulunan kat planları. Birini seçmek bölgesini seçer; analizden önce çerçeveyi kontrol edin.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Geometrik puan={0}; alternatifler={1}; alternatif geometri={2}; metin WCS={3}; metin sınırları={4}; uzatma çizgileri={5}; ölçü çizgileri={6}; ölçek aralıkları={7}; Yalnız çizim içi varsayım; fiziksel referans girmeden önce bağımsız doğrulayın.",
    "Geometric shape":
        "Geometrik şekil",
    "Geometric shape confidence":
        "Geometrik şekil güveni",
    "Geometric shape only · physical wall type unverified":
        "Yalnız geometrik şekil · fiziksel perde türü doğrulanmadı",
    "Geometric unit evidence is conflicting":
        "Geometrik birim kanıtları çelişiyor",
    "Geometric unit hypothesis":
        "Geometrik birim varsayımı",
    "Geometry matching scale warning":
        "Geometri eşleştirme ölçek uyarısı",
    "Geometry measurement unit":
        "Geometri ölçü birimi",
    "Grid label":
        "Aks etiketi",
    "Grid label WCS":
        "Aks etiketi WCS",
    "Grid label handle":
        "Aks etiketi handle'ı",
    "Grid label layer":
        "Aks etiketi katmanı",
    "Group {0} ({1})":
        "Grup {0} ({1})",
    "Handle / layer":
        "Handle / katman",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "Başlık $INSUNITS={0} ({1}); bu, seçilen fiziksel birimi doğrulamaz.",
    "Header unit":
        "Başlık birimi",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Başlık birimi tanımsız/belirtilmemiş; kalibrasyon kullanıcı varsayımı olarak kalır.",
    "Hide All":
        "Tümünü gizle",
    "Horizontal":
        "Yatay",
    "I independently verified this distance from an external physical reference":
        "Bu mesafeyi dış bir fiziksel referanstan bağımsız olarak doğruladım",
    "INSERT chain":
        "INSERT zinciri",
    "INSUNITS unset":
        "INSUNITS tanımsız",
    "Information":
        "Bilgi",
    "Initial raw-coordinate view window":
        "Başlangıç görünüm penceresi (ham koordinat)",
    "Insufficient geometric evidence for selected unit":
        "Seçilen birim için geometrik kanıt yetersiz",
    "Known physical distance":
        "Bilinen fiziksel mesafe",
    "L-shaped contour":
        "L biçimli kontur",
    "Label references were inconsistent; scale not used":
        "Etiket referansları tutarsızdı; ölçek kullanılmadı",
    "Label rejection diagnostics":
        "Etiket reddi tanıları",
    "Label scale could not be used: {0}":
        "Etiket ölçeği kullanılamadı: {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Etiket ölçeği kullanılmadı; birim seçin ya da elle kalibre edin",
    "Layer":
        "Katman",
    "Layers":
        "Katmanlar",
    "Load saved calibration":
        "Kayıtlı kalibrasyonu yükle",
    "Loaded read-only · {0:.2f}s · {1}":
        "Salt okunur yüklendi · {0:.2f} s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Salt okunur yüklendi · {0:.2f} s · {1} desteklenmeyen/çizilmeyen nesne örneği · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Tam kaynak yolu ve içerik özeti için kayıtlı referanslar yüklendi. Uygulamadan önce inceleyin.",
    "Low evidence · not a source axis":
        "Düşük kanıt · kaynak aks değil",
    "Low-evidence references":
        "Düşük kanıtlı referanslar",
    "MINSERT placement":
        "MINSERT yerleşimi",
    "Measurement confidence":
        "Ölçü güveni",
    "Measurement unit basis":
        "Ölçü birimi tabanı",
    "Multi-column axis estimates":
        "Çok kolonlu aks tahminleri",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "Bu bölgede birden çok DIMENSION ölçek grubu var; uzamsal olarak tutarlı bir alt bölge seçin ya da referansları tek tek seçin.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "Bu bölgede birden çok sayısal ölçek grubu var. Uzamsal olarak tutarlı bir alt bölge seçin ya da önerileri tek tek seçin.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Sıradaki adım: birimi seçin, sonra Analiz → Analiz bölgesi seç ile bir kat planını çevreleyin ve Seçili bölgeyi analiz et'e basın (dosya tek plansa Tüm çizimi analiz et)",
    "No analysis result":
        "Analiz sonucu yok",
    "No calibration references entered":
        "Kalibrasyon referansı girilmedi",
    "No calibration references entered. {0}":
        "Kalibrasyon referansı girilmedi. {0}",
    "No drawing":
        "Çizim yok",
    "No multi-geometry scale group.":
        "Çok geometrili ölçek grubu yok.",
    "No result":
        "Sonuç yok",
    "No result yet":
        "Henüz sonuç yok",
    "No successful analysis result is available to export":
        "Dışa aktarılacak başarılı analiz sonucu yok",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "Bu bölgede kullanılabilir DIMENSION referansı yok. Bunun yerine bilinen yerel bir WCS açıklığı kullanın.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "Seçili bölgenin içinde kullanılabilir DIMENSION referansı yok; bunun yerine bilinen yerel bir WCS açıklığı kullanın.",
    "No usable dimension-based scale group was found.":
        "Kullanılabilir ölçü tabanlı ölçek grubu bulunamadı.",
    "No usable dimension-derived scale proposal was found.":
        "Kullanılabilir ölçüden türetilmiş ölçek önerisi bulunamadı.",
    "None recorded":
        "Kayıt yok",
    "Not checked":
        "Denetlenmedi",
    "Not selected":
        "Seçilmedi",
    "Not stated":
        "Belirtilmedi",
    "Objects":
        "Nesne",
    "One reference; not cross-checked and not physically verified.":
        "Tek referans; çapraz denetlenmedi ve fiziksel olarak doğrulanmadı.",
    "Only DXF and DWG drawings are supported":
        "Yalnız DXF ve DWG çizimleri desteklenir",
    "Open CAD drawing":
        "CAD çizimi aç",
    "Open DXF (Ctrl+O)":
        "DXF aç (Ctrl+O)",
    "Open DXF / DWG…":
        "DXF / DWG aç…",
    "Open a DXF or DWG before analysis":
        "Analizden önce bir DXF ya da DWG açın",
    "Open a drawing before calibrating its scale":
        "Ölçeğini kalibre etmeden önce bir çizim açın",
    "Original WCS region":
        "Özgün WCS bölgesi",
    "Original message":
        "Özgün ileti",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Sahibinin incelediği proje ölçüleri çizimden türetilmiş kesit ölçülerini destekliyor. Bağımsız fiziksel doğrulama ve fiziksel ön kontroller ayrıdır.",
    "Paired line geometry":
        "Çift çizgi geometrisi",
    "Paired source LINE handles":
        "Çift kaynak LINE handle'ları",
    "Parent INSERT handle":
        "Üst INSERT handle'ı",
    "Physical beam verified":
        "Fiziksel kiriş doğrulandı",
    "Physical dimensions":
        "Fiziksel ölçüler",
    "Physical distance":
        "Fiziksel mesafe",
    "Physical prescreen reason":
        "Fiziksel ön kontrol nedeni",
    "Physical prescreen status":
        "Fiziksel ön kontrol durumu",
    "Physical scale confidence":
        "Fiziksel ölçek güveni",
    "Physical section dimensions (scale hypothesis)":
        "Fiziksel kesit ölçüleri (ölçek varsayımı)",
    "Physical type":
        "Fiziksel tür",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Görünümde WCS noktası {0}'ı seçin; ESC nokta seçimini iptal eder.",
    "Pick point {0} on drawing…":
        "Çizimde {0} noktasını seçin…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "{0} noktasını seçin; uç/orta nokta yakalama etkin. ESC iptal eder.",
    "Placement ID":
        "Yerleşim kimliği",
    "Placement column":
        "Yerleşim sütunu",
    "Placement row":
        "Yerleşim satırı",
    "Point selection cancelled; calibration references were unchanged.":
        "Nokta seçimi iptal edildi; kalibrasyon referansları değişmedi.",
    "Point {0}":
        "Nokta {0}",
    "Pre-screen: {0}":
        "Ön kontrol: {0}",
    "Properties":
        "Özellikler",
    "Property":
        "Özellik",
    "Proximity candidate only":
        "Yalnız yakınlık adayı",
    "Quit":
        "Çık",
    "Raw WCS axis endpoints":
        "Ham WCS aks uçları",
    "Raw corners WCS":
        "Ham köşeler WCS",
    "Raw dimensions":
        "Ham ölçüler",
    "Raw section dimensions":
        "Ham kesit ölçüleri",
    "Raw span":
        "Ham açıklık",
    "Raw units per physical unit":
        "Fiziksel birim başına ham birim",
    "Raw world coordinate in the source drawing":
        "Kaynak çizimdeki ham dünya koordinatı",
    "Raw → candidate":
        "Ham → aday",
    "Re-running with label scale {0}, column layer {1}…":
        "Etiket ölçeği {0}, kolon katmanı {1} ile yeniden çalıştırılıyor…",
    "Read-only desktop DXF viewer prototype":
        "Salt okunur masaüstü DXF görüntüleyici prototipi",
    "Reading CAD drawing…":
        "CAD çizimi okunuyor…",
    "Reason":
        "Neden",
    "Reason code / text":
        "Neden kodu / metni",
    "Rectangular contour":
        "Dikdörtgen kontur",
    "Reference not added: {0}":
        "Referans eklenmedi: {0}",
    "Reference source":
        "Referans kaynağı",
    "Reference {0}":
        "Referans {0}",
    "Region":
        "Bölge",
    "Region selection is too small":
        "Bölge seçimi çok küçük",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Bölge '{0}' olarak ayarlandı. Turuncu çerçeveyi kontrol edin, sonra Seçili bölgeyi analiz et.",
    "Region: not selected":
        "Bölge: seçilmedi",
    "Region: whole drawing (single floor plan)":
        "Bölge: tüm çizim (tek kat planı)",
    "Regulatory status":
        "Yönetmelik durumu",
    "Remove selected":
        "Seçileni kaldır",
    "Result":
        "Sonuç",
    "Review status":
        "İnceleme durumu",
    "Run the existing analysis engine without blocking the interface":
        "Mevcut analiz motorunu arayüzü kilitlemeden çalıştır",
    "Running existing engine…":
        "Mevcut motor çalışıyor…",
    "SOURCE CAD geometry":
        "KAYNAK CAD geometrisi",
    "Saved calibration record is invalid: {0}":
        "Kayıtlı kalibrasyon kaydı geçersiz: {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Tam kaynak yolu ve özet için kayıtlı referanslar yüklendi; {0}. Uygulamadan önce inceleyin.",
    "Scale evidence level":
        "Ölçek kanıt düzeyi",
    "Scale found in column labels":
        "Kolon yazılarında ölçek bulundu",
    "Scale group":
        "Ölçek grubu",
    "Scale groups":
        "Ölçek grupları",
    "Scale hypotheses (raw/cm)":
        "Ölçek varsayımları (ham/cm)",
    "Scale source":
        "Ölçek kaynağı",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "Kapsam yalnız DIMENSION WCS tanım noktalarından ve seçili analiz dikdörtgeninden belirlenir.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Kapsam notu: {0} DIMENSION nesnesi blok tanımlarında; model alanı ölçek önerilerine katılmaz.",
    "Section note evidence":
        "Kesit notu kanıtı",
    "Section note within notation precision; unresolved":
        "Kesit notu yazım hassasiyeti içinde; çözülmedi",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Önce dikdörtgen bir analiz bölgesi seçin ya da Analiz → Tüm çizimi tek kat planı olarak analiz et'i kullanın",
    "Select analysis region (drag rectangle)":
        "Analiz bölgesi seç (dikdörtgen sürükle)",
    "Select analysis region…":
        "Analiz bölgesi seç…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Bu referansı eklemeden önce WCS noktaları A ve B'yi seçin ya da girin.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "{0} analizinde kullanılacak kaynak katmanı seçin. Bu, kaynak katman görünürlüğünden bağımsızdır.",
    "Selected analysis unit":
        "Seçili analiz birimi",
    "Selected source text · handle {0}":
        "Seçili kaynak metin · handle {0}",
    "Selected unit conflicts with drawing header":
        "Seçilen birim çizim başlığıyla çelişiyor",
    "Selected unit differs from geometric hypothesis":
        "Seçilen birim geometrik varsayımdan farklı",
    "Selected {0} · source handle {1}":
        "Seçili {0} · kaynak handle {1}",
    "Selection source":
        "Seçim kaynağı",
    "Separate output required":
        "Ayrı çıktı gerekli",
    "Severity":
        "Önem",
    "Show All":
        "Tümünü göster",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "{0} analiz katmanlarını göster ya da gizle; kaynak çizim katmanları ayrıca denetlenir",
    "Show source drawing":
        "Kaynak çizimi göster",
    "Show/hide layer {0}":
        "{0} katmanını göster/gizle",
    "Some geometry was excluded by region policy":
        "Bazı geometriler bölge kuralıyla dışlandı",
    "Source / provenance":
        "Kaynak / köken",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Kaynak A={0}; B={1}; kalibrasyon A={2}; B={3}; DIMENSION ölçümü={4}; DIMTYPE={5}; koordinat tabanı={6}; DIMLFAC ham={7}; etkin={8}; ham geçersiz kılma={9!r}",
    "Source WCS outline vertices":
        "Kaynak WCS dış çizgi köşeleri",
    "Source axes":
        "Kaynak akslar",
    "Source axis":
        "Kaynak aks",
    "Source axis {0:03d} · {1}":
        "Kaynak aks {0:03d} · {1}",
    "Source closed-cycle topology":
        "Kaynak kapalı çevrim topolojisi",
    "Source cycle handles":
        "Kaynak çevrim handle'ları",
    "Source drawing changed after it was loaded; reload before analysis":
        "Kaynak çizim yüklendikten sonra değişti; analizden önce yeniden yükleyin",
    "Source drawing label matched":
        "Kaynak çizim etiketi eşleşti",
    "Source drawing remains read-only; generated DXF output is temporary":
        "Kaynak çizim salt okunur kalır; üretilen DXF çıktısı geçicidir",
    "Source drawing semantic candidate":
        "Kaynak çizim anlamsal adayı",
    "Source entity INSERT contexts":
        "Kaynak nesne INSERT bağlamları",
    "Source entity type":
        "Kaynak nesne türü",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "Kaynak geometri çelişen standart birim varsayımlarını destekliyor. Seçilen birim analiz varsayımı olarak kalır, doğrulanmış fiziksel ölçek değildir.",
    "Source geometry type":
        "Kaynak geometri türü",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Kaynak geometri {0}{1}; ölçüler {2} ham çizim birimi; {3}",
    "Source handle":
        "Kaynak handle",
    "Source handle unresolved":
        "Kaynak handle çözülmedi",
    "Source handles":
        "Kaynak handle'lar",
    "Source handles unavailable":
        "Kaynak handle'lar yok",
    "Source label handle":
        "Kaynak etiket handle'ı",
    "Source label layer":
        "Kaynak etiket katmanı",
    "Source label text":
        "Kaynak etiket metni",
    "Source layer visibility is independent":
        "Kaynak katman görünürlüğü bağımsızdır",
    "Source layers":
        "Kaynak katmanlar",
    "Source of the known physical distance":
        "Bilinen fiziksel mesafenin kaynağı",
    "Source relation resolved":
        "Kaynak ilişkisi çözüldü",
    "Source relations":
        "Kaynak ilişkileri",
    "Source semantic evidence":
        "Kaynak anlamsal kanıtı",
    "Source symbol topology · excluded from beam results":
        "Kaynak sembol topolojisi · kiriş sonuçlarından dışlandı",
    "Source topology review":
        "Kaynak topoloji incelemesi",
    "Source topology · excluded from beam candidates":
        "Kaynak topoloji · kiriş adaylarından dışlandı",
    "Source-axis geometry diagnostics":
        "Kaynak aks geometri tanıları",
    "Status":
        "Durum",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Özet",
    "Supporting source handles":
        "Destekleyen kaynak handle'lar",
    "T-shaped contour":
        "T biçimli kontur",
    "Technical axis candidate":
        "Teknik aks adayı",
    "Technical axis record":
        "Teknik aks kaydı",
    "Technical class":
        "Teknik sınıf",
    "Technical finding code":
        "Teknik bulgu kodu",
    "Technical geometry status":
        "Teknik geometri durumu",
    "Technical region policy":
        "Teknik bölge kuralı",
    "Technical shape code":
        "Teknik şekil kodu",
    "Technical source-label status":
        "Teknik kaynak etiketi durumu",
    "Text handle / value":
        "Metin handle'ı / değeri",
    "The active calibration changed; previous analysis results were cleared.":
        "Etkin kalibrasyon değişti; önceki analiz sonuçları temizlendi.",
    "The current engine stage completed; no partial result was accepted.":
        "Geçerli motor aşaması tamamlandı; kısmi sonuç kabul edilmedi.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "Başlık ile geometri tabanlı birim varsayımı uyuşmuyor. Fiziksel birimler çözülmedi.",
    "The original source entity could not be resolved with sufficient confidence.":
        "Özgün kaynak nesne yeterli güvenle çözülemedi.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "Seçili analiz birimi DXF başlığıyla çelişiyor. Seçilen birim korundu; fiziksel birimler doğrulanmadı.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "Seçilen birim geometri tabanlı varsayımdan farklı. Otomatik birim değişikliği uygulanmadı.",
    "The source drawing cannot be used as the analysis output target.":
        "Kaynak çizim analiz çıktısının hedefi olarak kullanılamaz.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "Birim otomatik belirlenemedi, ancak {0} kolon yazısı çizilen şekillerle tek bir standart ölçekte uyuşuyor:\n\n    Ölçek: {1}  (çizim birimi başına {2:g} cm)\n    Kolon katmanı: {3}\n    Okunan yazılar: {4}\n\nAntetteki ölçeği kontrol edin (ör. 1/50). Uyuyorsa analiz bu ölçeği kalibrasyon olarak kullanır. Ölçek çizimden okunmuştur, fiziksel olarak doğrulanmamıştır; rapor bu uyarıyı korur.\n\nBu ölçekle analiz edilsin mi?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "Seçilen birimi doğrulamaya yetecek bağımsız geometri yok. Fiziksel ölçüler doğrulanmadı.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Bunlar çizimden türetilmiş varsayımlardır; örtüşen gösterim yuvarlama aralıklarına ve ayrı kaynak handle'larına göre gruplanmıştır; tekrarlanan grafikler bağımsız kanıt değildir. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Bu dosyada {0} kat planı var: Analiz araç çubuğundaki Plan listesinden birini seçin (tüm dosyayı tek plan olarak analiz etmek anlamsızdır)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        'Bu dosyada kat planının yanında başlıklı başka çizimler de var (kesit, detay, tablo): yalnız planın analiz edilmesi için Analiz araç çubuğundaki Plan listesinden onu seçin',
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Bu düşey geometri bir analiz adayıdır; fiziksel taşıyıcı türü çözülmedi.",
    "Topology evidence":
        "Topoloji kanıtı",
    "U-shaped contour":
        "U biçimli kontur",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "BİRİM BELİRSİZ · otomatik birim seçimi durdu",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "BİRİM BELİRSİZ — otomatik analiz durdu; birim çıkarılmadı",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "BİRİM DOĞRULANMADI · DXF $INSUNITS={0} ({1}); başlık bilgisi fiziksel birimi doğrulamaz",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "BİRİM: KALİBRASYON TUTARSIZ — analiz durduruldu",
    "UNIT: not analyzed":
        "BİRİM: analiz edilmedi",
    "Uncertain":
        "Belirsiz",
    "Uncertainty":
        "Belirsizlik",
    "Unclassified source-axis geometry":
        "Sınıflanmamış kaynak aks geometrisi",
    "Unit":
        "Birim",
    "Unit confidence":
        "Birim güveni",
    "Unit confidence details":
        "Birim güveni ayrıntıları",
    "Unit safety":
        "Birim güvenliği",
    "Unit selection and DXF header conflict remain visible here":
        "Birim seçimi ve DXF başlığı çelişkisi burada görünür kalır",
    "Unit status code":
        "Birim durum kodu",
    "Unit status unavailable — analysis failed":
        "Birim durumu yok — analiz başarısız",
    "Unit status: not analyzed":
        "Birim durumu: analiz edilmedi",
    "Unresolved":
        "Çözülmedi",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "Dosya yalnız tek kat planı içeriyorsa kullanın (kesit ya da detay yok); bölge seçmek gerekmez",
    "User-selected unit":
        "Kullanıcının seçtiği birim",
    "User-selected unit agrees with header":
        "Kullanıcının seçtiği birim başlıkla uyuşuyor",
    "User-selected unit conflicts with header":
        "Kullanıcının seçtiği birim başlıkla çelişiyor",
    "User-selected unit conflicts with header and geometry hypothesis":
        "Kullanıcının seçtiği birim başlık ve geometri varsayımıyla çelişiyor",
    "User-selected unit; header unit unknown":
        "Kullanıcının seçtiği birim; başlık birimi bilinmiyor",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "Kullanıcının verdiği kalibrasyon açık bir ölçek varsayımıdır. WCS koordinatları ve geometri ham kalır; INSUNITS çelişkileri ve fiziksel kontrol kısıtları etkin kalır. Fiziksel kanıt kullanıcı beyanıdır, yazılımca denetlenmemiştir.",
    "Vertical":
        "Düşey",
    "Vertical candidate {0:03d} · {1}":
        "Düşey aday {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Düşey sınıflar: kolon {0}",
    "Vertical geometry":
        "Düşey geometri",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Düşey geometri yolları: {0} kolon yolu kaydı + {1} perde yolu kaydı; {2} tekil düşey geometri. Kiriş çiftleri {3} geometrik + {4} belirsiz; aks motoru ayrıca: {5} düşey / {6} yatay ({7})",
    "Vertical-element class requires review":
        "Düşey eleman sınıfı inceleme gerektiriyor",
    "View":
        "Görünüm",
    "View tools":
        "Görünüm araçları",
    "WCS aligned definition points":
        "WCS hizalı tanım noktaları",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "WCS kapalı dış çizgi; çift kaynak LINE'lar {0}; aks etiketi TEXT #{1}; kiriş olarak sınıflanmadı",
    "WCS coordinate {0}; source geometry":
        "WCS koordinatı {0}; kaynak geometri",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "WCS koordinatı {0}; destekleyen kolonlar {1}; destek yayılımı {2}",
    "WCS coordinates; raw drawing units":
        "WCS koordinatları; ham çizim birimi",
    "WCS point {0}":
        "WCS noktası {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "WCS bölgesi: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "WCS açıklığı",
    "WCS witness points projected along OCS dimension direction":
        "OCS ölçü yönünde izdüşürülmüş WCS uzatma noktaları",
    "Wait for or cancel the current analysis before changing the region.":
        "Bölgeyi değiştirmeden önce geçerli analizin bitmesini bekleyin ya da iptal edin.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Kalibrasyonu temizlemeden önce çalışan analizin bitmesini bekleyin ya da iptal edin.",
    "Wait for the current analysis to finish before opening another drawing":
        "Başka bir çizim açmadan önce geçerli analizin bitmesini bekleyin",
    "Wall candidates":
        "Perde adayları",
    "Wall shape {0:03d} · {1}":
        "Perde şekli {0:03d} · {1}",
    "Wall-shape candidate":
        "Perde şekli adayı",
    "Wall-type candidate":
        "Perde türü adayı",
    "Walls":
        "Perdeler",
    "Warning":
        "Uyarı",
    "Whole drawing = one plan":
        "Tüm çizim = tek plan",
    "Witness + baseline handles":
        "Uzatma + ölçü çizgisi handle'ları",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Tahmini aksları DXF'e yaz (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (ham çizim birimi)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (ham çizim birimi)",
    "Zoom in":
        "Yakınlaştır",
    "Zoom in (+)":
        "Yakınlaştır (+)",
    "Zoom out":
        "Uzaklaştır",
    "Zoom out (−)":
        "Uzaklaştır (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "sınır kutusu {0}; {1} — {2}; {3} ham birim",
    "boundary review {0}":
        "sınır incelemesi {0}",
    "display text unavailable":
        "gösterim metni yok",
    "free WCS point · no snap within 14 screen pixels":
        "serbest WCS noktası · 14 ekran pikseli içinde yakalama yok",
    "no detail heading":
        "detay başlığı yok",
    "non-finite WCS definition point":
        "sonlu olmayan WCS tanım noktası",
    "non-finite dimension measurement or projected point":
        "sonlu olmayan ölçü değeri ya da izdüşüm noktası",
    "non-positive or non-finite dimension data":
        "pozitif ya da sonlu olmayan ölçü verisi",
    "original definition points retained":
        "özgün tanım noktaları korundu",
    "owner-reviewed drawing scale":
        "sahibinin incelediği çizim ölçeği",
    "section note {0} #{1}":
        "kesit notu {0} #{1}",
    "selected region and exact source hash":
        "seçili bölge ve tam kaynak özeti",
    "unrepresentable dimension scale proposal":
        "gösterilemeyen ölçü ölçek önerisi",
    "unverified scale hypothesis":
        "doğrulanmamış ölçek varsayımı",
    "user-attested external references":
        "kullanıcı beyanlı dış referanslar",
    "virtual/no handle":
        "sanal/handle yok",
    "wall candidates {0}":
        "perde adayı {0}",
    "whole drawing and exact source hash":
        "tüm çizim ve tam kaynak özeti",
    "zero DIMLFAC cannot produce a usable length proposal":
        "sıfır DIMLFAC kullanılabilir uzunluk önerisi üretemez",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "Ölçüden türetilmiş {0} ölçek grubu listelendi; hiçbiri uygulanmadı.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} ayrı WCS açıklığı; yalnız sayısal tutarlılık, fiziksel doğrulama değil.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} ayrı referans kullanıcı tarafından dışarıdan doğrulanmış olarak beyan edildi. Yazılım bu kaynakları bağımsız denetlemedi.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} hata, {1} uyarı, {2} not. Sayılar geometrik adaylardır, doğrulanmış elemanlar değil.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} çok geometrili grup; en büyüğü: {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} eşlenmiş kiriş ({1} tanesi kaynak etiketli)",
    "{0} plans found — choose…":
        "{0} plan bulundu — seçin…",
    "{0} to review":
        "{0} inceleme bekliyor",
    "{0} vertical elements: ":
        "{0} düşey eleman: ",
    "{0} wall candidates":
        "{0} perde adayı",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1}: {2} bağımsız kaynak geometri / {3} etiket",
    "{0} · source label {1} · physical member unverified":
        "{0} · kaynak etiketi {1} · fiziksel eleman doğrulanmadı",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0}: 1 {1} = {2:.12g} ham CAD birimi. Ham WCS geometrisi değişmedi. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0}: çelişen ya da yetersiz referanslar. Analiz çalışmayacak.",
    "Language / Dil":
        "Dil / Language",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Dili değiştirmeden önce süren okuma ya da analizin bitmesini bekleyin.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Bu çalıştırmanın arayüz dili (tr, en, de, fr, it, es ya da sv); açılışta okunur",
    "Use":
        "Kullan",
    "On":
        "Açık",
    "{0} columns":
        "{0} kolon",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "BİRİM: ÖZEL {0} · {1:.8g} ham/birim",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "BİRİM: ÖZEL {0} · {1:.8g} ham/birim · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} gösteriliyor{3}",
    "UNIT: {0} · {1} · {2}":
        "BİRİM: {0} · {1} · {2}",
    "none":
        "yok",
    "unavailable":
        "yok",
    "unresolved":
        "çözülmedi",
    "Displayed category":
        "Gösterilen kategori",
    "Displayed result":
        "Gösterilen sonuç",
    "Displayed evidence":
        "Gösterilen kanıt",
    "Source handle(s)":
        "Kaynak handle'ları",
    "Display details":
        "Gösterim ayrıntıları",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir.\n\nKalıp planını AutoCAD'de ayrı bir DWG/DXF dosyasına aktararak (WBLOCK) hazırlayın. Sonra açın: Dosya → DXF / DWG aç… (Ctrl+O), son açılan dosyalar ya da bir .dxf / .dwg dosyasını buraya sürükleyin.",
    "Recent files":
        "Son açılanlar",
    "Export element list (CSV)…":
        "Eleman listesini dışa aktar (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Kolon, perde ve kirişler; etiket, ölçü ve sınıflarıyla, tablo programı için",
    "CSV tables (*.csv)":
        "CSV tabloları (*.csv)",
    "{0} elements written to {1}":
        "{0} eleman yazıldı: {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Sonuçlarda ara: etiket, sınıf, handle… (Ctrl+F)",
    "Search results":
        "Sonuçlarda ara",
    "Help":
        "Yardım",
    "User guide…":
        "Kullanım kılavuzu…",
    "User guide":
        "Kullanım kılavuzu",
    "Close":
        "Kapat",
    "◀ Previous uncertain":
        "◀ Önceki belirsiz",
    "Next uncertain ▶":
        "Sonraki belirsiz ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Önceki belirsiz kayda git (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Sonraki belirsiz kayda git (F3)",
    "Next uncertain item":
        "Sonraki belirsiz kayıt",
    "Previous uncertain item":
        "Önceki belirsiz kayıt",
    "No uncertain items in the results":
        "Sonuçlarda belirsiz kayıt yok",
    "Uncertain item {0} of {1}":
        "Belirsiz kayıt {0} / {1}",
    "{0} s":
        "{0} sn",
    "{0} min {1} s":
        "{0} dk {1} sn",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "çizim okunuyor",
    "columns":
        "kolonlar",
    "walls":
        "perdeler",
    "beams":
        "kirişler",
    "classifying columns and walls":
        "kolon ve perdeler sınıflandırılıyor",
    "axes":
        "akslar",
    "writing the result":
        "sonuç yazılıyor",
    "Check":
        "Kontrol",
    "You marked this result as correct":
        "Bu sonucu doğru olarak işaretlediniz",
    "You marked this result as wrong":
        "Bu sonucu yanlış olarak işaretlediniz",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Henüz kontrol edilmedi: sağ tıklayın ya da Ctrl+1 doğru / Ctrl+2 yanlış",
    "Select a result row first":
        "Önce bir sonuç satırı seçin",
    "This row has no source handle; it cannot be marked":
        "Bu satırın kaynak handle'ı yok; işaretlenemez",
    "The check could not be saved: {0}":
        "Kontrol kaydedilemedi: {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Bu çizimde kontrol edilen sonuçlar: {0} doğru, {1} yanlış",
    "Mark as correct (Ctrl+1)":
        "Doğru olarak işaretle (Ctrl+1)",
    "Mark as wrong (Ctrl+2)":
        "Yanlış olarak işaretle (Ctrl+2)",
    "Clear check mark (Ctrl+0)":
        "Kontrol işaretini kaldır (Ctrl+0)",
    "Mark result as correct":
        "Sonucu doğru olarak işaretle",
    "Mark result as wrong":
        "Sonucu yanlış olarak işaretle",
    "Clear check mark":
        "Kontrol işaretini kaldır",
    "Open error log folder":
        "Hata günlüğü klasörünü aç",
    "The error log folder could not be created: {0}":
        "Hata günlüğü klasörü oluşturulamadı: {0}",
    "Could not open error log folder":
        "Hata günlüğü klasörü açılamadı",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "Sistem dosya yöneticisi bu klasörü açamadı:\n{0}\n\nElle açmak için Yolu kopyala seçeneğini kullanın.",
    "Copy path":
        "Yolu kopyala",
    "Export check marks (JSON)…":
        "Kontrol işaretlerini dışa aktar (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "Bu çizim için doğru/yanlış işaretleriniz, dosya adı olmadan, doğruluk ölçümü (ground truth) için",
    "No check marks for this drawing yet":
        "Bu çizimde henüz kontrol işareti yok",
    "JSON files (*.json)":
        "JSON dosyaları (*.json)",
    "{0} check marks written to {1}":
        "{0} kontrol işareti yazıldı: {1}",
    "Quick start…":
        "Hızlı başlangıç…",
    "Quick start":
        "Hızlı başlangıç",
    "Keyboard and mouse…":
        "Klavye ve fare…",
    "Keyboard and mouse":
        "Klavye ve fare",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Bir DXF ya da DWG açın (Ctrl+O, Son açılanlar ya da pencereye sürükleyin). Kaynak dosya hiç değiştirilmez.\n2. Tek planlı dosyada Tüm çizim = tek plan kullanılabilir. Paftada birden çok kat planı varsa Plan listesinden birini seçin; yoksa 1 · Bölge seç ile bir kat planının çevresine dikdörtgen çizin.\n3. 2 · Bölgeyi analiz et'e basın. Birim belirsizse (ör. kağıt metresinde çizilmiş 1/50 pafta) program kolon yazılarından okuduğu ölçeği önerir; yalnız antetteki ölçekle uyuyorsa kabul edin.\n4. Önce Özet satırını okuyun. Bir sonuç satırına çift tıklayınca o elemana yakınlaşır; Ctrl+F sonuçlarda arar.\n5. Dosya → Eleman listesini dışa aktar (CSV) tablo verir; Analiz DXF'ini dışa aktar işaretli çizimi verir.\n\nHer sınıf geometri ve etiketlerden bulunmuş bir adaydır; kullanmadan önce mühendis kontrol eder.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Ctrl+O  çizim aç\nF  çizimi sığdır\n+ / −  yakınlaştır / uzaklaştır\nFare tekerleği  imleçte yakınlaştır\nOrta tuşla sürükle  kaydır\nEsc  geçerli etkileşimi iptal et\nCtrl+F  sonuçlarda ara\nSonuca çift tıkla  elemana yakınlaş\nF3 / Shift+F3  sonraki / önceki belirsiz kayıt\nCtrl+1 / Ctrl+2 / Ctrl+0  sonucu doğru / yanlış işaretle, işareti kaldır\nF1  kullanım kılavuzu\nCtrl+Q  çık",
    "Show only this layer":
        "Yalnız bu katmanı göster",
    "Show only these {0} layers":
        "Yalnız bu {0} katmanı göster",
    "Design code":
        "Yönetmelik",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Türkiye Bina Deprem Yönetmeliği)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurocode 8, deneysel)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Perde tanımı ve minimum kolon ön tarama eşikleri; bir sonraki analizde uygulanır",
    "Design code: {0}. It applies to the next analysis.":
        "Yönetmelik: {0}. Bir sonraki analizde uygulanır.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) WCS · elle girildi",
    "{0} snap · {1} · {2}":
        "{0} yakalama · {1} · {2}",
    "Endpoint":
        "Uç nokta",
    "Midpoint":
        "Orta nokta",
    "label {0}: {1} #{2}":
        "etiket {0}: {1} #{2}",
    ", {0} uncertain":
        ", {0} belirsiz",
    "uncertain {0}":
        "belirsiz {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0}; katman {1}; DIMLFAC çözülemedi",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Kiriş etiketlerinden kiriş katmanı: {0} ({2} kiriş etiketinin {1} tanesi bu katmanda kendi genişliği kadar aralıklı iki paralel çizginin yanında). Ölçekle birlikte seçilir.",

    'Development build': 'Geliştirme sürümü',
    'Loading application modules…': 'Uygulama modülleri yükleniyor…',
    'Restoring preferences…': 'Tercihler geri yükleniyor…',
    'Preparing workspace…': 'Çalışma alanı hazırlanıyor…',
    'About SCA': 'SCA hakkında',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS erişilebilir bir ekran sağlamadı. Structural CAD Analyzer uygulamasını normal masaüstü oturumunuzda Finder üzerinden açın.',
    'Drawing region':
        'Çizim bölgesi',
    'Scale stated by labels':
        'Yazıların gösterdiği ölçek',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "Paftanın tamamı için ölçek önerilemedi. Bu çizim bölgesinde kolon yazıları {0} ölçeğini gösteriyor (kolon katmanı '{1}', {2} eşleşme). Bu bölgeyi analiz bölgesi olarak seçip analizi yeniden çalıştırın; öneri yalnız o bölge için geçerlidir. Bölge köşeleri: {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} çizim bölgesi ölçek gösteriyor — seçin…',
    'Region · {0} · {1} matches':
        'Bölge · {0} · {1} eşleşme',
    'Wait until the drawing has loaded':
        'Çizim yüklenene kadar bekleyin',
    'Unit evidence':
        'Birim kanıtı',
    'not stated':
        'belirtilmemiş',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'DXF başlığı {0} diyor, ancak ölçülen kolon boyutları {1} gösteriyor. Bu çelişki otomatik çözülmez.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'Doğrulanmış kolon boyutları farklı birimleri gösteriyor; birim otomatik seçilmez.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'Kolonlar yalnız ayrı çizgilerle çizilmiş; birim yalnız çizgilerden çıkarılmaz.',
    'The DXF header states a unit that automatic selection does not support.':
        'DXF başlığındaki birim otomatik seçimin desteklemediği bir birim.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'Otomatik seçim için en az {0} bağımsız kolon kesiti gerekir ve biri doğrulanmış dikdörtgen olmalıdır; bu çizim alanında {1} bulundu.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'Doğrulanmış boyutlar desteklenen hiçbir birimde kolon boyutu aralığına uymuyor.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Yapabilecekleriniz: çizim birimini biliyorsanız Birim listesinden seçip analizi yeniden çalıştırın (rapor bu uyarıyı korur); ya da bilinen bir mesafeden ölçeği kalibre edin; ya da daha çok etiketli kolon içeren bir bölge seçin.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'Başlık: {0} · Geometri: {1} · Kaynak: {2}/{3}',
    'Unit indicated by geometry':
        'Geometrinin gösterdiği birim',
    'Independent column sections':
        'Bağımsız kolon kesitleri',
    'Verified samples':
        'Doğrulanmış örnekler',
    'Stop code':
        'Durma kodu',
    'Finding group':
        'Bulgu grubu',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} bulgu · {1} farklı kaynak handle. Listelemek için çift tıklayın.',
    'Findings':
        'Bulgular',
    'Distinct source handles':
        'Farklı kaynak handle sayısı',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'Dil değiştirilirken çizim diskte değişti; önceki sonuçlar atıldı.',
    'Language':
        'Dil',
    'Results carried over':
        'Sonuçlar aktarıldı',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Bu sonuçlar dil değişiminden önce hesaplandı. Kodlar ve etiketler yeni dildedir; motorun kendi gerekçeleri analizin yapıldığı dilde kalır. Bunları yeni dilde görmek için analizi yeniden çalıştırın.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Sonuçlar yeni dile aktarıldı; motor gerekçeleri analizin dilinde kalır.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        'Aktarılan sonuçlar yeniden açılan çizime veya analiz bölgesine ait değil; atıldı. Analizi yeniden çalıştırın.',
    'The drawing could not be opened again after the language change; previous results were discarded.':
        'Dil değişiminden sonra çizim yeniden açılamadı; önceki sonuçlar atıldı.',
    'missing or unreadable':
        'yok veya okunamıyor',
    'Export refused':
        'Dışa aktarma reddedildi',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        'Diskteki çizim artık bu çıktının ait olduğu sürüm değil (analiz edilen SHA-256 {0}…, diskte: {1}). Hiçbir şey yazılmadı. Çizimi yeniden açın ve analizi güncel dosyada çalıştırın.',
    'Source file':
        'Kaynak dosya',
    'Results belong to the previous version':
        'Sonuçlar dosyanın önceki sürümüne ait',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        'Diskteki dosya analizden sonra değişti (analiz edilen SHA-256 {0}…, diskte: {1}). Bu sonuçlar dosyanın önceki sürümüne aittir; dışa aktarma kapatıldı. Çizimi yeniden açın ve analizi güncel dosyada çalıştırın.',
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        'Sonuçlar dosyanın önceki sürümüne ait (analiz edilen SHA-256 {0}…); dışa aktarma kapatıldı.',
    'shown':
        'gösteriliyor',
    'not resolved in viewport':
        'görünümde çözülemedi',
    ' · four source LINEs; closed WCS contour':
        ' · dört kaynak LINE; kapalı WCS konturu',
    'no approximate label or note':
        'yakın etiket ya da not yok',
    'source tag {0} #{1} · {2}':
        'kaynak etiketi {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} karar verilemeyen geometri: kiriş {1}, düşey eleman {2}, etiketsiz perde adayı {3}; iki listede {4}; başka yerde kesin {5}',
    'Competing hypotheses':
        'Rakip hipotezler',
    'Beam uncertainty rate':
        'Kiriş belirsizlik oranı',
    'Vertical uncertainty rate':
        'Düşey eleman belirsizlik oranı',
    'Uncertain inventory':
        'Belirsiz envanter',
    'Each record needs human review; none is a verified member or a decided non-member':
        'Her kayıt insan denetimi ister; hiçbiri doğrulanmış eleman ya da kesin olarak eleman değil kararı değildir',
    'One record per source geometry across every result list':
        'Bütün sonuç listelerinde kaynak geometri başına tek kayıt',
    'Report keys':
        'Rapor anahtarları',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        'Aks etiketi eşleştirilemedi',
    'Layers not recognised automatically':
        'Otomatik tanınmayan katmanlar',
    'Whole drawing analysed as one plan':
        'Tüm çizim tek plan olarak analiz edildi',
    'Beam or wall: not distinguishable':
        'Kiriş mi perde mi ayırt edilemedi',
    'Yes':
        'Evet',
    'No':
        'Hayır',
    'Conditional scale hypothesis':
        'Koşullu ölçek varsayımı',
    'Unverified dimension':
        'Doğrulanmamış ölçü',
    'Exact geometry':
        'Kesin geometri',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        'Diskte yeterli boş alan yok. Yer açın ya da başka bir sürücü seçin, sonra yeniden dışa aktarın.',
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        'Bu klasöre yazma izni yok. Size ait bir klasör seçin, örneğin Belgeler.',
    'The folder does not exist or is not reachable. Choose another folder.':
        'Klasör yok ya da erişilemiyor. Başka bir klasör seçin.',
    'The file could not be written.':
        'Dosya yazılamadı.',
    'Nothing else was changed; an existing file with this name was kept.':
        'Başka hiçbir şey değişmedi; bu adda var olan dosya korundu.',
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        'Bir .dxf ya da .dwg dosyası seçin. Başka biçimler (PDF, resim, metin) incelenemez; planı önce CAD programınızda DXF olarak kaydedin.',
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'Dosya boş (0 bayt). Kopyalanması ya da indirilmesi sürüyor olabilir; tamamlanmasını bekleyin ya da CAD programınızda yeniden kaydedin.',
    'The file is empty (0 bytes).':
        'Dosya boş (0 bayt).',
    'Unit ambiguous':
        'Birim belirsiz',
    'Calibration invalid':
        'Kalibrasyon geçersiz',
    'unrecognized':
        'tanınmadı',
    'unitless':
        'birimsiz',
    'inches':
        'inç',
    'feet':
        'fit',
    'miles':
        'mil',
    'unsupported code':
        'desteklenmeyen kod',
    'unset':
        'tanımlanmamış',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        'Avrupa paftaları (demo_IT, demo_ES ve demo_SV örnek paftaları dahil): analizden önce Analiz → Yönetmelik → EN 1998-1 seçin; Avrupa kiriş etiketleri ve perde katman adları yalnız bu profilde tanınır.',
}
