# SCA durum raporu — 2026-12-08 (ayrıntılı)

> Sonraki çalışma: [dış paylaşım hazırlığı](dis_paylasim_hazirligi_20261208.md) ve
> [Windows release kaydı](windows_release_20261208.md). Aşağıdaki sayılar raporun yazıldığı andaki durumdur.

Bu belge, 7–8 Aralık gece/gündüz turunun tamamını, açık işleri ve kararları tek yerde toplar. Kısa devir notu
`CLAUDE.md`'de, iş sırası `docs/yol_haritasi.md`'de, teknik ayrıntı `docs/teknik_denetim_20261206.md` §43–§44'tedir.

## 1. GitHub durumu
| Konu | Durum |
|---|---|
| `main` | `7da529d`: gece turunun tamamı TEK commit (squash). Ağaç eski `gt/h01-olcum` ile birebir aynı. |
| Gizlilik | `main` geçmişi tarandı: gerçek ad / parsel numarası / e-posta / kişisel yol 0; DWG 0. |
| Çalışma dalı | `gt/devam` (main'den). Yeni işler burada; main'e yalnız kullanıcı isteyince. |
| `gt/h01-olcum` (uzak) | **Silinmedi** (araç izni reddetti). İki commit'inde bir parsel numarası geçiyor. Kullanıcı kendisi silmeli: `git push origin --delete gt/h01-olcum` ya da GitHub → Branches → çöp kutusu. |
| Diğer eski dallar | `development/*`, `fix/windows`, `perf/*`: tarandı, gerçek veri yok. |

**Kesin kural (kullanıcı):** GitHub'da hiçbir dalda/commit'te gerçek pafta veya ondan türeyen bilgi olmaz.
Public dosyalarda yalnız kodlar (P001, G02, T05…). Gerçek dosya adları yalnız `dogrulama/` (git dışı).

### Gizlilik denetiminin ayrıntısı
- DWG: geçmişte hiç yok.
- DXF: sentetik (`aks_kat`, `gercekci_*`, `ornek_kat`, `temiz_kat`, `bozuk_kat`; yazıları yalnız 1–6 ve A–D) ve
  internetten herkese açık İngilizce örnekler (`ornek_pafta/ek_testler/*`, `two-bay-slab...`; eski dallarda
  `web_kaynakli/` ezdxf/jscad örnekleri). Müşteri paftası yok.
- Resim: `docs/gorseller/arayuz_demo_acik.png`, `..._koyu.png` (sentetik demo paftanın ekranı).
- JSON: `docs/rapor_semasi_1.0.json` (şema), `ornek_pafta/demo/gt.json` (demo cevabı).
- **Küçük açık nokta:** `testler/test_eksen_uzat_tasima.py` ve `testler/test_kiris_guven.py` içinde gerçek
  paftalardan alınmış birkaç koordinat sayısı var (ör. -15132,55). Tek başına bina/kişi tanıtmaz, pafta değildir.
  İstenirse sabit ötelemeyle sentetik değerlere çevrilir (test geometrisi değişmeden). Main geçmişinde zaten var;
  geçmişi yeniden yazmak kurallara aykırı, yalnız son sürüm temizlenebilir.

## 2. Bu turda yapılanlar (hepsi doğrulandı)
### Motor
| İş | Ne değişti | Doğrulama |
|---|---|---|
| Aynalı plan birim kapısı | `pafta/birim.py`: (0,0,−1) dikdörtgen/daire kanıt sayılır, noktalar WCS'ye (x ters) | Demo ayna testi TR+SV geçiyor; 128 pafta v22 = v21, 0 fark |
| AB kiriş etiketleri | T/V/B aileleri + mm kesit notu, yalnız EN 1998-1 profilinde | Demo testleri; TBDY'de etki 0 |
| AB perde katmanları | `BETONGVAGG`, `MURO`+`HA` yalnız EN profilinde | 7205 gerçek katman adında TBDY etkisi 0 |
| İsveççe katmanlar | PELARE, BALK/BALKAR, AXEL/AXLAR | Gerçek İsveç paftasında DENENMEDİ |
| Hız | Uzamsal ön elemeler, etiketleri bir kez ayrıştırma | G02 93,8 → 73,3 s; 7 ağır paftada tam rapor JSON eşit |
| Fuzz bulguları | Dev koordinatta sınırsız ızgara döngüsü, `int(inf)` çökmesi | 600 + 400 fuzz koşusu temiz; zaman sınırlı regresyon testi |
| Modül düzeni | Kök `ortak/cli_olcek/temizle/aks` → `pafta/` | Eski komutlar ince kabuklarla çalışıyor |

### Arayüz ve komut satırı
- `gui/app.py` 5299 → 3232 satır; `gorunum`, `yukleme`, `bicim`, `olcek_penceresi` modülleri.
- Ham motor kodları 7 dilde kelimeyle (kalibrasyon durumu dahil). Gerçek çok planlı DWG'de betikli yolculuk:
  sonuç tablosunun 179 hücresinde ham kod yok; kaynak SHA-256 değişmedi.
- CSV'de ondalık virgül (İngilizce dışı); "Pafta türü: kat kalıp planı değil mi?" ayrı satırı.
- CLI: dosya yok / klasör / izin yok / DXF değil iletileri Türkçe; çıkış kodları aynı.
- PyInstaller paketi derlendi; paketlenmiş programda duman testi (kolon=12) geçti, arayüz çökmeden açıldı.

### Proje
- **Lisans: MIT** (kullanıcı onayı). `lisanslar/`: LGPL-3.0, GPL-3.0 (Qt/PySide6), ezdxf/ACadSharp/CSUtilities MIT,
  `THIRD_PARTY_NOTICES.md`. Wheel ve PyInstaller paketi bu metinleri taşır.
- Rapor şeması 1.0, dört dilde demo paftaları (bilinen cevap), metamorfik testler, README ekran görüntüleri.

## 3. Ölçümler
| Ölçüm | Sonuç |
|---|---|
| Testler | 1534 geçti (~35 s) |
| 128 gerçek pafta | v22 = v21: 127 karşılaştırıldı, 0 fark, kaynak dosyalar değişmedi |
| Gerçek pafta metamorfik (`-m gercek`) | 4/4 geçti (~5,5 dk) |
| G02 bellek (bölgesiz tam pafta) | okuma 1,22 GB → kolon 1,64 → **kiriş tepe 2,34 GB** → bitiş 2,15 GB |
| tracemalloc | G02'de pratik değil (57 dk bitmedi); aşama RSS yöntemi kullanıldı |

## 4. Yapılmayanlar ve gerekçesi
| İş | Neden yapılmadı | Ne gerekiyor |
|---|---|---|
| KB23 (P001) | Etiketin yanında çift çizgili aday yok; etiket birleştirmek kiriş kazandırmaz | Kullanıcı AutoCAD'de çizgilere bakacak |
| G02 bellek seçenek 1 | Ham belge 14 yerde okunuyor; kazanç en çok ~1 GB, değişiklik geniş | Önce kiriş aşamasının geçici belleği (P001'de) ölçülecek |
| MTEXT kesit notu, L-terfi | Sonuçları değiştirir; GT olmadan ölçülemez | GT'li paftalar |
| Tolerans merkezileştirme | Yalnız yeniden düzenleme; kazanç yok, risk var | Düşük öncelik |
| P001 kiriş bölme | Onaylı; ama kör düzeltme olmaması için önce tanı | Bkz. 5.1 |
| Uzak `gt/h01-olcum` silme | Araç izni reddetti | Kullanıcı siler (bkz. 1) |

## 5. Sıradaki işler (öncelik sırasıyla, kabul ölçütüyle)
### 5.1 P001 nervürlü / eğik kirişler (onaylı)
Hedef: KB04, KB10, KB11, KB13–KB15 (eğik ~21°), KB34 (~45°). Kullanıcının AutoCAD cevabı:
`dogrulama/manuel_kontrol_20261207/P001_nervurlu_kirisler.md`. Kiriş bir yüzü sürekli çizgi, öbür yüzü cep uçlarının
kesikli hattı; uzun ortak çizgi kolon/etiket sınırında bölünmeli.
1. Tanı: `pafta/kiris.py` `_shared_rail_pairs` koşullarını (aynı katman, yasal genişlik, rayın üstünde ≥%80, eşler
   örtmüyor, şeritte tek etiket, tek ray) her hedef etiket için yazdıran geçici betik; hangi koşulda düştüğü tabloya.
2. Yalnız düşülen koşulu genişlet; yalnız kaynak etiketi olan durumda.
3. Kabul: P001 etiketli kiriş 23'ten yukarı, yanlış kiriş yok; 128 pafta v23'te açıklanamayan fark 0. Değilse geri al.
### 5.2 GT ölçümü (kullanıcı sayacak)
`dogrulama/gt_p074/sorular.md`: P074 bodrum, P074 1. normal, P089 2. normal; kör sayım (motor sonucu dosyada yok).
Cevap gelince her plan bölgesinde ayrı koşu; dikey, sınıf, kiriş TP/FP/FN tablosu. Bu paftalara göre AYAR YOK.
### 5.3 P008 çift sayım ve etiketsiz perde
1/50 plan + 1/25 detay aynı katmanda. Detay ölçeğindeki kopyayı ayır. Kabul: elle sayımla eşit.
### 5.4 G02 bellek
P001'de yalnız `kiris` modülü için tracemalloc; en büyük geçici yapıyı küçült. Kabul: tepe düşer, tam rapor eşit.
### 5.5 Kalan yavaş döngüler
`_kaynak_etiket_eslesmeleri`, `_ayrik_kesit_notu_adaylarini_bagla`, `section_labels_for_support`. Bayt eşitliğiyle.
### 5.6 Paketleme CI
`paketleme/paket.yml` → `.github/workflows/` (GitHub token'ında `workflow` izni açılınca).
### 5.7 Kod sağlığı
`MainWindow` (~2800 satır) bölme; davranış değişmeden, 128 pafta eşitliğiyle.

## 6. Kullanıcıdan beklenenler
1. Uzak `gt/h01-olcum` dalını silmek (bkz. 1).
2. `dogrulama/gt_p074/sorular.md` cevapları.
3. KB23'ün AutoCAD'deki çizgileri.
4. İsteğe bağlı: test koordinatlarını sentetiğe çevirme kararı.

## 7. Komutlar
- Test: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q`
- 128 pafta: `.venv/bin/python -I dogrulama/tum_paftalar_20261206/surucu.py sonuclar_v23.jsonl`, sonra
  `.venv/bin/python -I dogrulama/araclar/v_kars.py sonuclar_v22.jsonl sonuclar_v23.jsonl`
- Eşitlik: `ESKI_REF=<commit> bash dogrulama/araclar/esdeger.sh G02 P073 G04 P105 P106`
