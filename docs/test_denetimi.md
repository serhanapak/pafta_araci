# Test denetimi: hangi test doğruluğu kanıtlar, hangisi yalnız davranışı korur

DENEY, yayımlanmadı. Dal `dogruluk/test-denetim`, taban `3035742`. Yalnız okuma ve ölçüm; hiçbir test ya da
`pafta/` kodu değiştirilmedi. Özel veri (`dogrulama/`, `test_verileri/`) okunmadı; `gercek` işaretli testler
çalıştırılmadı, okunarak sınıflandı.

Bu belge sentetik test takımının ne kanıtladığını anlatır. Sentetik bir testin geçmesi gerçek paftada mühendislik
doğruluğu demek değildir (bkz. PROJECT_STATE.md, kanıt düzeyleri).

## 0. Ölçüm

* Takım: 142 test dosyası, 1.162 test işlevi; parametrelerle 3.459 geçen + 3 katı `xfail` + 4 seçilmemiş
  (`gercek`). Komut: `PYTHONDONTWRITEBYTECODE=1 SCA_DIL=en .venv/bin/python -m pytest -p no:cacheprovider -q`.
* Kapsam aracı: `tools/kapsam.py` (yeni; bağımlılık yok, `sys.monitoring` LINE + BRANCH_LEFT/RIGHT, Python 3.14).
  `python -m tools.kapsam --alt-surec --cikti kapsam.json -- -q -p no:cacheprovider` — pytest'i aynı süreçte
  çalıştırır; `--alt-surec` ile testlerin başlattığı Python alt süreçleri (`conftest.calistir`: `temizle.py`,
  `aks.py`, üretici betikler) de ölçülür. Dal = bayt kodundaki koşullu atlamanın iki yönü; `and`/`or` her terimi
  ve her `for` döngüsünün "bitti" yönü ayrı sayılır. Oran bu yüzden coverage.py'nin yay oranından düşüktür;
  modüller arası karşılaştırma için kullanın, mutlak hedef olarak değil.
* Sınıflandırma iki kaynaktan: test adları/belge dizeleri (AST ile bütün dosyalar) ve her `assert` ifadesinin
  neye baktığının sayımı (sayım / geometri / kaynak kimliği / sınıf / özet); şüpheli dosyalar elle okundu.
  Kategori atamaları yargıdır; tablo ve gerekçe aşağıda.

## 1. Kategoriler

1 matematiksel doğruluk (kapalı biçimli sonuç, değişmezlik, sınır değeri) · 2 bağımsız referans (beklenen cevap
motor dışından: üretici parametresi, bağımsız kâhin, ezdxf, yönetmelik metni, kurgudan bilinen geometri) ·
3 davranış koruma (altın özet, eski = yeni, şema) · 4 platform/arayüz uyumluluğu · 5 güvenlik (kaynak dosya,
gizlilik, iptal, çökme) · 6 performans/bellek · 7 gerçek pafta · 8 mühendislik yorumu gerektiren (beklenen
cevap bir politika kararıdır: "belirsiz bırak", "dur", "aday say").

Bir dosya birden çok kategoride olabilir; ilk yazılan birincildir.

| Kategori | Dosya (birincil) | Dosya (herhangi) | Test işlevi (herhangi) |
|---|---:|---:|---:|
| 1 matematiksel doğruluk | 26 | 33 | 286 |
| 2 bağımsız referans | 22 | 37 | 475 |
| 3 davranış koruma/regresyon | 21 | 33 | 245 |
| 4 platform/arayüz uyumluluğu | 15 | 23 | 207 |
| 5 güvenlik/kaynak/gizlilik/iptal/çökme | 29 | 44 | 466 |
| 6 performans/bellek | 2 | 12 | 57 |
| 7 gerçek pafta | 2 | 2 | 2 |
| 8 mühendislik yorumu gerektiren | 25 | 44 | 537 |

Birincil kategoriye göre: doğruluğu bağımsız bir cevaba bağlayan (1+2) 48 dosya; yalnız davranış koruyan (3) 21; politika sabitleyen (8) 25; güvenlik 29; platform/arayüz 15; performans 2; gerçek pafta 2 (ikisi de `-m gercek`, varsayılan koşuda seçilmez). Gerçek pafta doğrulaması sentetik takımda yoktur.

## 2. Sorular ve kanıt

### 2.1 Bağımsız doğru cevaba dayananlar (kategori 1–2)

Beklenen değer motorun çıktısından değil, motor dışı bir kaynaktan gelir:

* **Bağımsız kâhin:** `test_blok_gezgini.py::test_birikmis_matris_bagimsiz_hesapla_ayni_noktayi_verir`
  (ezdxf matrisi kullanmayan, DXF tanımından elle dönüşüm), `test_kolon_daire_kirpma.py` (elips kutusu
  analitik + `test_daire_kutusu_yogun_ornekleme_ile_ayni`), `test_kirpma.py::test_kutu_durumu_dikdortgen_sinirda_tam_hesapla_ayni`,
  `test_metin_zarfi_onbellek.py` (ezdxf'in kendi glif yolu referans).
* **Üretici parametresi:** `test_perde_dogrulama.py::test_perde_kayitlari_cizim_parametreleriyle_uyusur`
  (`tools.perde_audit`), `test_scale_risk_audit.py` (`tools.scale_risk_audit` doğru ölçeği bilir),
  `test_kiris_paralel_baglam.py` (`tools.parallel_beam_audit`), `test_cizim_kume.py::test_every_plan_gets_its_own_scale_from_its_cluster`,
  `test_etiket_olcek_capraz_temsil.py::test_capraz_temsil_ureticisinde_urun_beklenen_sonucu_verir`,
  `test_demo_paftalar.py` (üretici `gt` sözlüğü), `test_benchmark_araci.py` (bilinen cevaplı plan; ölçüm aracının
  kendisi), `test_stress_audit.py` (9/3/3 üreticiden türetilebilir: 3 hücre × (2 + 1 iç içe) kolon).
* **Kurgudan bilinen doğru cevap:** `test_blok_koordinat_bulgulari.py::test_beklenen_dogru_sonuc` (17 durum,
  katı `xfail` ile), `test_kolon_insert_hatch.py` (dizi/ayna/dönüşte merkez ve kenar), `test_kolon_dondurulmus_olculer.py`,
  `test_ayna_poliline_wcs.py`, `test_gercekci.py` ve `test_kat.py` (6×4 aks: 24 kolon, 38 kiriş).
* **Yönetmelik metni:** `test_yonetmelik.py::test_ayar_esikleri_profilden_gelir` (TBDY 7.6.1.2, EN 1998-1 eşikleri).
* **Matematiksel/metamorfik:** `test_donusum_gecerliligi.py`, `test_etiket_olcek_sayisal_sinir.py` (12:1 ULP),
  `test_kiris_genislik_siniri.py` (10/80 cm sınırında gürültüden bağımsızlık), `test_eksen_uzat_tasima.py`,
  `test_kiris_cift_olcek_siniri.py`, `test_demo_metamorfik.py`, `test_blok_temsil_invaryansi.py`,
  `test_perde_cizgi_yonu.py`, `test_kiris_yon_invaryansi.py`, `test_etiket_olcek_kimlik_ve_aci.py`,
  `test_birim_olcek_modeli.py::test_yapisal_motorlar_ayni_fiziksel_cizimde_farkli_ham_olceklerde_esdegerdir`.
  Metamorfik testler "aynı yanlış her yerde aynı" olan algoritmayı yakalamaz; yalnız tutarlılığı kanıtlar.

### 2.2 Yalnız eski motorun davranışını koruyanlar (kategori 3)

Bunlar bir değişikliğin hiçbir şeyi değiştirmediğini kanıtlar; eski çıktının doğru olduğunu kanıtlamaz:

* **SHA-256 altın kayıtlar** (motorun belli bir commit'teki tam çıktısı): `test_kolon_gezgin_baglantisi.py`
  (`veri/kolon_gezgin_altin.json`, 2971586), `test_kolon_dizi_gezgin.py` (`veri/kolon_dizi_altin.json`, d57413d),
  `test_perde_gezgin_baglantisi.py` (`perde_gezgin_altin.json`), `test_aks_gezgin_baglantisi.py` (`ALTIN`,
  `ALTIN_EK` dosya içinde), `test_kiris_blok_raporu_gezgin.py` (`ALTIN_COKMELI`, `YENIDEN_KAYIT`),
  `test_kiris_eslestirme_hedefli.py` (`tools/kiris_altin_kayit_ek.sha256`). Dördü `altin_platformu.yalniz_kayit_platformunda`
  ile yalnız macOS arm64'te karşılaştırılır: Linux/Windows CI'da bu kanıt **hiç koşmaz**.
* **Eski uygulama = yeni uygulama:** `test_blok_gezgini_motorlar.py`, `test_blok_gezgini_tuketiciler.py`,
  `test_birim_gezgin_baglantisi.py`, `test_birim_uzamsal_kanit.py`, `test_metin_tablosu.py`,
  `test_kaynak_geometri_tablosu.py`, `test_perde_arama_dizinleri.py`, `test_kiris_aralik_bulucu.py`,
  `test_bolge_yalin_kopya.py`, `test_bolge_profili_secenegi.py`, `test_kaynak_belge_paylasimi.py`,
  `test_etiket_metin_okuma.py::test_olagan_metinde_yon_eski_okumayla_bit_bit_ayni`, `test_nokta_dizisi.py`,
  `test_gui_yukleme.py::test_scene_from_worker_build_equals_scene_built_on_gui_thread`.
* **Şema/sözleşme:** `test_rapor_semasi.py`, `test_rapor_uyumluluk.py`, `test_hata.py`.
* **Bilinçli "bugünkü davranış" sabitlemesi** (beklenen değer doğru cevap değil, bugünkü çıktı):
  `test_perde_dogrulama.py::test_bugunku_davranis_oran_bandi_ile_bulgu_esigi_arasinda_gerekcesiz_belirsiz`,
  `test_perde_gezgin_baglantisi.py::test_ezdxf_in_parcaladigi_ic_ice_referans_bugunku_gibi_okunur`,
  `test_aks_iptal_yayilimi.py::test_iptal_denetiminin_kendi_hatasi_bugunku_gibi_kaydedilir`,
  `test_cad_geometri_sinirlari.py::test_known_limit_*` (2), `test_cizim_baglam.py::test_known_limit_*`/`*_known_open`,
  `test_cizim_kume.py::test_known_limit_*`/`test_known_open_*`, `test_scale_risk_audit.py::test_known_open_family_is_still_open`,
  `test_etiket_olcek_capraz_temsil.py` (satır ~204, "states today's behaviour").

### 2.3 Motorun kendi çıktısından üretilmiş beklenen değerler

Değer motor çalıştırılıp kaydedilmiş; türetilişi testte yok. Motor yanlışsa test yanlışı korur:

| Test | Değer | Kaynağı |
|---|---|---|
| `test_kolon_gezgin_baglantisi.py` (7 test) | 720 çizimin SHA-256 özeti | 2971586 motoru; 369 ve 472 numaralı iki özet daire kutusu düzeltmesinden sonra yeniden yazıldı |
| `test_kolon_dizi_gezgin.py::test_dizi_kolonlari_baglantidan_onceki_motorla_ayni` | SHA-256 özetleri | d57413d motoru |
| `test_perde_gezgin_baglantisi.py::test_motor_baglantidan_onceki_sonucu_aynen_verir` + `test_yeniden_kaydedilen_ozetler_yalniz_tanimsiz_blok_cizimleridir` | JSON özetleri + `TANIMSIZ_TOHUMLAR` | önceki motor; tanımsız blokta yeniden kayıt |
| `test_aks_gezgin_baglantisi.py::test_aks_okumasi_degismemis_okuyucunun_kaydi_ile_ayni`, `test_ek_cizimlerde_aks_okumasi_kayit_ile_ayni` | `ALTIN`, `ALTIN_EK`, `ALTIN_SAYAC = {'aks': 3860, 'adli_aks': 946, 'aday': 11778, 'bulgu': 13538, ...}`, `ALTIN_EK_SAYAC` | okuyucunun kaydı; sayaçlar türetilmemiş |
| `test_kiris_blok_raporu_gezgin.py::test_blok_raporu_degismemis_motorun_kaydi_ile_ayni`, `test_yeniden_kayit_yalniz_tanimsiz_referansli_cizimlerde_farkli` | `ALTIN_COKMELI`, `YENIDEN_KAYIT` (dilim 0,1,4,6,7,8…), `ALTIN_SAYAC = {'rapor': 1356, 'kaynak': 3708, 'hata': 0}`, `COKME_KAYDI` (eski çökme metni) | motor kaydı; eski çökme bile kayıtta |
| `test_kiris_eslestirme_hedefli.py::test_sonuc`, `test_ek_kayit_ozgun_fonksiyonun_ozeti_ile_ayni` | `BEKLENEN` (çift handle'ları, eşleşmeyen grup, birleşen grup sayısı) + `kiris_altin_kayit_ek.sha256` | fc437ae'deki bölünmemiş fonksiyon; `BEKLENEN` el ile okunabilir küçük sahneler, ama türetilişi yazılı değil |
| `test_birim.py::test_birim_ayarlari` | `tol_uc == 1` (cm), `10` (mm) | sabit ayar değerleri (gerekçesiz sayı) |
| `test_birim_olcek_modeli.py::test_standart_ayar_car_carpan_ve_esik_degerlerini_korur` | çarpan/eşik değerleri | ayar tablosunun kopyası |
| `test_esik_toleransi.py` | 29.999911785125732 | gerçek paftada ölçülmüş sayı (girdi; beklenen sonuç matematiksel) |
| `test_kat.py::test_aks_cizgisi` vb. | `AKS_TAHMIN` katmanında 10 çizgi/balon/yazı, bozuk dosyada 41 LINE | üretici koddan çıkarılabilir ama testte türetilmemiş |
| `test_gercekci.py` | 24/38, düşey/yatay aks sayıları | üretici çıktısının `print` satırı ile aynı; aks sayıları türetilmemiş |

`tools/kiris_altin_kayit.py --karsilastir` (3.000 tohum) test takımında yok; yalnız ek kayıt (`_ek`) test edilir.

### 2.4 Yalnız sayı karşılaştıranlar

AST sayımına göre 1.162 testten 41'inde her `assert` yalnız sayım (len/adet/sayaç) içerir; geometri, kaynak
kimliği ya da sınıf bakılmaz. Yoğunlaştığı yerler: `test_kat.py` (8 test), `test_gercekci.py` (5),
`test_blok_gezgini_tuketiciler.py` (3), `test_aks_gezgin_baglantisi.py` (2), `test_denetim_20261211.py` (2),
`test_iz.py` (2). `test_gercekci.py::test_kiris_ekseni` yalnız "38 eksen çizgisi var" der; eksenlerin nerede
olduğunu `test_eksen_ucu_kolon_merkezinde` kısmen kapatır. `test_stress_audit.py` kolon/kiriş/perde sayısına bakar.
`test_demo_paftalar.py` sınıf sayılarına bakar (konum yok).

### 2.5 Gerçek geometriyi karşılaştıranlar

Geometri (merkez, kenar, kutu, koordinat) iddiası en çok: `test_kolon_perde_sinif.py` (35 assert),
`test_kolon_insert_hatch.py` (30), `test_kalibrasyon_ux.py` (28), `test_kiris_guven.py` (24),
`test_donusum_gecerliligi.py` (19), `test_kalibrasyon_fiziksel_olcek.py` (17), `test_geometri_grup_a.py` (14),
`test_kolon_olcu_guveni.py` (13), `test_cizim_baglam.py` (10), `test_birim_olcek_modeli.py` (9),
`test_kolon_daire_kirpma.py`, `test_blok_gezgini.py`, `test_ayna_poliline_wcs.py`. Altın kayıtlar tam float
hassasiyetinde geometri içerir ama doğruluk değil eşitlik kanıtlar.

### 2.6 Kaynak kimliğini doğrulayanlar

handle/kaynak/zincir iddiası: `test_kiris_guven.py` (118 assert), `test_aks.py` (75), `test_kaynak_baglam.py` (71),
`test_kolon_perde_sinif.py` (52), `test_kalibrasyon_ux.py` (41), `test_perde_ve_kurallar.py` (23),
`test_aks_gezgin_baglantisi.py` (18), `test_kolon_insert_hatch.py` (16), `test_dwg_okuyucu.py` (14),
`test_kiris_paralel_baglam.py` (13), `test_kiris_blok_raporu_gezgin.py` (12); ayrıca `test_bulgu_handle_kaynak.py`,
`test_devralma_guvenligi.py::test_skipped_block_attribute_keeps_source_identity_and_nested_chain`,
`test_bolge_blok_duzeltmeleri.py::test_sabit_etiket_okunur_kimligi_ve_zinciri_korunur`,
`test_kaynak_zinciri.py`, `test_insert_etiket_baglami.py`. Kaynak dosyanın baytlarının değişmediği:
`test_kaynak_yazma_engeli.py`, `test_guvenlik.py`, `test_veri_butunlugu_grup_b.py::test_api_without_output_path_never_writes_source`,
`test_dwg_okuyucu.py`, `test_iptal.py`, `test_stress_audit.py` (SHA).

### 2.7 Sınıflandırma doğruluğunu ölçenler

Gerçek anlamda (bilinen doğruya karşı oran/sayı) yalnız şunlar: `test_benchmark_araci.py` (TP/FP/FN sayan aracın
kendisi), `test_scale_risk_audit.py::test_no_wrong_scale` (yanlış ölçek yok), `test_perde_dogrulama.py`
(üretici parametresiyle sınıf), `test_kiris_paralel_baglam.py` (aile beklentisi), `test_etiket_olcek_capraz_temsil.py::test_500_ailesinde_urunun_kacirdigi_celiskiler_artik_bulunur`,
`test_demo_paftalar.py`. Geri kalan sınıf iddiaları (918 assert) tek kurgu sahnede beklenen bir sınıftır;
çoğu kategori 8 (politika). Gerçek paftada sınıf doğruluğu sentetik takımda hiç ölçülmez (yalnız özel benchmark).

### 2.8 Birbirini tekrar edenler

* `test_kat.py` ↔ `test_gercekci.py`: aynı 6×4 aks ızgarası, 30×60 kolon, 24 kolon / 38 kiriş; ikisi de
  alt süreçte `temizle.py`/`aks.py` çalıştırıp sayar. `uret_gercekci.py` yalnız 2 dönük + 2 blok kolon ekler.
* `test_blok_gezgini_motorlar.py` ↔ `test_kolon_gezgin_baglantisi.py` / `test_perde_gezgin_baglantisi.py` /
  `test_aks_gezgin_baglantisi.py` / `test_birim_gezgin_baglantisi.py`: aynı "blok girdisi = gezgin girdisi"
  iddiası; motorlar bağlandıktan sonra ilki büyük ölçüde artık.
* `test_perde_dogrulama.py::test_ayni_geometri_izgarasi_tam_taramayla_ayni_sonucu_verir` +
  `test_ayni_sayilan_sinirlar_her_zaman_arama_hucrelerinde_bulunur` + `test_sayilamayan_noktalar_tam_taramaya_duser` ↔
  `test_perde_arama_dizinleri.py::test_ayni_sayilan_sinir_kose_dizininde_her_zaman_bulunur` +
  `test_sayilamayan_degerler_tam_taramaya_duser`: aynı kalıp, farklı dizinler (tam tekrar değil; birleştirilebilir).
* `test_birim_guvenligi.py`, `test_birim_guvenligi_faz31.py`, `test_veri_butunlugu_grup_b.py`,
  `test_kalibrasyon_fiziksel_olcek.py`: "açık birim + yetersiz geometri → fiziksel ön tarama açılmaz" iddiası
  en az dört yerde (örn. `test_veri_butunlugu_grup_b.py::test_explicit_unit_with_insufficient_geometry_is_reported_as_unverified`,
  `test_devralma_guvenligi.py::test_explicit_unit_without_evidence_does_not_enable_physical_prescreen`).
* `test_kirpma.py::test_kume_murekkebi_ic_ice_kirpilmis_referansta_disarida_kalan_sayilmaz` ↔
  `test_denetim_20261211.py::test_kirpilmis_ic_ice_referansin_altindan_hicbir_sey_alinmaz`.

### 2.9 Yanlış algoritmayla da geçebilecek testler

* **Yalnız "çökmez":** `test_denetim_20261211.py::test_birim_tahmini_etiketli_blokta_cokmez` ve
  `::test_dwg_onbellek_anahtari_okunamazsa_onbelleksiz_donusturulur` (hiç `assert` yok),
  `test_stres_uc_durumlar.py::test_cok_uzun_yazi_analizi_durdurmaz`, `::test_huge_coordinate_does_not_hang`,
  `test_kiris_blok_raporu_gezgin.py::test_tanimi_olmayan_blok_referansi_cokertmez`,
  `test_perde_gezgin_baglantisi.py::test_tanimi_olmayan_blok_referansi_motoru_dusurmez_ve_bildirilir` (bildirim
  dışında sonuç yok), `test_gercek_dxf_ve_sinirlar.py::test_tamamen_bos_dxf_dosyasi_guvenle_islenir`.
* **Yalnız `len > 0`/`>= 1`/varlık:** `test_geometri_gelismis.py::test_egik_kiris_cizgisi_bulgu_olarak_raporlanir`
  (`len(egik_bulgulari) >= 1`), `test_birim_guvenligi.py::test_aks_cli_acik_birim_secimiyle_devam_eder`
  (`output.exists()`), `test_gui_worker_safety.py::test_analysis_dxf_export_uses_separate_target_and_atomic_copy`
  (LINE sorgusu boş değil), `test_kolon_gezgin_baglantisi.py::test_altin_kayit_bos_degil`,
  `test_kolon_dizi_gezgin.py::test_dizi_kumesi_bos_degil_ve_gezginden_okunur`.
* **Çekimser algoritma geçer:** `test_scale_risk_audit.py::test_no_wrong_scale` yalnız `ONERI` dönerse
  karşılaştırır; hiç öneri vermeyen bir kural da geçer. Geri çağırma yalnız iki aile için
  (`test_plain_plans_keep_their_suggestion`) korunur. Aynı yapı `test_cizim_kume.py::test_every_plan_gets_its_own_scale_from_its_cluster`
  içinde de vardır ("a cluster suggested a scale its drawing does not have").
* **Yalnız sayım:** 2.4'teki 41 test; özellikle `test_gercekci.py`/`test_kat.py` kiriş sayısı (yanlış eşleşen
  ama sayısı tutan çiftler geçer), `test_demo_paftalar.py` (konum yok), `test_stress_audit.py`.
* **Yalnız eşitlik (eski = yeni):** 2.2'deki bütün tutarlılık testleri; iki uygulama aynı biçimde yanlışsa geçer.
* **Yalnız metamorfik:** dönüşüm altında aynı cevap; sabit yanlış cevap da geçer (2.1 son madde).
* **Kapsam iddiası olarak opcode izi:** `test_kiris_eslestirme_hedefli.py::test_hedef_deyim_calisir` yalnız
  deyimin çalıştığını söyler; sonucu `test_sonuc` kayıtla karşılaştırır.

## 3. Kapsam

Tam takım `tools/kapsam.py --alt-surec` altında: 3.459 geçti / 3 xfail, 135 s (araçsız ~130 s); 38 Python alt
süreci birleştirildi. `pafta/` toplamı satır 24.118/26.312 (%91,7), dal yönü 15.390/20.346 (%75,6).

| Modül | Satır | Dal yönü | Ulaşılmayan karar satırı* |
|---|---:|---:|---:|
| `pafta/kiris.py` | 3730/4148 (%89,9) | 2934/3808 (%77,0) | 69 |
| `pafta/kiris_eslestirme.py` | 1337/1426 (%93,8) | 1057/1388 (%76,1) | 15 |
| `pafta/kolon.py` | 1050/1173 (%89,5) | 1056/1318 (%80,1) | 12 |
| `pafta/perde.py` | 1298/1389 (%93,5) | 1278/1528 (%83,6) | 21 |
| `pafta/aks.py` | 1395/1515 (%92,1) | 1158/1400 (%82,7) | 16 |
| `pafta/birim.py` | 339/378 (%89,7) | 329/450 (%73,1) | 8 |
| `pafta/etiket_olcek.py` | 425/447 (%95,1) | 328/416 (%78,8) | 5 |
| `pafta/bolge.py` | 605/751 (%80,6) | 467/718 (%65,0) | 41 |
| `pafta/cizim_kume.py` | 210/231 (%90,9) | 194/258 (%75,2) | 6 |
| `pafta/blok_gezgini.py` | 363/414 (%87,7) | 249/356 (%69,9) | 13 |
| `pafta/donusum.py` | 122/132 (%92,4) | 116/140 (%82,9) | 3 |
| `pafta/kirpma.py` | 69/76 (%90,8) | 85/102 (%83,3) | 2 |
| `pafta/gorunmez.py` | 78/86 (%90,7) | 45/68 (%66,2) | 3 |

\* Hiç çalışmayan ve karşılaştırma/sınıf/dışlama/`except` içeren dal satırı (sezgisel süzgeç; liste aşağıda elle
ayıklandı). Ayrıca yalnız tek yönü görülmüş karar satırı çok daha fazladır (kiriş 443, perde 122, kolon 104,
aks 104, bölge 100 aday satır); bunların çoğu `for` döngüsü bitişi ya da `isinstance` korumasıdır.

**Ölü kod** (çağıranı yok, takımda da çalışmıyor): `pafta/kolon.py:76` `kolon_cakisik_mi` (merkez/alan %5/kutu
eşikli çakışık kolon kuralı) ve `pafta/birim.py:201` `kisa_kenarlar` (açık polyline %20 uç kuralı). Kuralmış gibi
okunurlar ama hiçbir karar onlardan geçmez.

### 3.1 Test edilmemiş en kritik 30 karar

Sıra: yanlış sonucu sessizce üretme riski (yanlış ölçek > kaynak/görünürlük kaybı > sınıf/sayım > uyarı).
"Ulaşılmadı" = satır hiç çalışmadı; "tek yön" = koşulun yalnız bir sonucu görüldü (hangisi olduğu çalışan
gövde satırlarından çıkarıldı).

| # | Yer | Karar | Durum | Neden önemli |
|---:|---|---|---|---|
| 1 | `etiket_olcek.py:419-420` | LINE dikdörtgenlerinden `ONERI` varken desteklenmeyen kapalı kanıt ≥ `MIN_ESLESME` ise `YETERSIZ` | ulaşılmadı | Yanlış ölçek önerisini durduran tek kapı; kaldırılsa ya da tersine çevrilse hiçbir test kırılmaz. |
| 2 | `etiket_olcek.py:655-657` | Etiketten ±0,5 cm'den uzak şekil kalibrasyon referansı olmaz | ulaşılmadı | Kabul edilen etiket ölçeği fiziksel kalibrasyona çevrilirken yanlış referansın elenmesi hiç sınanmıyor. |
| 3 | `etiket_olcek.py:664-665` | İkiden az referansta hata | ulaşılmadı | Tek referanslı kalibrasyonun reddi (ön tarama kapısı) yalnız başka yollardan sınanıyor. |
| 4 | `etiket_olcek.py:348-349` | Çizim bağlamı (kesit/görünüş kutuları) hata verirse karar bağlamsız sürer | ulaşılmadı | Bağlam kesit içindeki eşleşmeleri öneriden çıkarır; hata yolunda eski riskli davranışa sessiz dönüş. |
| 5 | `etiket_olcek.py:525-526` | Sonlu olmayan/sıfır kenar 12:1 sınırında reddedilir | ulaşılmadı | Bozuk geometrinin ölçek kanıtı olmaması. |
| 6 | `kiris_eslestirme.py:159-190` | ≥32 satırda genişlik dizini (`_eslestirme_rows_stating_width`) | ulaşılmadı | Hız dizini "üst küme" iddiası taşıyor; gerçek paftada (çok etiket) bu yol çalışır, testte hiç çalışmaz. Eksik döndürürse kiriş–etiket eşleşmesi sessizce kaybolur. |
| 7 | `kirpma.py:39-40` | WCS kırpma yolu ters (inverted) ise `COZULEMEDI` | ulaşılmadı | Ters kırpma normal sayılırsa gizli geometri görünür sayılır (kolon/birim kanıtı). |
| 8 | `kirpma.py:42-43`, `blok_gezgini.py:162,170,234` | Okunamayan kırpma "kırpma yok" sayılmaz | ulaşılmadı | Belgelenmiş güvenlik ilkesi; hiçbir test bozuk XCLIP vermiyor. |
| 9 | `kirpma.py:44-45` | <3 köşe ya da sonlu olmayan sınır `COZULEMEDI` | ulaşılmadı | Bozulmuş sınırda kesin içeride/dışarıda cevabı verilmemeli. |
| 10 | `bolge.py:183-190` | Gezginin atladığı referans (derinlik, geçersiz dönüşüm) bölge kurucuda raporlanır | ulaşılmadı | Bölge analizinde atlanan referansın sessiz kaybı; "hiçbir şey sessiz düşmez" ilkesi bu yolda test yok. |
| 11 | `bolge.py:191-200` | Gezgin yolunda ATTRIB/ATTDEF etiket aktarımı | ulaşılmadı | Bölge yolunda sabit blok etiketleri ve etiket zinciri. |
| 12 | `perde.py:1446-1450` | İç içe INSERT'teki desteklenmeyen çocuk (katman 0 devralma dahil) uyarısı | ulaşılmadı | Seçili perde katmanındaki geometri dönüştürülemezse kaybı bildiren tek yer. |
| 13 | `perde.py:694-699` | Ortak katman INSERT'inde atlanan çocuk uyarısı (katman 0 devralma) | ulaşılmadı | Aynı kayıp, ortak katman yolu. |
| 14 | `kiris.py:4686-4705` | Açık 2 noktalı polyline kiriş sınırlarında çakışık kopya tekilleştirme | ulaşılmadı | Çift sayım ya da kaynak handle'ı birleştirme hatası; LINE yolu test ediliyor, polyline yolu değil. |
| 15 | `kiris.py:4528-4544` | Sıfır boylu ya da plan izdüşümü sıfır LINE (`KIRIS_SIFIR_BOY`, `KIRIS_PLAN_PROJEKSIYONU_SIFIR`; `duzelt` ile silme) | ulaşılmadı | Çıktıdan nesne silen tek kiriş kararı; ayrıca 3B düşey çizginin kiriş sayılmaması. |
| 16 | `kolon.py:933-935`, `977-979` | `duzelt` ile sıfır yarıçaplı ve çakışık dairesel kolonun silinmesi | ulaşılmadı | Çıktı DXF'ten nesne silme; yalnız raporlama yolu test ediliyor. |
| 17 | `aks.py:313-320` | Yatay (Y) aks balonu çifti | ulaşılmadı | Yalnız düşey çift sınanıyor; yön asimetrisi (bir eksende hata) yakalanmaz. |
| 18 | `aks.py:309-310` | Düşey balon çifti analiz kutusunun dışında | ulaşılmadı | Bölge dışı aksın kapsama girmesi. |
| 19 | `aks.py:497-506` | İki çizgili kiriş geometrisinden eksen (ters yönlü eş) | ulaşılmadı | Ters çizilmiş yüzlerde çapraz eksen üretimi. |
| 20 | `aks.py:1253-1258` | Kapalı poligon balonunda birden çok aday yazı → belirsiz | ulaşılmadı | Yanlış aks adı atanması. |
| 21 | `kiris.py:2997-3002` | Merdiven bağlamı: düzensiz basamak ya da kapsama <%50 ise merdiven değil | ulaşılmadı | Yalnız olumlu merdiven sahnesi var; gevşek kural gerçek kirişleri merdiven bağlamına itebilir. |
| 22 | `kiris.py:3752-3753` | Eğimli sınırda nervür dokusu: <5 uyumlu nokta | ulaşılmadı | Nervür ile ana kiriş ayrımının ret yolu. |
| 23 | `kiris.py:4707-4708` | Polyline kiriş parçası eğik sayacı | tek yön | Eğik kiriş bulgusu polyline yolunda hiç üretilmiyor. |
| 24 | `kiris_eslestirme.py:1584-1600` | Karşılıklı kapak tanığı (kirişe saplanan kiriş) | ulaşılmadı | T/L birleşiminde eşleşmenin tek tanıkla kurulması. |
| 25 | `kolon.py:509-510`, `516`, `520`, `526` | Sta4CAD plan kolon kanıtı: <2 aks, kolon katmanı, eğik/kapalı olmayan sınır reddi | ulaşılmadı | Kalem katmanlı paftada kolon kanıtının ret yolları; yalnız olumlu sahne var. |
| 26 | `perde.py:1008` | Perde etiketi boyut süzgeci (kısa >100 ya da uzun >2000) | tek yön | Mobilya/ölçü yazısının perde etiketi sayılmaması. |
| 27 | `birim.py:302-308` | Bölge kopyasındaki blok taramalarında katman/extrusion süzgeci | ulaşılmadı | Seçilmemiş katmandaki ya da aynalı tarama birim kanıtı olmamalı; bölge yolunda test yok. |
| 28 | `cizim_kume.py:158-176` | Gezginin açmadığı referans tek kutu; mürekkep bütçesi bitişi; derinlik >0 INSERT kutusu | ulaşılmadı | Kümelerin yanlış birleşmesi/bölünmesi → küme ölçek önerisi. |
| 29 | `cizim_kume.py:177-183` | DIMENSION mürekkebi; XLINE/RAY/VIEWPORT/IMAGE/WIPEOUT yok sayılır | ulaşılmadı | Sonsuz çizgi iki çizimi birleştirirse yanlış küme ölçeği. |
| 30 | `bolge.py:452-465`, `486-498` | Yaprak sayımında eşit olmayan ölçek/kırpma/ATTRIB'li INSERT → `None`; hızlı "kesin dışarıda" testinde eğik/aynalı daire ve bulge'lı polyline → kesin yola bırak | ulaşılmadı | Hızlı yolun yanlış "dışarıda" demesi bölge içindeki elemanı düşürür. |

Ek, daha düşük öncelikli ulaşılmayan korumalar: `donusum.py:121-124, 147, 161, 167, 213` (sonlu olmayan ve
okunamayan referans), `gorunmez.py:26-27, 106` (görünmezlik bayrağı okunamaz), `perde.py:70-74` (sonlu olmayan
oran), `blok_gezgini.py:177, 280-392` (referans okuma hataları), `kiris.py:4529-4544` ile aynı türden
`kolon.py:137, 403, 484` istisna yolları.

## 4. Eksik doğruluk testleri (öncelik sırasıyla; yazılmadı)

1. **LINE yedeğinin kapalı kanıtla durdurulması** (`etiket_olcek.py:419`): kapalı şekiller ≥ MIN ama
   desteklenmeyen, LINE dikdörtgenleri başka ölçek öneriyor → `YETERSIZ`. Risk: yanlış ölçek önerisi.
2. **`test_no_wrong_scale` için çekimserlik sınırı**: her ailede öneri oranının alt sınırı ya da "hiç öneri yok"
   kuralıyla geçmeyi engelleyen bir sayaç. Risk: kural her şeyi durdurursa takım fark etmez.
3. **Genişlik dizini üst küme özelliği** (`kiris_eslestirme.py:170`): ≥32 satırlı rastgele girdide dizinli sonuç =
   tam tarama (perde dizinleri için yapılan sınamanın aynısı). Risk: gerçek paftada sessiz eşleşme kaybı.
4. **Etiket ölçeği → kalibrasyon referansları** (`etiket_olcek.py:640-666`): ±0,5 cm dışı şekil elenir, <2
   referans hata verir. Risk: yanlış fiziksel kalibrasyon.
5. **Bozuk/ters XCLIP** (`kirpma.py`, `blok_gezgini._kirpilmis`): ters kırpma, <3 köşe, okunamayan filtre →
   `COZULEMEDI`, kolon/birim kanıtı üretilmez. Risk: gizli geometrinin sayılması.
6. **Bölge kurucuda atlanan referansın raporlanması** (`bolge._gezginle_ac`): derinlik sınırı ve geçersiz dönüşüm
   için `discard`/`skipped` kaydı. Risk: bölge analizinde sessiz kayıp.
7. **Perde iç içe INSERT kaybı bildirimi** (`perde.py:1446`, `694`): katman 0 devralan, dönüştürülemeyen çocuk →
   `PERDE_INSERT_COCUGU_DESTEKLENMIYOR`. Risk: perde sayısının sessizce eksilmesi.
8. **Yatay aks balonu çifti ve 90° döndürme metamorfik testi** (`aks.py:313`). Risk: bir eksende aks kaybı.
9. **Polyline kiriş sınırı çakışık kopyası ve eğik parça** (`kiris.py:4686-4708`). Risk: çift sayım, eksik bulgu.
10. **`duzelt=True` silme kararları** (sıfır boy LINE, sıfır yarıçaplı/çakışık daire): çıktı DXF'te ne silindiği,
    kaynakta hiçbir şeyin değişmediği. Risk: çıktıdan yanlış nesne silme.
11. **Merdiven ve nervür ret yolları** (`kiris.py:2997-3002`, `3752`): düzensiz basamak ve <5 uyumlu nokta ile
    merdiven/nervür bağlamı kurulmaz. Risk: gerçek kirişin bağlama itilip güvenilir sayılmaması.
12. **Küme mürekkebi uç durumları** (`cizim_kume.py:158-183`): XLINE/DIMENSION/bütçe/açılmayan referans.
    Risk: küme ölçeğinin yanlış çizime atanması.
13. **Altın kayıtların bağımsız tamamlanması**: her altın kayıt dosyası için en az birkaç tohumda bağımsız
    doğru cevap (kurgudan merkez/kenar/kaynak) — kayıtlar yalnız eşitlik kanıtlar ve Linux/Windows'ta koşmaz.
14. **Sayım testlerinin konumla güçlendirilmesi** (`test_kat.py`, `test_gercekci.py`, `test_demo_paftalar.py`):
    kiriş eksenlerinin kurgu koordinatlarıyla, kolon merkezlerinin aks kesişimleriyle karşılaştırılması.
    Risk: yanlış eşleşen ama sayısı tutan çiftler.
15. **Ölü kod kararı**: `kolon_cakisik_mi` ve `birim.kisa_kenarlar` ya silinmeli ya da bir çağırana bağlanıp test
    edilmeli (sahip kararı; bu belge değiştirmedi).

## 5. Sınırlar

* Kategori ataması ve "en kritik" sıralaması yargıdır; mühendislik doğruluğu iddiası değildir.
* Kapsam yalnız bu makinede (macOS arm64) ölçüldü; altın kayıt testleri başka platformda atlanır, orada kapsam
  daha düşüktür. `-m gercek` testleri koşmadı.
* Dal yönleri bayt kodundan gelir; bir satırda birden çok dal olabilir; "tek yön" yorumu gövde satırlarının
  çalışıp çalışmadığına bakılarak elle yapıldı.
* `-I` ile başlatılan alt süreçler (ör. DWG yardımcısı) ölçülmez.

## Ek A. Dosya bazında sınıflandırma

| Dosya | Test işlevi | Kategori | Not |
|---|---:|---|---|
| `test_aks.py` | 26 | 8,2,5 | kurgu sahne; beklenen 'belirsiz/aday' politikası; kaynak zinciri |
| `test_aks_gezgin_baglantisi.py` | 13 | 3,4 | SHA-256 altın kayıt (motorun eski çıktısı) + ALTIN_SAYAC; yalnız macOS arm64'te karşılaştırılır |
| `test_aks_iptal_yayilimi.py` | 4 | 5 | iptal yayılımı |
| `test_alt_surec.py` | 8 | 5,4 | yardımcı süreç iptal/zaman aşımı, platform seçenekleri |
| `test_analiz_bolgesi.py` | 13 | 2,5,8 | bölge üyeliği kurgu sahnede; kopya metadata korunur |
| `test_ayna_poliline_wcs.py` | 2 | 1 | ayna OCS→WCS dönüşümü kapalı biçimli |
| `test_bellek_birakma.py` | 2 | 6,5 | önbellek çizimi canlı tutmaz (weakref) |
| `test_benchmark_araci.py` | 5 | 2 | ölçüm aracının TP/FP/FN sayımı bilinen cevaplı plana karşı |
| `test_birim.py` | 6 | 2,3 | cm/m/mm kurgu sahne; test_birim_ayarlari sabit eşik değerleri |
| `test_birim_cizgi_kolon.py` | 3 | 8 | LINE kolonda birim seçilmez (politika) |
| `test_birim_entegrasyon.py` | 3 | 2 | mm/m çiziminde kurgu sahne |
| `test_birim_gezgin_baglantisi.py` | 4 | 3 | eski döngü = yeni gezgin |
| `test_birim_guvenligi.py` | 18 | 5,8 | birim belirsizliğinde çıktı yazılmaz |
| `test_birim_guvenligi_faz31.py` | 9 | 5,8 | INSUNITS–geometri çelişkisinde durma |
| `test_birim_hatch.py` | 15 | 8,2 | bağımsız kanıt sayımı politikası |
| `test_birim_kanit_kayitlari.py` | 5 | 8 | fiziksel gözlem tekilleştirme politikası |
| `test_birim_olcek_modeli.py` | 7 | 1,3 | ölçek değişmezliği (metamorfik) + varsayılan eşikler korunur |
| `test_birim_uzamsal_kanit.py` | 11 | 3,6 | uzamsal budama = özgün doğrusal tarama |
| `test_blok.py` | 5 | 1,2 | blok merkezi dönüşümü |
| `test_blok_gezgini.py` | 10 | 2,1,3 | ezdxf matrisi kullanmayan bağımsız kâhin |
| `test_blok_gezgini_motorlar.py` | 6 | 3,1 | blok içi girdi = düzleştirilmiş girdi (metamorfik) |
| `test_blok_gezgini_tuketiciler.py` | 15 | 3,2 | eski açılım = gezgin; ayrıştığı yerde kurgudan doğru cevap |
| `test_blok_koordinat_bulgulari.py` | 1 | 2 | kurgudan bilinen doğru cevap; katı xfail |
| `test_blok_temsil_invaryansi.py` | 5 | 1,5 | modelspace = blok = iç içe blok; kaynak yazılmaz |
| `test_bolge_blok_duzeltmeleri.py` | 10 | 2,5 | sabit etiket kimliği/zinciri |
| `test_bolge_profili_secenegi.py` | 1 | 3 | profil kapalı = açık |
| `test_bolge_yalin_kopya.py` | 2 | 3,5 | yalın kopya = tam kopya |
| `test_bulgu_handle_kaynak.py` | 2 | 5 | bulgu handle'ı kaynağa çevrilir |
| `test_cad_geometri_sinirlari.py` | 10 | 1,8 | taşıma/blok değişmezliği + bilinen sınırlar sabitlenmiş |
| `test_cizim_baglam.py` | 17 | 8 | kot merdiveni/başlık politikası |
| `test_cizim_kume.py` | 12 | 2,8 | üretici ölçeği = beklenen; bilinen sınırlar |
| `test_cli_etiket_olcek.py` | 3 | 5,8 | CLI durma ve kabul |
| `test_demo_metamorfik.py` | 2 | 1 | katı hareket/ayna değişmezliği |
| `test_demo_paftalar.py` | 8 | 2,3 | üretici GT'si; belge kendisi 'tutarlılık' diyor |
| `test_denetim_20261211.py` | 6 | 5,2 | denetim hataları; ikisi yalnız 'çökmez' |
| `test_devralma_guvenligi.py` | 6 | 5 | kaynak kimliği, GUI yarışları |
| `test_donanim.py` | 14 | 4 | donanım yoklama |
| `test_donusum_gecerliligi.py` | 12 | 1 | dönüşüm geçerliliği sınır değerleri |
| `test_dwg_okuyucu.py` | 14 | 5,4 | DWG yan süreci, kaynak dokunulmazlığı, iptal |
| `test_dxf_onfiltre.py` | 6 | 5,3 | ulaşılamayan blok silme |
| `test_eksen_uzat_tasima.py` | 3 | 1 | öteleme değişmezliği sınırda |
| `test_eleman_listesi.py` | 2 | 4 | CSV biçimi |
| `test_esik_toleransi.py` | 3 | 1 | eşik yuvarlama; girdi gerçek paftadan alınmış sayı |
| `test_etiket_metin_okuma.py` | 10 | 1,3 | yazım biçimi değişmezliği + eski okumayla bit eşit |
| `test_etiket_olcegi_birim_uyarisi.py` | 4 | 2,8 | üretilmiş ölçek |
| `test_etiket_olcek.py` | 7 | 8,3 | gerçek paftanın küçültülmüş biçimi; davranış sabitleme |
| `test_etiket_olcek_capraz_temsil.py` | 16 | 2,8,3 | üretici beklentisi; bir test 'bugünkü davranış' |
| `test_etiket_olcek_kimlik_ve_aci.py` | 7 | 1,8 | dönme değişmezliği |
| `test_etiket_olcek_sayisal_sinir.py` | 4 | 1 | 12:1 sınırı ULP |
| `test_geometri_gelismis.py` | 4 | 5 | hayalet kolon yok; bir test yalnız len>=1 |
| `test_geometri_grup_a.py` | 7 | 1 | boyut tutarlılığı, projeksiyon |
| `test_gercek_birim_kurali.py` | 1 | 7 | -m gercek; özel pafta |
| `test_gercek_dxf_ve_sinirlar.py` | 10 | 5,6,4 | adı 'gercek' ama SENTETİK; boş/R12/büyük dosya |
| `test_gercek_pafta_metamorfik.py` | 1 | 7,1 | -m gercek; gerçek planda metamorfik |
| `test_gercekci.py` | 8 | 2 | uret_gercekci.py kurgusu: 24 kolon/38 kiriş; yalnız sayım |
| `test_gorunmez_nesneler.py` | 7 | 2,8 | görünmez bayrak |
| `test_grafik_oturumu.py` | 4 | 4 | macOS grafik oturumu |
| `test_gui_dil.py` | 18 | 4 | çeviri bütünlüğü |
| `test_gui_dil_degisimi.py` | 6 | 4 | arayüz dili |
| `test_gui_kilavuz.py` | 14 | 4 | kılavuz |
| `test_gui_kucuk_pencere.py` | 4 | 4 | yerleşim |
| `test_gui_kume_onerisi.py` | 2 | 4,8 | küme bilgisi |
| `test_gui_kume_uctan_uca.py` | 1 | 4,8 | uçtan uca pencere |
| `test_gui_pafta_turu.py` | 1 | 4 | satır |
| `test_gui_renk.py` | 1 | 4 | renk |
| `test_gui_text_scale.py` | 11 | 4,3 | metin ölçeği |
| `test_gui_worker_safety.py` | 16 | 5,4 | işçi iptali, kaynak değişimi |
| `test_gui_yukleme.py` | 5 | 3,6 | işçide sahne = GUI'de sahne |
| `test_gunluk.py` | 2 | 5 | günlükte yol gizleme (gizlilik) |
| `test_guvenlik.py` | 10 | 5 | kaynak yazma reddi, yedek, izinler |
| `test_hata.py` | 3 | 3 | Bulgu sözleşmesi |
| `test_ilerleme.py` | 2 | 5 | ilerleme geri çağrısı analizi değiştirmez |
| `test_insert_etiket_baglami.py` | 5 | 5,2 | blok içi etiket, kaynak değişmez |
| `test_iptal.py` | 2 | 5 | iptalde çıktı yok, kaynak sağlam |
| `test_iz.py` | 6 | 5 | izleme çekirdeği |
| `test_kalem_katmani.py` | 5 | 8,2 | Sta4CAD kalem katmanı |
| `test_kalibrasyon_fiziksel_olcek.py` | 22 | 1,5,8 | kalibrasyon matematiği + ön tarama kapısı |
| `test_kalibrasyon_ux.py` | 25 | 4,1 | GUI + ölçü projeksiyonu |
| `test_kat.py` | 12 | 2 | uret_kat.py kurgusu; yalnız sayım (alt süreç) |
| `test_katman.py` | 18 | 8 | katman sınıflandırma |
| `test_katman_isvecce.py` | 2 | 8 | sözlük |
| `test_katman_sozlugu.py` | 9 | 8 | sözlük |
| `test_kaynak_baglam.py` | 35 | 8,5 | bağlam sınıfları, kaynak kanıtı |
| `test_kaynak_belge_paylasimi.py` | 3 | 3,5 | paylaşılan belge = yeni ayrıştırma |
| `test_kaynak_geometri_tablosu.py` | 5 | 3,6 | tablo = ezdxf |
| `test_kaynak_yazma_engeli.py` | 1 | 5 | kaynak takma adları |
| `test_kaynak_zinciri.py` | 2 | 5,6 | kaynak zinciri |
| `test_kiris_aralik_bulucu.py` | 1 | 3,6 | aralık araması = eski tarama |
| `test_kiris_blok_raporu_gezgin.py` | 10 | 3,5 | SHA-256 altın kayıt + YENIDEN_KAYIT (motor çıktısı) |
| `test_kiris_cift_olcek_siniri.py` | 1 | 1 | ×10 ölçek değişmezliği sınırda |
| `test_kiris_dusey_gorunus.py` | 7 | 8,1 | görünüş/kesit politikası |
| `test_kiris_eslestirme_hedefli.py` | 6 | 3 | BEKLENEN + ek SHA-256 kayıt; opcode izi |
| `test_kiris_etiket_temsili.py` | 2 | 1 | sınır parçalanmasından bağımsız |
| `test_kiris_genislik_siniri.py` | 6 | 1 | 10/80 cm sınırında gürültüden bağımsız karar |
| `test_kiris_guven.py` | 90 | 8,2,5 | 90 kurgu sahne; güvenilir/belirsiz politikası; kaynak handle'ları |
| `test_kiris_ortak_aks_siniri.py` | 3 | 8 | ortak aks sınırı |
| `test_kiris_paralel_baglam.py` | 18 | 2,8 | parallel_beam_audit üreticisi |
| `test_kiris_parcali_geometri.py` | 1 | 2 | parçalı sınır |
| `test_kiris_yon_invaryansi.py` | 4 | 1 | aday yönü değişmezliği |
| `test_kirpma.py` | 12 | 1,2 | kutu durumu tam hesapla |
| `test_kolon_acik_polyline.py` | 4 | 8,5 | açık polyline toleransı |
| `test_kolon_daire_kirpma.py` | 6 | 1 | elips kutusu analitik + yoğun örnekleme |
| `test_kolon_dizi_gezgin.py` | 6 | 3,4 | SHA-256 altın kayıt (d57413d motoru) |
| `test_kolon_dondurulmus_olculer.py` | 4 | 1,2 | dönme değişmezliği, kenar ölçüleri |
| `test_kolon_gezgin_baglantisi.py` | 7 | 3,4 | SHA-256 altın kayıt (2971586 motoru); iki özet yeniden yazıldı |
| `test_kolon_insert_hatch.py` | 37 | 2,1,5 | blok/dizi dönüşümü, kaynak kimliği |
| `test_kolon_olcu_guveni.py` | 13 | 2,8 | KESIN/YAKLASIK ölçü durumu |
| `test_kolon_perde_sinif.py` | 49 | 8,2,1 | kolon/perde sınıfı, 6,0 bandı (sahip kararı) |
| `test_kume_onerisi_birim_kapisi.py` | 5 | 8 | birim kapısı |
| `test_marka.py` | 2 | 4 | kimlik/ikon |
| `test_metin_tablosu.py` | 4 | 3,6 | tablo açık = kapalı |
| `test_metin_zarfi_onbellek.py` | 3 | 2,6 | ezdxf glif yolu referans |
| `test_motor_dil.py` | 14 | 4 | ileti katalogları |
| `test_nervurlu_kiris.py` | 3 | 8 | sahibin gerçek pafta cevabından kurgu |
| `test_nokta_dizisi.py` | 3 | 1,3 | bit eşit saklama |
| `test_onbellek_yasam_dongusu.py` | 5 | 5,6 | önbellek ömrü |
| `test_ortak.py` | 2 | 1 | blok merkezi |
| `test_ortak_ray_kiris.py` | 3 | 8 | ortak ray |
| `test_paket_gizliligi.py` | 1 | 5 | paket gizliliği |
| `test_patlatilmis_olcu_kaniti.py` | 9 | 8 | patlatılmış ölçü hipotezleri |
| `test_perde_acik_cift.py` | 11 | 8,2 | açık yüz çifti |
| `test_perde_arama_dizinleri.py` | 8 | 3,6 | dizin = tam tarama |
| `test_perde_cizgi_yonu.py` | 2 | 1 | köşe sırası/dönme değişmezliği |
| `test_perde_dogrulama.py` | 12 | 2,3 | perde_audit parametreleri; bir 'bugünkü davranış' |
| `test_perde_etiket.py` | 2 | 1 | eşit oyda belirlenimcilik (alt süreç) |
| `test_perde_gezgin_baglantisi.py` | 14 | 3,4,5 | SHA-256 altın kayıt (JSON); xfail bulgu |
| `test_perde_katmani_etiket.py` | 3 | 8 | etiketten katman |
| `test_perde_ve_kurallar.py` | 18 | 8,5,2 | oran/kalınlık, kaynak kimliği |
| `test_plan_bolge.py` | 8 | 8 | plan bulucu |
| `test_profil_onbellek.py` | 1 | 6 | bir kez hesap |
| `test_proje_olcusu_kalibrasyonu.py` | 5 | 5,8 | proje ölçüsü kapıyı açmaz |
| `test_rapor_api.py` | 5 | 5,3 | API/CLI sözleşmesi |
| `test_rapor_semasi.py` | 3 | 3 | JSON şeması |
| `test_rapor_uyumluluk.py` | 17 | 3 | rapor alanları geriye uyum |
| `test_scale_conflict.py` | 4 | 8,2 | SCA-001 çoğunluk oylaması yok |
| `test_scale_risk_audit.py` | 3 | 2 | risk üreticisinin doğru ölçeği |
| `test_stres_uc_durumlar.py` | 7 | 5 | uç durumlar: çökmez/takılmaz |
| `test_stress_audit.py` | 1 | 5,2 | 300 nesne; 9/3/3 üreticiden türetilebilir |
| `test_temizle.py` | 3 | 5,8 | temizle CLI (alt süreç) |
| `test_veri_butunlugu_grup_b.py` | 12 | 5 | kaynak/ölçek kapısı |
| `test_yonetmelik.py` | 7 | 2,8 | eşikler madde metninden |
| `test_yuvarlama_toleransi.py` | 8 | 1,8 | DWG yuvarlaması |
