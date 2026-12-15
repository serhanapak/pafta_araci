# SHA-256 doğrulaması / SHA-256 verification

[Türkçe](#türkçe) · [English](#english)

## Türkçe

Yayın sayfasında her paketin yanında `SHA256SUMS.txt` bulunur. Her satır
`<64 karakterlik SHA-256>  <dosya adı>` biçimindedir. İndirdiğiniz dosyanın değeri
listedekiyle aynı değilse dosyayı **çalıştırmayın** ve koordinatöre bildirin.

**Windows (PowerShell):**

```powershell
cd $env:USERPROFILE\Downloads
Get-FileHash .\SCA-v0.2.2-beta.3-win-x64-setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

`Hash` sütunundaki değer `SHA256SUMS.txt` içindeki değerle aynı olmalıdır (büyük/küçük harf önemli değildir).

**macOS / Linux (Terminal):**

```sh
cd ~/Downloads
shasum -a 256 -c SHA256SUMS.txt --ignore-missing
```

Her dosya için `OK` görmelisiniz. `FAILED` görürseniz dosyayı açmayın.

**Python ile (her sistem, depodan):** `python paketleme/sha256_dogrula.py dogrula SHA256SUMS.txt`
(çıkış kodu 0 = hepsi eşleşti, 1 = eşleşmeyen ya da eksik dosya).

SHA-256 dosyanın indirme sırasında bozulmadığını ve yayın sayfasındakiyle aynı olduğunu gösterir.
Yayın sayfasının kendisinin doğru olduğunu kanıtlamaz; dosyayı yalnız bildirilen adresten indirin.
Program kod imzalı değildir (Windows SmartScreen ve macOS Gatekeeper uyarı gösterebilir).

## English

Each release page carries a `SHA256SUMS.txt` next to the packages. Each line is
`<64-character SHA-256>  <file name>`. If the value of the file you downloaded is not the
one in the list, **do not run it** and tell the coordinator.

**Windows (PowerShell):**

```powershell
cd $env:USERPROFILE\Downloads
Get-FileHash .\SCA-v0.2.2-beta.3-win-x64-setup.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

The `Hash` value must equal the value in `SHA256SUMS.txt` (case does not matter).

**macOS / Linux (Terminal):**

```sh
cd ~/Downloads
shasum -a 256 -c SHA256SUMS.txt --ignore-missing
```

You should see `OK` for each file. If you see `FAILED`, do not open the file.

**With Python (any system, from the repository):** `python paketleme/sha256_dogrula.py dogrula SHA256SUMS.txt`
(exit code 0 = all match, 1 = a mismatch or missing file).

SHA-256 shows that the file was not damaged in transit and is the one listed on the release page.
It does not prove that the release page itself is genuine; download only from the announced address.
The program is not code-signed (Windows SmartScreen and macOS Gatekeeper may warn).
