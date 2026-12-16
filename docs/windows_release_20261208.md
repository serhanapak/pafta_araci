# Windows acil test release'i - 2026-12-08

Kaynak: `db3b18f`, son commit edilmis surum. Calisma klasorundeki tamamlanmamis dosya guvenligi degisikligi bu release'e alinmadi: mevcut calisma agacinda 7 test hatasi goruldu (6 davranis uyumsuzlugu, 1 donanim sorgusu). Bu calismalar kendi klasorunde korunuyor.

Temiz release agacinda yerel tam test gercek ciktisi: `1534 passed, 4 deselected in 37.51s`. Dort dislanan test ozel gercek pafta verisi gerektirir; bu release kontrolunde calistirilmadi. Motor geometrisi, birim ve toleranslar degismedi.

`.github/workflows/windows-release.yml`: Windows x64 uzerinde test, self-contained .NET DWG okuyucusu, PyInstaller, paket motor testi ve offscreen GUI acilis kontrolu. Yalniz sentetik demo dosyalari uretilip pakete eklenir. ZIP ve SHA-256 artifact olarak saklanir; kontrollerden sonra `v0.2.0-windows-rc.1` on surumu yayinlanir. Ayni etiket zaten varsa uzerine yazilmaz.

**Yayin dogrulandi:** kullanici `f4ba46a` commit'ini main'e push etti.
[Windows Actions kosusu](https://github.com/serhanapak/pafta_araci/actions/runs/48064359414)
4 dk 18 s sonunda basarili; [release](https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.0-windows-rc.1)
yayimlandi. `SCA-win-x64.zip` 95.898.450 bayt (91,5 MiB), SHA-256
`cef2e25665d45b401fe5ffd050944181446c87cec7eb39d3d869d6b24f8d0e0e`.
GitHub API'dan asset durumu `uploaded`, taslak degil. Terminal agi DNS hatasi verdigi icin
kullanici push etti; sonuc web uzerinden kontrol edildi.
Gercek Windows ilk denemesi ve acik dosya-acilis sorunu [saha kaydinda](windows_saha_testi_20261208.md).
Analiz henuz insan tarafindan denenmedi. Sonraki commit edilmemis guvenlik ve lisans-metaverisi
degisiklikleri bu ZIP'te yoktur.

Yayin sonrasi: Windows bilgisayarda ZIP'i tamamen cikar, SCA.exe'yi ac, demo_TR.dxf ile 18 kolon / 2 perde adayi / 31 kiris kontrolu yap. Gercek cizimlerin kopyalarini kullan; ciktiyi ayri dosyaya kaydet. Dis paylasim hazirliginin diger maddeleri bu acil release'ten ayri olarak acik kaliyor.
