# Windows acil test release'i - 2026-12-08

Kaynak: `db3b18f`, son commit edilmis surum. Calisma klasorundeki tamamlanmamis dosya guvenligi degisikligi bu release'e alinmadi: mevcut calisma agacinda 7 test hatasi goruldu (6 davranis uyumsuzlugu, 1 donanim sorgusu). Bu calismalar kendi klasorunde korunuyor.

Temiz release agacinda yerel tam test gercek ciktisi: `1534 passed, 4 deselected in 37.51s`. Dort dislanan test ozel gercek pafta verisi gerektirir; bu release kontrolunde calistirilmadi. Motor geometrisi, birim ve toleranslar degismedi.

`.github/workflows/windows-release.yml`: Windows x64 uzerinde test, self-contained .NET DWG okuyucusu, PyInstaller, paket motor testi ve offscreen GUI acilis kontrolu. Yalniz sentetik demo dosyalari uretilip pakete eklenir. ZIP ve SHA-256 artifact olarak saklanir; kontrollerden sonra `v0.2.0-windows-rc.1` on surumu yayinlanir. Ayni etiket zaten varsa uzerine yazilmaz.

Is akisi main'e geldiginde otomatik baslar; Actions uzerinden elle de calistirilabilir. Windows uzerinde derleme ve gercek masaustu testi henuz yapilmadi. Yerel GitHub erisimi DNS hatasi verdigi icin uzak yayin sonucu dogrulanamadi. Bu belge yayin yapildigi anlamina gelmez.

Yayin sonrasi: Windows bilgisayarda ZIP'i tamamen cikar, SCA.exe'yi ac, demo_TR.dxf ile 18 kolon / 2 perde adayi / 31 kiris kontrolu yap. Gercek cizimlerin kopyalarini kullan; ciktiyi ayri dosyaya kaydet. Dis paylasim hazirliginin diger maddeleri bu acil release'ten ayri olarak acik kaliyor.
