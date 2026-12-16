# Windows'ta hızlı kurulum ve test (gerçek bilgisayar)

Hazır Windows x64 test paketi [Releases'ta yayımlandı](https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.0-windows-rc.1).
**Assets → SCA-win-x64.zip** indirin (91,5 MiB), tamamını çıkarın ve `SCA/SCA.exe` açın.
`_internal` klasörü EXE'nin yanında kalmalı. Bu paket için Python veya .NET kurulumu gerekmez.
Source code ZIP'i EXE içermez. Aşağıdaki kaynak kurulumu geliştirme/test içindir.
Diğer platformlar ve okuyucu seçenekleri: [kurulum](kurulum.md).

## 1. Kurulum
1. **Python 3.12** kur: https://www.python.org/downloads/windows/ → "Windows installer (64-bit)".
   Kurulumun ilk ekranında **"Add python.exe to PATH"** kutusunu işaretle.
2. GitHub'da projeyi aç → yeşil **Code** düğmesi → **Download ZIP**. ZIP'i `C:\sca` klasörüne çıkar
   (yolda Türkçe karakter ve boşluk olmasın; `C:\sca\pafta-araci-main\` gibi olacak).
3. Klasörde boş bir yere **Shift + sağ tık → "PowerShell penceresini burada aç"** (ya da "Terminalde aç").
4. Sırayla yaz:
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install --upgrade pip
   .venv\Scripts\python -m pip install -e ".[gui,dev]"
   ```
   PowerShell "betik çalıştırma devre dışı" derse `activate` kullanma; yukarıdaki gibi `.venv\Scripts\python` yaz.

## 2. Çalıştırma
- Arayüz: `.venv\Scripts\pafta-gui`
- Demo pafta ile dene: arayüzde **Dosya → Aç** → `ornek_pafta\demo\` içinde önce `uret.py` gerekir:
  `.venv\Scripts\python ornek_pafta\demo\uret.py` (demo DXF'leri üretir), sonra `demo_TR.dxf`'i aç → **Analiz**.
  Beklenen: 18 kolon, 2 perde adayı, 31 kiriş.

## 3. Test (Windows testi için asıl istenen)
```
.venv\Scripts\python -m pytest -q
```
Son satırı (ör. `1534 passed ...`) ve varsa `FAILED` satırlarını gönder.

## 4. DWG açmak (isteğe bağlı)
DXF dosyaları doğrudan açılır. Hazır pakette DWG okuyucusu dahildir.
Kaynak kurulumunda okuyucuyu derlemek için .NET 10 SDK gerekir: https://dotnet.microsoft.com/download/dotnet/10.0
→ "SDK x64". Sonra proje klasöründe:
```
dotnet publish pafta\dwg_sidecar\PaftaDwgReader.csproj -c Release -r win-x64 --self-contained false -o pafta\dwg_sidecar\publish\win-x64
```
DWG yerine AutoCAD'de **Farklı Kaydet → DXF** ile kaydetmek de olur (en kolayı).

## 5. Açılmazsa bana NEYİ gönder
1. Hangi adımda takıldı (1.4'teki hangi satır, 2, 3)?
2. PowerShell'deki **kırmızı hata metninin tamamı** (ekran resmi ya da kopyala-yapıştır; özellikle son 20 satır).
3. Şu iki komutun çıktısı:
   ```
   py -0p
   .venv\Scripts\python -c "import sys,platform;print(sys.version,platform.platform())"
   ```
4. Arayüz açılıp kapanıyorsa: `%LOCALAPPDATA%` içinde programın klasöründeki `gunluk` alt klasörü (Gezgin adres çubuğuna `%LOCALAPPDATA%` yaz)
   hata günlüğü dosyası; yoksa `.venv\Scripts\python -X faulthandler -m gui.app` komutunun çıktısı.
5. Windows sürümü (Ayarlar → Sistem → Hakkında) ve bilgisayar 64 bit mi.
Not: gönderdiğin hata metninde gerçek bir pafta adı/yolu varsa onu sil.
