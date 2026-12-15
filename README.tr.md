<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="gui/varliklar/sca/logo_dark.svg">
    <img src="gui/varliklar/sca/logo_light.svg" alt="SCA · Structural CAD Analyzer" width="180">
  </picture>
</p>

# Structural CAD Analyzer

[![testler](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml/badge.svg)](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml)
[![DOI](https://img.shields.io/badge/DOI-10.6084%2Fm9.figshare.35325967-blue)](https://doi.org/10.6084/m9.figshare.35325967)

[English](README.md) | Türkçe

Yapısal kat planı çizimlerini (DXF; isteğe bağlı okuyucuyla DWG) okuyup ham CAD
çizgilerinden kolon, perde, kiriş ve aks envanteri çıkaran, her sonucu onu üreten
kaynak nesneye bağlı tutan bir **çizim inceleme aracı**. Yapı analizi yazılımı
değildir; yönetmelik uygunluğu veya taşıyıcı sistem güvenliği kararı vermez.

Doğrulama yöntemi, ölçülen sonuçlar ve performans ayrıntıları İngilizce
[README](README.md)'de; tüm denetim kaydı
[`docs/teknik_denetim_20261206.md`](docs/teknik_denetim_20261206.md)'de.

> **Test edecek mühendisler için indirme — ön sürüm paketleri.**
> Paketler, SHA-256 dosyaları ve üretilmiş örnek pafta
> [yayın sayfasındadır](https://github.com/serhanapak/pafta_araci/releases) (son yayımlanan:
> v0.2.2-beta.2). Windows ve Linux masaüstü saha testi tamamlanmadı; Linux paketi glibc 2.43
> ya da üstünü ister.
> Önce kısa [test rehberini](docs/beta_test_rehberi.md#türkçe) okuyun: kurulum, ilk
> deneme, bilinen sınırlamalar ve sorun bildirme. Paketler kod imzalı ya da
> notarize edilmiş değildir.

## Kurulum ve doğrulama durumu

Windows hazır paket, Windows/macOS/Linux kaynak kurulumu ve DWG okuyucusu için
[kurulum rehberine](docs/kurulum.md) bakın. Hazır Windows ZIP'inde Python/.NET gerekmez.

Güncel beta sürümünün test, CI ve gerçek pafta tutarlılık sonuçları
[CHANGELOG](CHANGELOG.md) ve [sürüm notlarında](docs/github_release_v0.2.2-beta.1.md) yazılıdır.
Sentetik test sayıları doğruluk ölçüsü değildir.

Bağımsız mühendis doğrulaması henüz yoktur. Bütün referans işaretlemelerini proje sahibi
(inşaat mühendisliği öğrencisi ve geliştirici) yaptı. Bağımsız referans (0 pafta), geliştiricinin
çıktıyı görmeden yaptığı referans (H01 dikey elemanlar ve ilk 54 kiriş çizgisi) ve çıktıdan
türetilmiş referans (H01 kiriş incelemesi, P047) birbirinden ayrıdır.

H01 ham işaretleme: dikey TP/FP/FN **38/0/5**. Beş kaçan işaretin ikisi referans hatasıdır
(aynı noktada çift işaret), **üçü incelenmedi**; kalan 38 işaretin 38'i ve sınıfları eşleşir.
Kiriş, ham işaretleme (54 çizgi): 2026-12-06 motoru **53/24/1**, 2026-12-11 motoru **53/30/1**.
Sahip ilk 24 fazla tespiti çıktıyı görerek kiriş/konsol kabul etti (çıktıdan türetilmiş **77/0/1**;
iki tarafın birlikte kaçırdığını gösteremez). Güncel motorun altı ek adayı **incelenmedi**.
P047: dikey **25/25**, sınıf **25/25**, kiriş **38/0/0** (ilk referansla 38/0/4); referansı SCA
çıktısından başlatıldı ve geliştirmede kullanıldı, bağımsız doğruluk kanıtı değildir.
128 dosyalık küme (128 ayrı içerik, yaklaşık 26 proje klasörü, 3 insan referansı, 0 bağımsız
referans) regresyon kaydıdır, doğruluk testi değildir.
Bu paftalardan genel doğruluk yüzdesi çıkarılmaz; tarihsel ölçümler ve yanlılıklar
[teknik denetim §25–§28](docs/teknik_denetim_20261206.md) içinde korunur.

## Ne Yapar?

- `$INSUNITS` ve çizim geometrisini birlikte değerlendirerek desteklenen (`mm`, `cm`, `m`) birimi seçmeye çalışır; kanıt yetersiz veya çelişkiliyse otomatik analizi durdurur. Kullanıcı tarafından verilen özel ölçek kalibrasyonu ayrı bir varsayımdır; fiziksel doğrulama sayılmaz. Eski R12 (`AC1009`) veya eksik tablolu DXF dosyalarını `AC1015` sürümüne kurtarabilir.
- Farklı ofis standartlarındaki katman adlarını (`KOLON`, `COLUMN`, `z9-COL`, `STUP`, `KIRIS`, `BEAM`, `GREDA`, `PERDE`, `WALL`, `AKS`, `GRID` vb.) eşleştirir.
- Uçları tolerans içinde birleşen açık kolon poligonlarını kapatır (uçları uzak olanlar açık kalır ve uyarı verilir), üst üste binmiş mükerrer çizgileri eler, `CIRCLE` ve `INSERT` blok kolonlarını okur.
- Paralel çift kiriş çizgilerinden ve kapalı poligon kesitlerden kiriş merkez ekseni (`KIRIS_EKSEN`), perde poligonlarından perde ekseni (`PERDE_EKSEN`) üretir.
- Kaynak çizimdeki desteklenen aks geometrilerini okur. Kaynak aks yoksa kolon merkezlerinden türetilen referansları ayrı ve doğrulanmamış olarak raporlar; bunları kaynak aks sayısına veya doğrulanmış açıklık hesabına katmaz.
- **Ölçeği çizimin kendisinden okur.** Birçok pafta kağıt ölçeğinde çizilir (metre
  cinsinden 1/50 plan, anlamsız inç başlığı). Kapalı şekillerin yanındaki
  `SB21 70/30` gibi kesit yazıları ile ölçülen boyut standart bir ölçeğe oturuyorsa
  ölçek ve kolon katmanı **önerilir**; kullanıcı onaylarsa açık kalibrasyon olarak
  kullanılır. 128 gerçek dosyada analiz edilebilen dosya 13 → 84, yanlış ölçek önerisi 0.
  Kalanların çoğu kalıp planı değil (donatı detayı, tablo, aplikasyon, mimari);
  paftanın kendi başlıkları bunu gösteriyorsa SCA bunu açıkça söyler.
- **Tüm projeyi tek dosyada tutan paftalar.** Kat planları (çoğu zaman iki kopya),
  drenaj, makine dairesi, tablolar ve detaylar yan yana olduğunda her "… KALIP PLANI"
  başlığını ve üstündeki kolonları bulur; arayüzde Plan listesinden tek tıkla o plan
  analiz bölgesi olur.
- **Yönetmelik profili** (`--yonetmelik`, arayüzde `Analiz → Yönetmelik`): `TBDY2018` (varsayılan) ya da
  `EN1998-1` (deneysel). Profil yalnız perde tanımını ve minimum kolon ön taramasını, maddesiyle belirler:
  TBDY 2018 7.6.1.2 (uzun kenar en az 6 × kalınlık), 7.3.1.1 (300 mm, dairesel 350 mm); EN 1998-1:2004 5.1.2
  (perde: uzunluk/kalınlık 4'ten büyük), 5.5.1.2.2 (DCH kolon en az 250 mm). Kat yüksekliği ya da tasarım
  kuvveti gerektiren maddeler değerlendirilmez. EN 1998-1 henüz bir Avrupa paftasıyla doğrulanmadı.
- **Yedi dil:** arayüz, motor iletileri ve kılavuz Türkçe (`tr`), İngilizce (`en`), Almanca (`de`),
  Fransızca (`fr`), İtalyanca (`it`), İspanyolca (`es`) ve İsveççe (`sv`) sunulur.
  Çevirilerin tümü ana dili o dil olan mühendislerce bağımsız incelenmedi.
  Varsayılan sistem dilidir; `Görünüm → Dil / Language`, `pafta-gui --dil en` veya `SCA_DIL=de`
  ile değiştirilir. Açık çizim, görünüm ve bölge korunur; sonuçları yenilemek için analizi tekrarlayın.
  CLI/JSON iletileri varsayılan Türkçedir; `SCA_MOTOR_DILI=en` veya desteklenen diğer kodlarla seçilir.
  Terimler: [sözlük](docs/terim_sozlugu.md).
- **Masaüstü arayüz** (`pafta-gui`): katman kutucukları, nesnenin kendi rengi ve dolu
  taramalar AutoCAD'deki gibi; tüm projeyi taşıyan bir paftada yakın zoom karesi ~5 ms,
  açılışta pencerenin en uzun donması 1,4 s (önce 4,8 s).
- Kiriş ucu/kolon yakınlığı ve aks kesişimleri için geometrik uyarılar ile sınırlı TBDY 2018 ön kontrolleri raporlar; bunlar mesnet doğrulaması, yönetmelik uygunluğu veya taşıyıcı sistem güvenliği kararı değildir. Bulgular istenirse `PAFTA_HATA` katmanında işaretlenebilir.

Kiriş raporunda `kiris_sayisi` geriye dönük olarak tüm adayları içerir.
`guvenilir_kiris_sayisi` geometrik olarak eşleşmiş sınır çiftlerini,
`belirsiz_kiris_sayisi` ise doğrulanmamış tek çizgi ve poligon adaylarını gösterir.
Geometrik eşleşme kirişin yapısal türünün veya kesit yüksekliğinin kanıtı değildir.
Tek çizgi gerçek bir kiriş olabilir; bağımsız kanıt bulunmadan belirsiz kalır.
Kolon/perde şekil sınıfları da fiziksel türün bağımsız mühendislik doğrulaması değildir. Kaynak akslar, kolon merkezlerinden üretilen tahmini koordinatlardan ayrı raporlanır; tahminler kaynak aks olarak sunulmaz.

## Kurulum

```bash
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
pip install -e ".[dev]"
```

## Kullanım

Komut satırından:

```bash
pafta-temizle ham_pafta.dxf temiz_pafta.dxf
pafta-aks temiz_pafta.dxf aksli_pafta.dxf
```

Kolon merkezi tahminlerinin DXF'ye yazılması varsayılan olarak kapalıdır. Açıkça
istenirse bu doğrulanmamış referanslar yalnız `AKS_TAHMIN` kesikli katmanında
oluşturulur:

```bash
pafta-aks temiz_pafta.dxf aksli_pafta.dxf --tahmini-akslar
```

JSON çıktı almak veya birimi elle sabitlemek için:

```bash
pafta-aks temiz_pafta.dxf aksli_pafta.dxf --birim cm --json
```

İsteğe bağlı ACadSharp DWG okuyucusu açıkça seçilebilir. Dönüşüm geçici
DXF'e yapılır; kaynak DWG değişmez ve analiz çıktısı ayrı bir `.dxf` dosyası
olmalıdır:

```bash
pafta-temizle kaynak.dwg analiz.dxf --dwg-okuyucu acadsharp --birim mm
```

Kağıt ölçeğinde çizilmiş paftada (metre cinsinden 1/50, inç başlık) analiz
durur ve kolon kesit yazılarının gösterdiği ölçeği önerir. Öneriyi komut
satırında açıkça kabul etmek için `--etiket-olcegi` eklenir; bu bir kullanıcı
kalibrasyonudur, fiziksel doğrulama değildir:

```bash
pafta-temizle pafta.dwg analiz.dxf --dwg-okuyucu acadsharp --tek-plan --etiket-olcegi
```

Bu okuyucu varsayılan olarak etkin değildir. Yan süreç ve dağıtım seçenekleri,
MIT lisansları ve kaynak commit bilgisi `pafta/dwg_sidecar/README.md` ile
`pafta/dwg_sidecar/VERSION.md` içinde açıklanır. LibreDWG ile önceden DXF'e
dönüştürülmüş çizimler mevcut DXF akışında açılmaya devam eder; ODA File
Converter ürüne dahil edilmez.

İsteğe bağlı `--bolge XMIN YMIN XMAX YMAX`, çizimin dünya koordinatlarında
bir analiz alanı seçer. Örneğin `pafta-aks giris.dxf sonuc.dxf --birim mm
--bolge 0 0 10000 12000`. Python API'sinde aynı seçim
`KatPaftasi("giris.dxf", birim_zorla="mm", analiz_bolgesi=(0, 0, 10000, 12000))`
ile yapılır. Bölge çizim birimindedir ve kendi başına birim kanıtı değildir.
Yalnızca sınır kutusu bütünüyle bölgeye giren desteklenen nesneler alınır;
sınırı kesen, sınırı hesaplanamayan ve desteklenmeyen nesneler dışlanır.
Rapor, dışlanan nesne türlerini ve nedenlerini içerir. INSERT yerleşimleri
iç içe 16 seviyeye kadar dönüştürülür (tam INSERT zinciri raporlanır); kolon
katmanında birden fazla ayrık ayak izi taşıyan bloklar plan kabı sayılıp
modelspace gibi analiz edilir. Kırpılmış (XCLIP) bloklar desteklenmez.
Blok içinden gelen kiriş sınırlarına kiriş etiketi, yalnızca sınırın tekil
WCS kopyası doğrulanabiliyorsa eşleştirilir.
Bölge seçildiğinde çıktı kaynak dosyadan farklı olmalıdır.

Python içinden:

```python
from pafta.kat import KatPaftasi

pafta = KatPaftasi("kat_plani.dxf")
pafta.temizle("temiz.dxf", gorsel_hata=True)
rapor = pafta.aks_uret("aksli.dxf", gorsel_hata=True)

print(rapor.konsol_raporu())
```

`KatPaftasi.temizle()` ve `KatPaftasi.aks_uret()` çağrılarında çıktı yolu
zorunludur. Yol verilmezse kaynak çizim değiştirilmeden `ValueError` üretilir.
Güncel kaynakta hedef, kaynakla aynı fiziksel dosyaysa yazma reddedilir; sembolik/sabit bağlar
ve büyük-küçük harf farkıyla aynı dosyaya giden yollar da buna dahildir.
Bu, eski açıkça aynı yola yazma CLI/API davranışını bilerek kaldırır: eski çağrılarda
farklı bir çıktı yolu verin. İlk Windows test paketi bu düzeltmeden önce derlendi;
o pakette çizimin kopyasıyla ve ayrı çıktı yoluyla çalışın.

Belirli bir çizim standardında aks, balon ve etiket katmanları farklıysa,
Python API'sindeki `aks_etiket_katman_profili={"GRID_MAIN": ("GRID_SYMBOL", "GRID_LABEL")}`
seçeneğiyle bu katman ilişkisi açıkça verilebilir. Varsayılan motor bu tür
katman adı eşleşmelerini tahmin etmez.

### Demo paftalar (özel veri yok)

```bash
python ornek_pafta/demo/uret.py   # dört kalıp planı: TR, IT, ES, SV çizim alışkanlıkları
python ornek_pafta/demo/kos.py    # motoru çalıştırır, sonucu bilinen cevabın yanına yazar
```

Paftalar üretildiği için cevap bilinir (her birinde 18 kolon, 2 perde, 31 kiriş). Temiz çizimde davranışı
gösterir, gerçek paftalardaki doğruluğu değil. Şu anki sonuç: TR ve IT tam; ES ve SV'de kolon ve kirişlerin
hepsi bulunuyor, perdeler bulunmuyor (perde katmanı ve etiketi henüz tanınmıyor).

## Test

```bash
pytest              # birim ve sentetik regresyon testleri (yaklaşık 1.450, ~30 s)
pytest -m gercek    # özel gerçek paftalarda metamorfik testler (~5 dk; veri yoksa atlanır)
```

## Teknik kapsam ve sınırlar

**v0.2.2-beta.1 ölçek önerisinin bilinen sınırları.**

- Kesit etiketlerinden (ör. "S12 30/60") üretilen otomatik ölçek önerisinin bu
  sürümde üç bilinen zayıflığı vardır. Açılı çizilmiş kolonları okumaz; böyle
  bir planda öneri çıkmaz. İkinci bir çizim ölçeğini sınamaz: büyütülmüş
  detaylar ya da ikinci bir plan ana plandan kalabalıksa kalabalık grubun
  ölçeği önerilir. Kesit ölçüsü gibi yazılmış kapı/pencere etiketleri
  ("P9 90/80") kolon etiketi sanılabilir ve pencere katmanı kolon katmanı diye
  önerilebilir. Öneri kendiliğinden uygulanmaz: kabul etmeden önce bildiğiniz
  bir ölçüyle karşılaştırın.

**Analiz kapsamı.** Fiziksel ölçüler ve TBDY ön taraması yalnızca analiz
kapsamı doğrulanmışsa üretilir: bir analiz bölgesi seçildiğinde veya dosyanın
tek bir kat planı olduğu `--tek-plan` / `kapsam_onayli=True` ile beyan
edildiğinde. Beyan, tüm çizimin sınırlarını kapsayan bir bölge seçmekle
aynı sonucu verir. Plan bir blok (veya iç içe bloklar) içindeyse bölgesiz
analizde de düzleştirilir (`TASIYICI_BLOK_DUZLESTIRILDI`). Bölgesiz tam paftada (plan + kesit + detay veya mimari pafta)
eleman sayıları tüm dosyadaki geometrik adaylardır, kat bazında eleman adedi
değildir. Türk statik paftalarında sık görülen "başlık mm, çizim cm" durumunda
otomatik birim kararı verilmez; birim açıkça seçilmelidir. Kullanıcı birimi
seçtiğinde ve sıkı geometrik hipotez (en az 5 bağımsız örnek, hepsi aynı birim
aralığında) aynı birimi gösterdiğinde fiziksel ön tarama koşullu olarak yapılır;
başlık çelişkisi raporda uyarı olarak kalır. Eşik karşılaştırmaları sınırın
binde biri kadar çizim gürültüsü payı kullanır.

**Doğruluk.** Eleman bazında doğruluk yalnızca insan ground truth'u ile
`tools/benchmark.py` kullanılarak ölçülür (`docs/ground_truth_rehberi.md`).
Ölçülmüş bir doğruluk oranı yayımlanana kadar bu araç bir inceleme
yardımcısıdır; yazılım testi sayısı doğruluk göstergesi değildir. Yazılı kiriş
kesit notları ("30/60") Türk pratiğine göre cm kabul edilir.

Analiz, DXF geometrisini ağırlıklı olarak WCS/plan XY izdüşümünde işler.
Desteklenen kaynaklar arasında LINE, doğrulanabilir kapalı LWPOLYLINE ve
eski POLYLINE kesitleri, CIRCLE, bazı tek kapalı polyline HATCH sınırları,
seçili INSERT içindeki desteklenen doğrudan çocuk geometri ve kiriş için
paralel çizgi çiftleri bulunur. Bu biçimlerin desteklenmesi, çizimin fiziksel
eleman türünü doğrulamaz. Eğrisel, çok yollu/boşluklu HATCH,
XCLIP, dinamik blok ve diğer çözümlenemeyen örnekler kapsam uyarısı veya
belirsiz kayıt olarak kalabilir; tüm CAD semantiği çözümlenmiş sayılmaz.

Otomatik birim kararı yalnızca uygulamanın desteklediği `mm`, `cm` ve `m`
birimleri için güvenli kanıt bulunduğunda yapılır. `$INSUNITS`, `$MEASUREMENT`,
DIMLFAC veya yazılmış ölçü metni tek başına fiziksel ölçek kanıtı değildir.
Kullanıcı seçimi ve WCS noktalarıyla açık kalibrasyon varsayım olarak
raporlanır; çelişkili kalibrasyon analizi durdurur. Kalibrasyon ve birim
belirsizliği raporda saklanır.
Açık birim seçimini destekleyen kanıt yetersizse de fiziksel ölçüler ve TBDY
ön taraması değerlendirilmez. Ham geometri analizi seçilen ölçek varsayımıyla
sürebilir; eşleştirme toleransları da bu varsayıma bağlıdır.

GUI'de `Analiz → Özel ölçek kalibrasyonu…` (İngilizce: `Analysis → Calibrate custom scale…`) ile A ve B noktaları çizimden
seçilebilir; endpoint ve düz segment midpoint yakalamaları görünür kaynak
geometriden yapılır. Bilinen fiziksel mesafe ve birimi kullanıcı sağlar.
DIMENSION değerleri yalnızca incelenebilir ölçek önerileridir; metin override'ları
ve geometri uyuşmazlıkları görünür kalır. Öneriler modelspace DIMENSION
nesnelerinden hesaplanır; blok tanımlarındaki DIMENSION nesneleri ayrıca kapsam
notunda sayılır. Hiçbir öneri kullanıcı açıkça uygulamadan analize aktarılmaz.
Uygulanan kalibrasyon, çizim dışında uygulama yerel verisinde tam kaynak yolu ve
SHA-256 ile saklanır; yeniden açıldığında otomatik uygulanmaz, yalnız aynı dosya
içeriği için kullanıcı tarafından yüklenebilir. Kaynak DWG/DXF dosyasına
kalibrasyon yazılmaz.

`kiris_sayisi` ve benzeri sonuçlar geometrik aday sayılarıdır. Geometrik
eşleşme, KZ etiketi veya kolon/perdeyle çizim-içi temas bağımsız fiziksel
doğrulama değildir. Tahmini akslar kolon merkezi kümelerinden türetilir ve
kaynak paftadaki aks geometrisinden ayrı raporlanır. TBDY çıktıları yalnızca
gerekli uygulanabilirlik bilgileri yoksa koşullu ön taramadır; yapı analizi,
deprem güvenliği veya kesin yönetmelik uygunluğu değerlendirmesi değildir.

Temizleme sırasında kolon/kiriş uç yakalama yalnızca analiz kopyasındaki XY
koordinatlarını etkileyebilir; özgün kaynak dosyası değiştirilmez ve LINE
uçlarının Z koordinatları korunur. Bölge çıktısı ve R12 sürüm yükseltmesi
ayrı çalışma belgesi kullanır; kaynak handle ilişkisi doğrulanamıyorsa özgün
handle iddiası oluşturulmaz. Çıktı ayrı dosyaya atomik olarak yazılır.
Mevcut farklı bir çıktı dosyası için otomatik yedek alınmaz; korunacak çıktılar için yeni bir ad seçin.
Alt düzey kayıt yardımcısının yedekleme desteği, analiz API'sinin kaynağa yazmasına izin vermez.

Birim ve sentetik testler her push'ta Linux, Windows ve macOS'ta çalışır (Python
3.14; Linux'ta ayrıca 3.11). Gerçek pafta doğrulaması ve arayüzün elle denenmesi
yalnız macOS'ta yapıldı. Qt arayüzü `.[gui]` ile ayrıca kurulur. DWG okuma isteğe
bağlı, .NET 10 tabanlı ACadSharp yan sürecidir; hedef işletim sistemi ve
mimari için ayrıca yayımlanıp doğrulanması gerekir. macOS dışındaki gerçek
GUI ve paketli DWG okuyucu platform doğrulaması yapılmadan desteklenmiş
sayılmaz. İlk Windows x64 test paketi CI'da test ve paket açılış kontrollerini geçti;
gerçek Windows masaüstünde elle kullanım ayrıca doğrulanmalıdır.
Proje lisansı **MIT**: [LICENSE](LICENSE). Qt/PySide6 LGPL/GPL metinleri ve
üçüncü taraf bildirimleri [lisanslar/](lisanslar/THIRD_PARTY_NOTICES.md) altında,
wheel ve masaüstü paketinde bulunur.

**Kiriş ucu temas listesi.** `kanitlar.uc_destegi.kontur_temas_adaylari` listesi
(kapsam kodu `kontur_temas_kapsami: "KOLON_ROLU"`) yalnız kolon rolüne seçilen
katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde
olmaması kiriş ucunun perdeye değmediği anlamına gelmez (perdenin kendi kaydı,
ekseni konturuna değen kirişleri listeler). Temas geometrik bir gözlemdir,
doğrulanmış mesnet değildir.

**Tutarlılık uyarıları (geliştirme dalında; yayımlanmış sürümde yok).** SCA, düşey elemanlar ayrık
çizim öbeklerinde toplandığında, bir öbek bir başkasını aynı ya da farklı ölçekte tekrarladığında ve
kesit etiketi ("S12 30/60") çizilen kesitle uyuşmadığında uyarır. Bunlar yalnız uyarıdır: sayımdan
eleman silinmez ve gerçek paftalarda henüz kimse gözle doğrulamamıştır. Etiket denetimi, çizimdeki
etiketlerin çoğu okunup kesitleriyle uyuşmadıkça susar; örtüşen ya da hafif kaymış kopya kolonlar hâlâ
uyarısız iki kez sayılır.

## Proje geçmişi

SCA, Kasım 2026'da DXF temizleyici ve aks üretici olarak paylaşılan `pafta_araci`dan
doğdu (`main` dalı, PR #1'e kadar). Kasım sonundan itibaren denetlenip bir çizim
inceleme aracına dönüştürüldü: birim ve kapsam kapıları, kaynak handle izlenebilirliği,
iç içe bloklar, DWG okuma, ground truth ve gerçek pafta regresyonu, ardından masaüstü
arayüz. Depo ve Python paketi özgün adını korur; komutlar hâlâ `pafta-temizle` /
`pafta-aks`.

[`structural-cad-analyzer-audit`](https://github.com/serhanapak/structural-cad-analyzer-audit)
deposu, 28 Kasım 2026'da dış kod denetimi için alınmış tek commit'lik bir kaynak
anlık görüntüsüdür; yalnız başvuru içindir ve bu depo onun yerini alır.

## Code signing policy

[Kod imzalama politikası — hazırlık taslağı](CODE_SIGNING_POLICY.md).
SCA, SignPath Foundation programına **henüz kabul edilmedi**. Yayımlanmış Windows
ön sürümü bu entegrasyonla imzalanmış değildir; başvuru hazırlığı sertifika veya
tamamlanmış imzalama altyapısı anlamına gelmez.

## Teşekkür

- **Elif İlayda Soylu** — Bu yolculuk boyunca gösterdiği sabır, bana olan inancı, verdiği motivasyon ve her koşulda yanımda olduğu için gönülden teşekkür ederim.
- **Hasan Yücel** — Bağımsız Windows testleri, detaylı performans ölçümleri, hata raporları ve değerli teknik geri bildirimleri için teşekkür ederim.
- **Oğuzhan Okur** — Claude erişimini benimle paylaşarak projenin geliştirilmesine ve teknik açıdan ilerlemesine sağladığı değerli katkılar için teşekkür ederim.
