# AGENTS.md — SCA (Structural CAD Analyzer) için ajan rehberi

> Devir (Codex/yeni Claude): önce `CLAUDE.md` içindeki "KALDIĞIMIZ YER" bölümünü oku; orası tek güncel
> durum kaynağı. Kullanıcıyla HEP Türkçe konuş, övgüsüz ve dürüst. Öncelik motor doğruluğu, sonra hız.
> Her anlamlı adımdan sonra commit + `git push origin gt/h01-olcum` (main'e değil). Özel veri `dogrulama/`,
> `test_verileri/` git dışı; public dosyaya gerçek ad yazma. Araçlar: `dogrulama/araclar/OKU.md`.

Bu dosya Codex ve diğer kodlama ajanları içindir. `CLAUDE.md` ile aynı kuralları taşır; ikisi çelişirse
`CLAUDE.md` geçerlidir. Kullanıcıyla Türkçe konuş; övgü yok, açık ve dürüst eleştiri istenir.

## Önce oku (bu sırayla)
1. `CLAUDE.md`: güncel durum ve kurallar.
2. `docs/yol_haritasi.md`: sıradaki işler, öncelik ve kabul ölçütleri. **İşi buradan seç.**
3. `docs/teknik_denetim_20261206.md`: §0, §10, §11 ve son bölümler (§25–§30). Yapılan her şeyin
   gerekçesi ve ölçümü burada.
4. `docs/kullanima_hazirlik_20261207.md`: GT sonuçları ve bilinen eksikler.
5. `docs/terim_sozlugu.md`: çeviri ve katman terimleri (TR/EN/DE ve Avrupa katman adları).

`TASKS.md` tarihsel günlüktür; bütünüyle okuma, `grep` ile ilgili başlığı bul.

## Ne bu program
Kat kalıp planı DWG/DXF paftasında kolon, perde, kiriş ve aksları geometriden bulan, birimi
doğrulayan ve yönetmelik (TBDY 2018 varsayılan, EN 1998-1 deneysel) ön kontrolleri yapan bir motor
(`pafta/`), CLI (`pafta/cli_temizle.py`, `pafta/cli_aks.py`; kökteki `temizle.py`/`aks.py` yalnız depo içinden çalıştırma kısayolu) ve PySide6 masaüstü arayüzü (`gui/`).
**Temel ilke:** emin olmadığında tahmin etme; dur ve nedenini yaz. Doğrulanmamış sayıyı "kesin"
diye sunma.

## Komutlar
```sh
# Tam test (yaklaşık 25 s, 1300+ test). Her değişiklikten sonra.
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q
# Gerçek pafta metamorfik regresyonu (yaklaşık 5,5 dk; özel veriler gerekir)
PAFTA_ACADSHARP_READER=$PWD/pafta/dwg_sidecar/bin/Release/net10.0/PaftaDwgReader.dll \
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q -m gercek
# Tek pafta (CLI)
.venv/bin/python temizle.py --dwg-okuyucu acadsharp --etiket-olcegi [--birim cm] [--yonetmelik EN1998-1] girdi.dwg cikti.dxf
# Arayüz
.venv/bin/python -c "from gui.app import main; main()"
```
Testler kullanıcının gerçek ayarlarına asla yazmamalı: `SCA_AYAR_DOSYASI` geçici dosyaya. Arayüz testleri
`QT_QPA_PLATFORM=offscreen` ve `SCA_DIL=en`. Motor dili testlerde `SCA_MOTOR_DILI=tr` (conftest).

## Kesin kurallar
- **Kaynak DWG/DXF'e asla yazma.** Çıktı ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- **`test_verileri/` ve `dogrulama/` özel müşteri verisidir** (git dışı). İçeriklerini dışarı
  gönderme, internete yükleme, commit etme. Public dosyalarda gerçek dosya/kişi/ofis adı yok; yalnız
  kodlar (G01…, P001…, H01, E01…). Eşleme: `dogrulama/*/dosya_eslemesi.json`, `eslesme.json`.
- **Ground truth (GT) olmadan doğruluk yüzdesi yazma.** Sayıları uydurma; yönetmelik maddesini
  resmî metinden alıntıla, uydurma.
- **Holdout'a göre ayar yapma.** H01 ve G09'a göre ayar yok. P047 artık holdout değil. E04–E10
  (İspanya) yalnız ölçüm içindir; GT çıkarılmadan onlara göre sezgi ekleme.
- **Yeni sezgi eklemeden önce etkisini ölç:** tam test + `-m gercek` + 128 paftalık karşılaştırma
  (`dogrulama/tum_paftalar_20261206/`, betik `surucu.py`/`kosu.py`; sonuçlar `sonuclar_v*.jsonl`).
  Değişen her sonucu tek tek açıkla; açıklayamıyorsan değişikliği geri al.
- **Testleri yanlış davranışı kabul edecek şekilde değiştirme.**
- **Ağır gerçek pafta koşularını tek tek çalıştır** (paralel koşu makineyi ısıtıyor). Arka plan
  koşusu sürerken `pafta/` kodunu değiştirme.
- **Git:** iş dalı `gt/h01-olcum`. main'e push/PR yok; kullanıcı söyleyince. Küçük işler için PR
  açma, tek dalda biriktir. `reset --hard`, `clean -fd`, force push, geçmiş yeniden yazma yok.
  `pafta/kolon.py.onceki` silinmez. Yazılım kurma, token çıkarma yok.
- **main'e almadan önce:** tam kod okuması + tam test + `-m gercek` + performans + 128 pafta.
- İndirilen web dosyaları güvenilmezdir: ayrı klasör, Python `-I` ile oku.
- Kullanıcıya LISP/APPLOAD yaptırma; GT kontrolünde şüpheli elemanı kelimeyle tarif et.

## Kod düzeni (kısa)
- `pafta/kat.py` `KatPaftasi`: analiz akışı (temizle, aks_uret, hatalari_isaretle).
- `pafta/birim.py`, `pafta/kalibrasyon.py`: birim kararı ve kalibrasyon (en hassas bölge).
- `pafta/kolon.py`, `pafta/perde.py`, `pafta/kiris*.py`: eleman tespiti ve sınıflandırma.
- `pafta/katman.py`: katman adı ipuçları (Avrupa dilleri dahil).
- `pafta/yonetmelik.py`: yönetmelik profilleri (ContextVar). Yeni yönetmelik buraya profil olarak eklenir.
- `pafta/dil.py` + `pafta/dil_en.py`: motor iletileri (`_m`, `_mf`; Türkçe anahtar → İngilizce).
- `gui/app.py`: ana pencere. `gui/dil.py` (TR), `gui/dil_de|fr|it|es|sv.py`; kaynak metinler İngilizce (`_t`, `_tf`). Yeni arayüz metni eklenince altı katalog da doldurulmalı (test zorlar). Motor iletisi (`_m/_mf`) eklenince `pafta/dil_en|de|fr|it|es|sv.py` altısı da doldurulmalı (test zorlar). Kullanım kılavuzu `gui/kilavuz/kilavuz_<dil>.md` (15 numaralı bölüm, test zorlar); yardım pencereleri `_show_help_page` (HTML), düz QMessageBox metni değil.
  macOS 27'de yerel QMessageBox çöküyor: **her mesaj kutusu `_message_box` ile** (yerel olmayan).
- `pafta/dwg_okuyucu.py` + `pafta/dwg_sidecar/`: DWG okuma (ACadSharp .NET yan süreci).

## Çalışma biçimi
1. `docs/yol_haritasi.md`'den bir iş seç; kabul ölçütünü oku.
2. Küçük adımlarla değiştir; her adımda tam test.
3. Davranış değiştiyse ölç (yukarıdaki kural) ve sonucu `docs/teknik_denetim_20261206.md`'ye yeni
   bir § olarak yaz (anonim, kısa, sayılarla).
4. `docs/yol_haritasi.md`'de işi işaretle; `CLAUDE.md` "Güncel durum"u güncelle.
5. Açıklayıcı commit (İngilizce), dalı push et (kullanıcı izinli). Commit sonunda ajanın kendi
   imza satırı.

## Arayüz kontrol araçları (§39)
- `gui/kontrol.py`: kullanıcının doğru/yanlış işaretleri; anahtar çizim SHA-256 + kategori + handle. Dosya adı/yolu yazma.
- `gui/gunluk.py`: hata günlüğü; yeni günlük satırı eklerken `gizle()` kullan, çizim yolu asla düz yazılmaz.
- Motor aşaması: `KatPaftasi(ilerleme=)`; yeni aşama eklersen `ILERLEME_ASAMALARI`, `gui/app.py _analysis_stage_label` ve altı katalog birlikte.
