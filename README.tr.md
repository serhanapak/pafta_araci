<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="gui/varliklar/sca/logo_dark.svg">
    <img src="gui/varliklar/sca/logo_light.svg" alt="SCA · Structural CAD Analyzer" width="180">
  </picture>
</p>

# Structural CAD Analyzer (SCA)

[![testler](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml/badge.svg)](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml)
[![DOI](https://img.shields.io/badge/DOI-10.6084%2Fm9.figshare.35325967-blue)](https://doi.org/10.6084/m9.figshare.35325967)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[English](README.md) | Türkçe

SCA, betonarme bir **kalıp planını** (DXF; isteğe bağlı okuyucuyla DWG) okuyup ham CAD
çizgilerinden **kolon, perde adayı, kiriş ve aks** envanteri çıkaran açık kaynak bir
masaüstü ve komut satırı aracıdır. Her sonuç onu üreten kaynak nesneye bağlıdır;
aracın kuramadığı şeyler tahmin edilmez, belirsiz olarak bildirilir.

> **SCA geometrik bir ön kontrol aracıdır, taşıyıcı sistem hesap yazılımı değildir.**
> Yapısal analiz yapmaz, yönetmelik uygunluğunu veya taşıyıcı sistem güvenliğini
> denetlemez ve yetkin bir mühendisin incelemesi ile onayının yerine geçmez.
> TBDY 2018 / EN 1998-1 kontrolleri yalnız çizilmiş geometri üzerinde koşullu ön
> taramadır.

**İçindekiler:** [Problem](#çözdüğü-mühendislik-problemi) · [Özellikler](#temel-özellikler) ·
[Ekran görüntüleri](#ekran-görüntüleri) · [Girdi standardı](#girdi-standardı-beta-3) ·
[Gereksinimler](#sistem-gereksinimleri) · [Kurulum](#kurulum) ·
[Hızlı başlangıç](#hızlı-başlangıç) · [Örnek](#örnek-kalıp-planı-ve-beklenen-çıktı) ·
[WBLOCK rehberi](#autocadde-dosya-hazırlama-wblock) · [Desteklenen çizimler](#desteklenen-ve-desteklenmeyen-çizimler) ·
[Mimari](#motor-mimarisi) · [Benchmark](#benchmark-sonuçları) ·
[Sınırlamalar](#bilinen-hatalar-ve-sınırlamalar) · [Yol haritası](#sürüm-yol-haritası) ·
[Katkı](#katkıda-bulunma-ve-hata-bildirme) · [Atıf](#atıf-ve-akademik-kayıtlar) ·
[Lisans](#lisans)

## Çözdüğü mühendislik problemi

Statik ofisler kalıp planlarını, anlamı veride değil alışkanlıkta saklı CAD dosyaları
olarak paylaşır: kolon "birinin `KOLON`, `PEN3` ya da `PILARES` adını verdiği katmandaki
kapalı bir şekil", kiriş "yanında `K108 30/60` gibi bir etiket olan iki paralel çizgi"dir.
Böyle bir çizimi denetlemek (kaç kolon var, hangi kiriş hangi kolona bağlanıyor, yazılan
kesit çizilenle uyuşuyor mu) gözle yapılır; yavaştır ve hataya açıktır. SCA geometriyi
okur, her elemanı arkasındaki kanıtla önerir, kararı mühendise bırakır.

## Temel özellikler

- **Kolon ve perdeler:** kapalı çoklu çizgi, daire, çizgi döngüsü, tarama sınırı ve blok
  sembollerinden; kesit oranına göre kolon / perde adayı / sınırda olarak sınıflanır,
  ölçülen kesitle birlikte.
- **Kirişler:** paralel kenar çizgisi çiftlerinden; kaynak etiket (ör. `K108 30/60`) tek
  anlamlı eşleşiyorsa bağlanır ve yazılan genişlik çizilen genişlikle karşılaştırılır.
- **Kolon–kiriş ağı:** ekseni doğrudan ya da başka kirişler üzerinden hiçbir kolon
  kümesine ulaşmayan kiriş adayı belirsiz bildirilir (dosyada kalmış kesit, donatı veya
  birleşim detayı çizgilerinde tipik).
- **Akslar** kaynak çizimden okunur; kolon merkezinden aks tahmini ayrı bildirilir, kaynak
  aks gibi sunulmaz.
- **Birim bir karardır, varsayım değil.** `$INSUNITS` başlığı ile ölçülen geometri
  karşılaştırılır; çelişki ya da zayıf kanıtta analiz durur ve açık birim, iki noktalı
  kalibrasyon ya da çizimin kendi kesit etiketlerinden okunan ölçeğin onayını ister.
- **Gerçek CAD yapısı:** iç içe `INSERT` (16 düzeye kadar), `MINSERT` dizileri, aynalı ve
  döndürülmüş bloklar, OCS/WCS dönüşümleri; her sonuç kendi `INSERT` zincirini taşır.
- **Kaynak koruması:** kaynak çizime hiçbir zaman yazılmaz; çıktı ayrı dosyaya gider,
  kaynağa çıkan çıktı yolları (bağlantı, büyük/küçük harf eşleri) reddedilir.
- **Yedi arayüz dili** (en, tr, de, fr, it, es, sv); açık ve koyu tema. Çevirilerin hepsi
  ana dili o dil olan mühendislerce gözden geçirilmedi.

## Ekran görüntüleri

Beta 3 geliştirme sürümünün gerçek ekran görüntüleri (Qt ekransız çizim, üretilmiş demo
plan, özel veri yok).

![Beta 3 girdi kapsamını gösteren boş pencere](docs/gorseller/beta3_kapsam_tr.png)

*Dosya açılmadan önce pencere yükleme uyarısını gösterir: yalnız tek katın kalıp planı.*

![Üretilmiş Türkçe demo kalıp planının analizi](docs/gorseller/beta3_demo_tr.png)

*Üretilmiş demo planı `demo_TR.dxf` tek plan olarak analiz edildi: 18 kolon, 2 perde adayı
ve 31 kiriş; her satır kaynak nesnesine bağlı.*

## Girdi standardı (Beta 3)

> **Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir.**

Girdiyi hazırlamak kullanıcının sorumluluğundadır: denetlemek istediğiniz katı AutoCAD'de
ayrı bir DWG/DXF dosyasına aktarın ([WBLOCK rehberi](#autocadde-dosya-hazırlama-wblock)).
SCA mimari planları, kesitleri veya detayları güvenilir biçimde tanıyamaz, ayıramaz ve
engellemez. Güvenilmemesi gereken iki sınırlı denetim vardır: mahal adları olup taşıyıcı
eleman etiketi olmayan bir çizimde bütün adaylar belirsiz işaretlenir (hiçbiri gizlenmez);
kalıp planına benzemeyen bir tüm-çizim analizi `KAPSAM_STATIK_KALIP_PLANI_DEGIL` kapsam
uyarısıyla durur. Aynı girdi uyarısı programın açılış ekranında yedi dilde ve kullanım kılavuzunun başında gösterilir.
Karma paftaların otomatik ayrıştırılması Beta 3'ün parçası değildir.

## Desteklenen dosya biçimleri

| Biçim | Destek |
|---|---|
| DXF (R12–R2018) | [ezdxf](https://ezdxf.readthedocs.io/) ile okunur |
| DWG | İsteğe bağlı ACadSharp yan süreciyle (yayın paketlerinde hazır; kaynak kurulumda .NET 10 gerekir) |
| Çıktı | İşaretli kopya (ayrı DXF) ve JSON rapor ([şema](docs/rapor_semasi_1.0.json)) |

## Sistem gereksinimleri

| | Yayın paketi | Kaynak koddan |
|---|---|---|
| İşletim sistemi | Windows 10/11 x64, Apple Silicon macOS, Linux x64 (glibc ≥ 2.43) | Windows, macOS, Linux |
| Python | gerekmez | 3.11 veya üstü (CI 3.14'ü, Linux'ta ayrıca 3.11'i sınar) |
| .NET | gerekmez | yalnız DWG okuyucusunu derlemek için .NET 10 SDK |
| Bellek | Büyük DWG dosyalarında (yaklaşık 150 bin nesne) yerel ölçümde tepe yaklaşık 2 GB; tek kat planları çok daha azını kullanır | aynı |

Paketler **kod imzalı değildir** (Windows: Authenticode yok; macOS: yalnız ad-hoc imza,
notarize değil). Çalıştırmadan önce yayımlanan SHA-256 değerini doğrulayın.

## Kurulum

**Yayın paketi.** Sisteminize uygun paketi
[yayın sayfasından](https://github.com/serhanapak/pafta_araci/releases) indirin (son ön
sürüm `v0.2.2-beta.2`; Beta 3 hazırlanıyor), `.sha256` dosyasıyla doğrulayın, açın ve
`SCA`'yı çalıştırın. Ayrıntı: [test rehberi](docs/beta_test_rehberi.md#türkçe).

**Kaynak koddan (macOS / Linux):**

```sh
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[gui]'
.venv/bin/pafta-gui
```

**Kaynak koddan (Windows PowerShell):**

```powershell
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[gui]"
.venv\Scripts\pafta-gui.exe
```

Linux'ta Qt sistem kitaplıkları gerekebilir:
`libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`. DWG okuyucusunun kaynaktan
derlenmesi [kurulum belgesinde](docs/kurulum.md) anlatılır.

## Hızlı başlangıç

**Masaüstü:** tek katlık kalıp planını açın (Dosya → Aç ya da dosyayı pencereye
sürükleyin), **Tüm çizim = tek plan** düğmesine basın, sorulursa birimi onaylayın veya
seçin. Sonuçlar tabloda görünür; **Sonraki belirsiz** (F3) incelenmesi gerekenleri sırayla
gösterir.

**Komut satırı:**

```sh
# Dosya tek katın kalıp planı, geometri santimetre
pafta-temizle plan.dxf sonuc.dxf --birim cm --tek-plan --json

# DWG, ACadSharp okuyucusuyla
pafta-temizle plan.dwg sonuc.dxf --dwg-okuyucu acadsharp --birim cm --tek-plan

# Kağıt ölçekli çizim (ör. metre ile çizilmiş 1/50 plan): analiz durur ve çizimin kendi
# kesit etiketlerinin söylediği ölçeği bildirir; açıkça kabul edin
pafta-temizle plan.dwg sonuc.dxf --dwg-okuyucu acadsharp --tek-plan --etiket-olcegi
```

**Python:**

```python
from pafta.kat import KatPaftasi

with KatPaftasi("plan.dxf", birim_zorla="cm", kapsam_onayli=True) as pafta:
    rapor = pafta.temizle("sonuc.dxf")

for eleman in rapor.dikey_elemanlar:            # kolon ve perdeler
    print(eleman["sinif"], eleman["kisa_kenar"], eleman["uzun_kenar"], eleman["kaynak_handleleri"])
print(rapor.guvenilir_kiris_sayisi, "güvenilir kiriş,", rapor.belirsiz_kiris_sayisi, "belirsiz")
```

## Örnek kalıp planı ve beklenen çıktı

Bilinen cevaplı dört üretilmiş kalıp planı (Türk, İtalyan, İspanyol ve İsveç çizim
alışkanlıkları) depoyla gelir:

```sh
python ornek_pafta/demo/uret.py   # demo_TR.dxf, demo_IT.dxf, demo_ES.dxf, demo_SV.dxf yazar
python ornek_pafta/demo/kos.py    # motoru çalıştırır, her sonucu bilinen cevabın yanında yazar
```

Beklenen çıktı (plan başına bir satır; kısaltılmış):

```text
TR GT {'kolon': 18, 'perde': 2, 'kiris': 31} -> {'durum': 'TAMAM', 'kolon': 18, 'perde': 2, 'belirsiz_dikey': 0, 'kiris_guvenilir': 31, 'kiris_belirsiz': 0, ...}
IT GT {'kolon': 18, 'perde': 2, 'kiris': 31} -> {'durum': 'TAMAM', 'kolon': 18, 'perde': 2, 'belirsiz_dikey': 0, 'kiris_guvenilir': 31, 'kiris_belirsiz': 0, ...}
ES ... SV ...  (aynı sayılar)
```

Planlar temiz üretilmiş çizimlerdir: davranışı gösterir, gerçek paftalardaki doğruluğu değil.

## AutoCAD'de dosya hazırlama (WBLOCK)

Proje dosyasının **kopyası** üzerinde çalışın; SCA girdisini hiç değiştirmez, ama kopya
özgün dosyanızı AutoCAD'deki kazara değişikliklerden korur.

1. Kopyayı açın ve denetlemek istediğiniz katın kalıp planına yakınlaşın.
2. `WBLOCK` (ya da `W`) yazıp Enter'a basın. **Blok Yaz** (Write Block) penceresi açılır.
3. **Kaynak** (Source) altında **Nesneler**'i (Objects) seçin.
4. **Temel nokta** (Base point) `0, 0, 0` kalsın; plan özgün koordinatlarını korur.
5. **Nesneler** altında **Nesne seç**'e (Select objects) basın, kat planının tamamını
   (kolonlar, perdeler, kirişler, etiketleri ve akslar; kesitleri, detayları, tabloları ve
   antedi dışarıda bırakın) bir pencereyle seçin, Enter'a basın; **Koru** (Retain) seçili
   kalsın.
6. **Hedef** (Destination) altında dosya adını ve klasörü verin; **Ekleme birimi** (Insert
   units) olarak planın çizildiği birimi seçin (Türkiye'de çoğunlukla santimetre).
7. **Tamam**'a basın. Yeni dosyayı SCA'da açın. DXF vermek isterseniz yeni dosyayı açıp
   `SAVEAS` → *AutoCAD DXF* ile kaydedin.

WBLOCK blok içindeki etiketleri ve katman adlarını korur; hiçbir şeyi yeniden adlandırmanız
gerekmez.

## Desteklenen ve desteklenmeyen çizimler

| Beta 3'te desteklenir | Beta 3'te desteklenmez |
|---|---|
| Dosya başına tek katın betonarme kalıp planı | Mimari kat planları |
| Kapalı çoklu çizgi, daire, çizgi döngüsü, tarama veya blok olarak kolonlar | Kesitler, görünüşler, donatı ve birleşim detayları |
| Etiketli ya da etiketsiz paralel çizgi çifti olarak kirişler | Birden çok kat ya da birden çok çizim içeren paftalar |
| Model alanı geometrisi, iç içe ve aynalı bloklar | XCLIP ile kırpılmış bloklar, dinamik blok parametreleri |
| cm, mm, m geometri; kesit etiketli kağıt ölçekli çizimler | Eğri ya da çok döngülü tarama sınırları |
| TR çizim alışkanlıkları (doğrulandı); Avrupa alışkanlıkları (deneysel) | Çelik, ahşap ya da yığma yapılar |

## Motor mimarisi

```
DXF / DWG ──► okuyucu (ezdxf; DWG için ACadSharp yan süreci)
          ──► birim kararı (başlık ↔ ölçülen geometri; çelişkide durur)
          ──► bölge / taşıyıcı blok düzleştirme (kaynak handle ve INSERT zinciri haritası)
          ──► kolon ve perdeler ──► kirişler (çift, etiket, bağlam, kolon–kiriş ağı) ──► akslar
          ──► rapor (JSON) + işaretli kopya (ayrı DXF)
```

| Modül | Görev |
|---|---|
| `pafta/kat.py` | Akış, birim ve kapsam kapıları, rapor |
| `pafta/bolge.py` | Bölge belgeleri, iç içe blok düzleştirme, handle kökeni |
| `pafta/kolon.py`, `pafta/perde.py` | Düşey elemanlar ve perde adayları |
| `pafta/kiris.py`, `pafta/kiris_ag.py` | Kiriş eşleştirme, etiket ilişkilendirme, kolon–kiriş ağı |
| `pafta/aks.py` | Kaynak akslar ve etiketleri |
| `pafta/birim.py`, `pafta/kalibrasyon.py`, `pafta/etiket_olcek.py` | Birim kanıtı, kalibrasyon, kesit etiketlerinden ölçek |
| `gui/` | Masaüstü arayüz (PySide6) |
| `tools/benchmark.py` | Referans eşleştirme: eleman türü başına TP / FP / FN |

Çalışma ilkeleri: her bildirilen eleman kaynak handle'larını taşır; belirsiz geometri atılmaz
ya da yükseltilmez, belirsiz bildirilir; fiziksel kontroller yalnız birim ve çizim kapsamı
kurulduğunda çalışır; hiçbir kural belirli bir çizime göre ayarlanmaz.

## Benchmark sonuçları

Test sayıları doğruluk değildir. Üç tür kanıt ayrı tutulur.

**1. Herkesin tekrarlayabileceği (üretilmiş planlar).** `python ornek_pafta/demo/kos.py`:
4 plan × (18 kolon, 2 perde, 31 kiriş), hepsi bulundu, belirsiz 0 (çıktı yukarıda).

**2. Elle işaretlenmiş referanslı gerçek planlar (özel çizimler, yalnız sayılar).**
Güncel motorla [`tools/benchmark.py`](tools/benchmark.py) üzerinden ölçüldü. İki plan da
geliştirme sırasında kullanıldı; bu yüzden bağımsız holdout sonucu ve genel doğruluk
oranı **değildir**.

| Plan | Eleman | Referans | TP | FP | FN |
|---|---|---|---|---|---|
| P047 (düzeltilmiş referans) | kolon + perde | 25 | 25 | 0 | 0 |
| P047 | güvenilir kiriş | 38 | 38 | 0 | 0 |
| H01 (ham referans) | kolon + perde | 43 | 38 | 0 | 5 |
| H01 (ham referans) | güvenilir kiriş | 54 | 53 | 30 | 1 |

H01'de sonraki inceleme kaçan 5 işaretin düşey eleman olmadığını gösterdi; mühendis
kiriş "yanlış tespitlerinin" 24'ünü gerçek kiriş veya konsol olarak kabul etti. Bu inceleme
SCA çıktısı görülerek yapıldığından ham sayılar gösterilir.

**3. 128 gerçek çizimde regresyon** (özel; yeni bir kullanıcı gibi dosya dosya): 0 çökme,
0 kaynak dosya değişikliği; motor sürümleri arasındaki her fark bir değişiklik korunmadan
önce incelenip açıklanır. Bunlar tutarlılık denetimidir, doğruluk değil.

Beta 3 için yalnız tek kat kalıp planlarından oluşan, referansları doğrulanmış ayrı bir
benchmark hazırlanıyor; o tamamlanana kadar doğruluk yüzdesi yayımlanmaz.

## Bilinen hatalar ve sınırlamalar

- **Gerçek çizimlerde genel doğruluk ölçülmedi.** Eleman düzeyinde referansı olan yalnız iki
  gerçek plan var; ikisi de geliştirmede kullanıldı.
- Dikdörtgen kolonlardan **başka katmanda, taramasız çizilmiş yuvarlak kolonlar** bulunmaz
  (gerçek bir Sta4CAD planında görüldü).
- **Kolonsuz köşede** birbirine dayanan iki kiriş belirsiz kalabilir.
- **Karma paftalar** (planla birlikte kesit ve detay) çok sayıda belirsiz kiriş adayı üretir
  ve kesitteki şekilleri kolon sayabilir; dosya başına tek plan kullanın.
- **Kesit etiketlerinden ölçek önerisi** eğik çizilmiş kolonları okumaz; kesit ölçüsü gibi
  yazılmış kapı-pencere etiketleri ("P9 90/80") onu yanıltabilir. Öneri hiçbir zaman
  sessizce uygulanmaz: bildiğiniz bir ölçüyle karşılaştırıp onaylayın.
- **Avrupa desteği deneyseldir:** elle denetlenmiş Avrupa paftası yok.
- **Desteklenmeyenler:** XCLIP ile kırpılmış bloklar, dinamik blok parametreleri, eğri ya da
  çok döngülü tarama sınırları.
- **Masaüstü paketleri** CI'da Linux, Windows ve macOS'ta sınanır; gerçek çizim doğrulaması
  macOS'ta yapılır. Windows ve Linux'ta bağımsız masaüstü saha testleri sürüyor.

## Sürüm yol haritası

| Sürüm | Odak |
|---|---|
| v0.2.2-beta.3 (hazırlanıyor) | Tek plan girdi standardı; kolon, yuvarlak/L kolon, kiriş ve perde doğruluğu; kolon–kiriş ve kiriş–kiriş bağlantıları; doğrulanmış tek kat benchmark'ı; dokümantasyon |
| Sonrası | Karma paftaların otomatik ayrıştırılması; Avrupa referans çizimleri; çok büyük DWG'lerde hız ve bellek; imzalı paketler |

Ayrıntılı plan: [`docs/yol_haritasi.md`](docs/yol_haritasi.md).

## Katkıda bulunma ve hata bildirme

- **Hata:** SCA sürümü, işletim sistemi, beklenen ve görülen sonuçla bir
  [issue](https://github.com/serhanapak/pafta_araci/issues) açın. JSON raporunu ya da ekran
  görüntüsünü ekleyin; sahibi değilseniz ve paylaşma izniniz yoksa **gerçek proje çizimi
  eklemeyin**. Sorunu yeniden üreten küçük bir sentetik DXF en iyisidir.
- **Kod:** depoyu çatallayın, dal açın, `pytest` çalıştırın (tüm testler geçmeli; bir
  değişiklik geçsin diye test gevşetilmez) ve değişikliği ile kanıtını anlatan bir pull
  request açın. Tespit değişiklikleri sentetik test ve mümkünse gerçek çizimlerde öncesi /
  sonrası karşılaştırması ister.
- **Doğruluk verisi:** elle işaretlenmiş referanslı bir kalıp planı paylaşabiliyorsanız
  [ground truth rehberine](docs/ground_truth_rehberi.md) bakın.

## Atıf ve akademik kayıtlar

| Kayıt | Bağlantı |
|---|---|
| DOI (Figshare yazılım kaydı) | [10.6084/m9.figshare.35325967](https://doi.org/10.6084/m9.figshare.35325967) |
| Yazar ORCID | [0009-0004-6143-4635](https://orcid.org/0009-0004-6143-4635) |
| Software Heritage arşivi | [swh:1:snp:9753581c6099ed0f675db4465e29d482586c62f7](https://archive.softwareheritage.org/swh:1:snp:9753581c6099ed0f675db4465e29d482586c62f7) |
| Atıf meta verisi | [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json) |
| Proje sitesi | <https://serhanapak.github.io/pafta_araci/> |

Yer aldığı listeler (birleşmiş kayıtlar, doğrulandı):
[awesome-digital-civil-engineering](https://github.com/Ayberkrk/awesome-digital-civil-engineering),
[Awesome-AECO](https://github.com/awesome-aeco/Awesome-AECO).

## Lisans

MIT ([`LICENSE`](LICENSE)). Üçüncü taraf bileşenler ve lisansları (Qt/PySide6 LGPL-3.0;
ezdxf, ACadSharp ve CSUtilities MIT) `lisanslar/THIRD_PARTY_NOTICES.md` dosyasındadır;
paketlenmiş program bu metinleri taşır.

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
