import json
from dataclasses import dataclass, field

from pafta.hata import Bulgu, _json_deger, kategori_ozeti, ozet
from pafta.dil import _m, _mf
from pafta.yonetmelik import profil_al


# JSON report schema version (``sema_surumu`` in ``to_dict``). MAJOR.MINOR:
# MINOR grows when fields are added (old readers keep working); MAJOR grows
# only when a field is removed, renamed or changes meaning. Reports written
# before this field existed have no ``sema_surumu``: treat them as "1.0".
# 1.1: dikey_kume_denetimi, kesit_etiketi_denetimi, dikey_ortusme_denetimi; the wall-role
# contact list of a beam end; ortusme_grubu on vertical elements (docs/rapor_semasi_1.1.json).
# 1.2: belirsiz_envanter and belirsiz_ozet (pafta/belirsiz_envanter.py); additive only.
# 2.0: the only change is inside the experimental label-proximity diagnostic of a beam candidate
# (kiris_adaylari[].kanitlar.kaynak_etiket.ikinci_asama.yakinlik_diagnostigi[]): the per-entry
# list diger_degerlendirilen_adaylar is replaced by diger_degerlendirilen_aday_sayisi and the
# label key etiket_sira_no; the list's members are rebuilt exactly by grouping the entries of all
# candidates by etiket_sira_no (docs/rapor_semasi_2.0.json). A removed field, hence MAJOR.
RAPOR_SEMA_SURUMU = "2.0"


@dataclass
class AnalizRaporu:
    # Eski çağıranlar için alan adlarını, sırasını ve varsayılanları koru.
    dosya_adi: str = ""
    cikis_dosyasi: str = ""
    birim: str | None = None
    birim_baslik: str | None = None
    birim_medyan: float | None = None
    katmanlar: dict = field(default_factory=dict)

    # Eleman sayıları
    kolon_sayisi: int = 0
    poly_kolon_sayisi: int = 0
    blok_kolon_sayisi: int = 0
    kiris_sayisi: int = 0
    cift_cizgi_eksen_sayisi: int = 0
    tek_cizgi_sayisi: int = 0
    perde_sayisi: int = 0
    perde_eksen_sayisi: int = 0

    # Aks bilgileri
    dusey_aks_sayisi: int = 0
    yatay_aks_sayisi: int = 0
    # A source axis may be represented by many fragmented LINE entities.
    # These are intentionally separate from distinct axis coordinates.
    kaynak_aks_cizgi_nesne_sayisi: int = 0
    benzersiz_kaynak_aks_sayisi: int = 0
    aciklik_x: list[float] = field(default_factory=list)
    aciklik_y: list[float] = field(default_factory=list)
    bos_aks_kesisimi: int = 0

    # Düzeltme ve temizleme istatistikleri
    acik_kolon_kapatilan: int = 0
    cakisik_kolon_silinen: int = 0
    gecersiz_kolon_silinen: int = 0
    cakisik_blok_sayisi: int = 0
    sifir_olcek_blok_sayisi: int = 0
    uc_yakalanan_kiris: int = 0
    cakisik_kiris_silinen: int = 0
    sifir_boy_kiris_silinen: int = 0
    kolon_disi_uc_sayisi: int = 0

    # Bulgular ve yeni rapor API'sinin ek alanları
    bulgular: list[Bulgu] = field(default_factory=list)
    kolon_sonuc: object | None = None
    kiris_sonuc: object | None = None
    perde_sonuc: object | None = None
    analiz_bolgesi: tuple | None = None
    bolge_politikasi: str | None = None
    bolge_nesneleri: dict | None = None
    guvenilir_kiris_sayisi: int = 0
    belirsiz_kiris_sayisi: int = 0
    kiris_adaylari: list = field(default_factory=list)
    # Messages are produced per report (default_factory), so they follow the
    # language active for that analysis, not the one active at import.
    kiris_sayisi_anlami: str = field(default_factory=lambda: _m("geometrik ve belirsiz aday toplamı"))
    dikey_elemanlar: list = field(default_factory=list)
    dikey_sinif_sayilari: dict = field(default_factory=dict)
    # None means the vertical-element analysis was not run (e.g. aks-only API).
    tekil_dikey_geometri_adedi: int | None = None
    # Result-level consistency (pafta/tutarlilik.py); never changes the element list.
    dikey_kume_denetimi: dict = field(default_factory=dict)
    # Plan overlaps between vertical-element outlines (pafta/ortusme.py): measured pairs,
    # groups and the interval of physically separate elements the candidates stand for.
    dikey_ortusme_denetimi: dict = field(default_factory=dict)
    kesit_etiketi_denetimi: dict = field(default_factory=dict)
    kolon_perde_sayilari_anlami: str = field(default_factory=lambda: _m(
        'Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; '
        'tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz'))
    kiris_kanit_ozeti: dict = field(default_factory=dict)
    birim_insunits_kodu: int | None = None
    birim_secim_kaynagi: str | None = None
    birim_durumu: str | None = None
    birim_guven_aciklamasi: str | None = None
    birim_olcum_adedi: int | None = None
    birim_fiziksel_gozlem_adedi: int | None = None
    birim_bagimsiz_kaynak_adedi: int | None = None
    birim_geometrik_adayi: str | None = None
    # Additive shared-layer shape findings; not included in physical/legacy
    # column or wall counters. Kept last to preserve positional construction.
    geometrik_perde_adaylari: list = field(default_factory=list)
    # Schema 1.3: label-free wall strips when no wall layer is known;
    # undecided PERDE | MIMARI_DUVAR, never counted as walls.
    perde_geometrik_belirsiz_adaylari: list = field(default_factory=list)
    # 1.4: beam candidates outside the column-beam network (kiris_ag); kept, not removed.
    kiris_ag_disi_aday_sayisi: int = 0
    # Unclassified source-line geometry; never included in source axis counts.
    kaynak_aks_adaylari: list = field(default_factory=list)
    aks_kaynagi: str = "tahmin"
    # Column-center estimates are explicit and separate from source geometry.
    tahmini_akslar: list = field(default_factory=list)
    # Optional DWG reader provenance; absent for direct DXF analysis.
    dwg_okuyucu_ozeti: dict | None = None
    # Additive scale provenance. Legacy ``birim`` remains the selected
    # physical target unit; coordinates and geometry lengths remain raw WCS.
    geometrik_olcu_birimi: str = "HAM_CAD_BIRIMI"
    olcek_ham_birim_per_birim: float | None = None
    olcek_kaynagi: str | None = None
    kalibrasyon_durumu: str | None = None
    kalibrasyon_referans_adedi: int = 0
    kalibrasyon_bagimsiz_referans_adedi: int = 0
    kalibrasyon_tekrar_adedi: int = 0
    kalibrasyon_katsayilari: list = field(default_factory=list)
    kalibrasyon_tutarlilik_toleransi: float | None = None
    kalibrasyon_tolerans_gerekcesi: str | None = None
    kalibrasyon_referanslari: list = field(default_factory=list)
    kalibrasyon_fiziksel_dogrulama_beyanli: bool = False
    kalibrasyon_fiziksel_referans_adedi: int = 0
    # Additive source-topology findings; kept last to preserve positional API.
    kiris_sembolleri: list = field(default_factory=list)
    # Standalone LINEs can be boundary observations; they are not counted as
    # independent wall geometries. The legacy ``perde_sayisi`` stays a
    # geometric-candidate count, never a physical wall count.
    perde_cizgi_siniri_kaydi_sayisi: int = 0
    kolon_hatch_adayi_sayisi: int = 0
    # Physical prescreens are separate from raw-coordinate geometry analysis.
    fiziksel_on_kontrol_durumu: str = "DEGERLENDIRILMEDI"
    fiziksel_on_kontrol_gerekcesi: str | None = None
    fiziksel_olcu_guveni: str = "DEGERLENDIRILEMEDI"
    fiziksel_olcu_guveni_gerekcesi: str | None = None
    geometrik_tolerans_birim_uyarisi: str | None = None
    aks_duzeni_durumu: str = "BELIRLENEMEDI"
    # Spatially selected DIMSTYLE/DIMLFAC evidence is diagnostic only; it is
    # never treated as a physical calibration by itself.
    bolgesel_olcek_baglamlari: list = field(default_factory=list)
    # Region-local source drawing language observations; no automatic physical
    # labels are treated as user-verified training data.
    bolgesel_cizim_profili: dict | None = None
    dikey_cizim_profili: dict | None = None
    # Structured human-review candidates. Human truth remains empty until an
    # engineer records an explicit review.
    manuel_inceleme_kuyrugu: dict | None = None
    # Exploded dimension graphics are drawing-internal scale hypotheses only.
    patlatilmis_olcu_kanitlari: dict | None = None

    olcu_kanit_duzeyi: str = "DOGRULANMAMIS_OLCEK"
    cizim_ici_olcu_guveni: str = "DEGERLENDIRILEMEDI"
    # Design-code profile of the wall definition and prescreen thresholds
    # (pafta/yonetmelik.py). EN1998-1 is experimental (no European GT yet).
    yonetmelik_profili: str = "TBDY2018"

    def bulgu_ozeti(self) -> dict:
        """Return the legacy severity counts (BILGI/UYARI/HATA)."""
        return ozet(self.bulgular)

    def kategori_ozeti(self) -> dict:
        return kategori_ozeti(self.bulgular)

    def to_dict(self) -> dict:
        # Include dataclass fields and attributes dynamically added by KatPaftasi.
        sonuc = {"sema_surumu": RAPOR_SEMA_SURUMU}
        sonuc.update({ad: _json_deger(deger) for ad, deger in vars(self).items()})
        sonuc["bulgu_ozeti"] = self.bulgu_ozeti()
        sonuc["kategori_ozeti"] = self.kategori_ozeti()
        from pafta.belirsiz_envanter import envanter_kur
        sonuc["belirsiz_envanter"], sonuc["belirsiz_ozet"] = envanter_kur(sonuc)
        return sonuc

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent, allow_nan=False)

    def konsol_raporu(self) -> str:
        lines = [
            _mf("giriş : {0}", self.dosya_adi),
            _mf("KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}", self.kolon_sayisi, self.poly_kolon_sayisi, self.kolon_hatch_adayi_sayisi, self.blok_kolon_sayisi, self.acik_kolon_kapatilan, self.cakisik_kolon_silinen, self.gecersiz_kolon_silinen, self.cakisik_blok_sayisi),
            _mf("KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}", self.kiris_sayisi, self.cift_cizgi_eksen_sayisi, self.tek_cizgi_sayisi, self.uc_yakalanan_kiris, self.cakisik_kiris_silinen, self.sifir_boy_kiris_silinen, self.kolon_disi_uc_sayisi),
            *(
                [_mf("PERDE : {0} kapalı/outline geometri adayı | eksen {1}", self.perde_sayisi, self.perde_eksen_sayisi)]
                if self.perde_sayisi else []
            ),
            _mf("çıkış : {0}", self.cikis_dosyasi),
        ]
        if self.yonetmelik_profili != "TBDY2018":
            lines.append(_mf("yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)", self.yonetmelik_profili))
        if self.geometrik_perde_adaylari:
            lines.append(
                _mf("ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)", len(self.geometrik_perde_adaylari))
            )
        if self.tahmini_akslar:
            lines.append(
                _mf("aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır", len(self.tahmini_akslar))
            )
        if self.kaynak_aks_adaylari:
            lines.append(
                _mf("kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir", len(self.kaynak_aks_adaylari))
            )
        if self.aks_kaynagi == "kaynak":
            lines.append(
                _mf("kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)", self.kaynak_aks_cizgi_nesne_sayisi, self.benzersiz_kaynak_aks_sayisi, self.dusey_aks_sayisi, self.yatay_aks_sayisi)
            )
        if self.analiz_bolgesi is not None:
            lines.append(_mf("analiz bölgesi : {0} | politika: {1}", self.analiz_bolgesi, self.bolge_politikasi))
            lines.append(_mf("dışlanan nesneler : {0} | nedenler: {1}", self.bolge_nesneleri['dislanan_turler'], self.bolge_nesneleri['dislanma_nedenleri']))
        if self.birim_secim_kaynagi:
            lines.append(
                _mf("birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}", self.birim or 'bilinmiyor', self.birim_insunits_kodu, self.birim_baslik or 'tanınmıyor', self.birim_secim_kaynagi, self.birim_durumu)
            )
        lines.append(_m("geometri ve WCS koordinatları: ham CAD birimi"))
        lines.append(
            _mf("fiziksel ön kontrol: {0}", self.fiziksel_on_kontrol_durumu)
            + (f" | {self.fiziksel_on_kontrol_gerekcesi}" if self.fiziksel_on_kontrol_gerekcesi else "")
        )
        if self.geometrik_tolerans_birim_uyarisi:
            lines.append(_mf("geometrik eşleştirme ölçek uyarısı: {0}", self.geometrik_tolerans_birim_uyarisi))
        if self.cizim_ici_olcu_guveni != "DEGERLENDIRILEMEDI":
            lines.append(
                _mf("Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; "
                "bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.", profil_al(self.yonetmelik_profili).gorunen_ad())
            )
        if self.kalibrasyon_durumu:
            lines.append(
                _mf("özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)", self.birim, self.olcek_ham_birim_per_birim, self.kalibrasyon_durumu, self.kalibrasyon_referans_adedi, self.kalibrasyon_bagimsiz_referans_adedi)
            )
        lines.append(_mf("kiriş adayları : {0} geometrik eşleşme | {1} belirsiz", self.guvenilir_kiris_sayisi, self.belirsiz_kiris_sayisi))
        kanit = self.kiris_kanit_ozeti
        if not kanit and self.kiris_adaylari:
            adaylar = self.kiris_adaylari
            kanit = {
                "geometrik_cift_adedi": sum(a.get("kanitlar", {}).get("geometri", {}).get("durum") == "GEOMETRIK_CIFT" for a in adaylar),
                "kaynakta_eslesen_etiket_adedi": sum(a.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") == "KAYNAKTA_ESLESTI" for a in adaylar),
                "etiket_belirsiz_adedi": sum(a.get("kanitlar", {}).get("kaynak_etiket", {}).get("durum") != "KAYNAKTA_ESLESTI" for a in adaylar),
                "uc_destegi_belirsiz_adedi": sum(a.get("kanitlar", {}).get("uc_destegi", {}).get("durum") == "BELIRSIZ" for a in adaylar),
                "fiziksel_kiris_dogrulanan_adedi": 0,
            }
        if kanit:
            lines.append(
                _mf("kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}", kanit.get('geometrik_cift_adedi', 0), kanit.get('kaynakta_eslesen_etiket_adedi', 0), kanit.get('etiket_belirsiz_adedi', 0), kanit.get('uc_destegi_belirsiz_adedi', 0), kanit.get('fiziksel_kiris_dogrulanan_adedi', 0))
            )
            lines.append(_m("not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir."))
        lines.append(
            _mf("motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)", self.kolon_sayisi, self.perde_sayisi)
        )
        if self.perde_cizgi_siniri_kaydi_sayisi:
            lines.append(
                _mf("perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)", self.perde_cizgi_siniri_kaydi_sayisi)
            )
        if self.tekil_dikey_geometri_adedi is not None:
            lines.append(
                _mf("tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)", self.tekil_dikey_geometri_adedi)
            )
        if self.dikey_sinif_sayilari:
            lines.append(_mf("düşey eleman adayları : {0} (kesin yapı türü değildir)", self.dikey_sinif_sayilari))
        if (
            self.birim_baslik
            and self.birim_baslik != self.birim
            and not any(b.kod == "BIRIM_SECIM_BASLIK_CELISKISI" for b in self.bulgular)
        ):
            lines.append(_mf("UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı", self.birim, self.birim_baslik))

        # JSON'daki bulguları standart metin raporunda da göster. Aynı kod ve
        # mesajla tekrarlanan bulguları adet ve örnek handle'larla grupla.
        bulgu_gruplari = {}
        for bulgu in self.bulgular:
            if bulgu.siddet not in ("UYARI", "HATA"):
                continue
            mesaj = bulgu.mesaj or _m("Açıklama yok")
            anahtar = (bulgu.siddet, bulgu.kod, mesaj)
            grup = bulgu_gruplari.setdefault(anahtar, {"adet": 0, "handlelar": []})
            grup["adet"] += 1
            if bulgu.handle and bulgu.handle not in grup["handlelar"]:
                grup["handlelar"].append(bulgu.handle)

        if bulgu_gruplari:
            lines.append("UYARILAR VE DIŞLAMALAR:")
            for (siddet, kod, mesaj), grup in bulgu_gruplari.items():
                satir = f"- {siddet} {kod} ({grup['adet']}): {mesaj}"
                handlelar = grup["handlelar"]
                if handlelar:
                    ornekler = ", ".join(handlelar[:4])
                    kalan = len(handlelar) - 4
                    if kalan > 0:
                        ornekler += f", +{kalan}"
                    satir += f" [handle: {ornekler}]"
                lines.append(satir)
        return "\n".join(lines)
