# Beta 3 CI düzeltme raporu — 2026-12-16

## Kapsam

İnceleme tabanı `beta3/test-surumu` dalındaki `0c7e65b` commit'idir. Main,
motor dalları, yedek dallar ve yayımlanmış sürümler değiştirilmemiştir.

İncelenen koşular:

- Testler: `49745662522`
- Windows kurulum: `49745662591`

## Kök nedenler

### Windows Python 3.14 testleri

Koşu 5.901 test, 32 skip, 12 xfail ve 8 failure ile sona erdi. Hatalar motor
algoritmalarından kaynaklanmadı:

- Qt/Windows yazı ölçüleri, elided durum çubuğu etiketlerinin ayırdığı alanı
  `minimumSizeHint()` değerinden küçük hesapladı; ilerleme saatinin sonu da
  genel orta-elision tarafından kısaltıldı.
- Geçici dışa aktarma dosyası hatasında Windows yol karşılaştırması, seçilen
  hedef ile gizli geçici dosya ailesini eşleştiremedi.
- Windows 8.3 ev yolu, POSIX biçimli test/log metninde açık kaldı.
- `shasum` alt süreci Windows koşucusunun eksik `ComSpec` ortam değişkeni
  nedeniyle başlatılamadı.

### Inno Setup

`windows-kurulum` koşusu Chocolatey'nin Inno Setup 6.7.1'in zaten kurulu
olduğunu bildirmesine rağmen `ISCC.exe`'yi yalnızca iki sabit klasörde aradı.
Kurulu derleyici PATH veya Chocolatey araç yolunda olduğunda bu değer
bulunamadı; dolayısıyla derleme adımına geçilmeden durdu.

## Uygulanan düzeltmeler

- Durum etiketi elision'ı, `… · 12 s` zaman ekini koruyacak şekilde platformdan
  bağımsızlaştırıldı; elidable etiketin etkin minimum genişliği ayrılan alanı
  aşmıyor.
- Geçici çıktı yolu hedef dosya ailesiyle sağlam biçimde eşleştiriliyor.
- Kısa Windows ev yolu gizleme, POSIX biçimli log metninde de uygulanıyor.
- `shasum` test alt sürecine Windows'ta eksikse `ComSpec` sağlanıyor.
- Inno Setup keşfi sabit yolların yanında Chocolatey yollarını ve `Get-Command`
  sonucunu kullanıyor.

Testleri devre dışı bırakma, beklenen sonucu değiştirme veya xfail'e çevirme
yapılmadı. Motor dosyalarına dokunulmadı.

## Yerel doğrulama

Değişiklikler temiz geçici clone üzerinde, aday dal içeriğiyle çalıştırıldı:

```text
89 passed in 6.44s
```

Komut kapsamı: `test_gui_ux_beta3.py`, `test_gunluk.py`,
`test_paket_sha256.py`; `git diff --check` temizdir.

GitHub Actions Windows üzerinde yeniden çalıştırılmadan düzeltmelerin CI'da
başarılı olduğu söylenemez. Bu çalışma oturumunda dış uzak dala push yapılmadı.
