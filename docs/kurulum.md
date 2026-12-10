# Kurulum ve çalıştırma

## Hazır paketler (v0.2.2-beta.1, ön sürüm)

[Yayın sayfasından](https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.2-beta.1) **Assets** altındaki paketi indirin:
Windows 10/11 x64 için `SCA-v0.2.2-beta.1-win-x64.zip`, Apple Silicon Mac için `SCA-v0.2.2-beta.1-macos-arm64.zip`.
GitHub'ın otomatik **Source code** arşivi derlenmiş programı içermez. Python veya .NET kurmanız gerekmez;
DWG okuyucusu ve kılavuzlar pakettedir. Kurulum, ilk deneme, bilinen sınırlamalar ve geri bildirim için
[test rehberine](beta_test_rehberi.md#türkçe) bakın.

Paketler kod imzalı değildir (Windows: Authenticode yok; macOS: yalnız ad-hoc imza, notarize değil). Sistem ilk
açılışta uyarır ya da engeller; sistem korumasını kapatmayın, önce `.sha256` dosyasıyla SHA-256 değerini doğrulayın.

İlk deneme: yayın sayfasındaki `demo_TR.dxf` → analiz. Beklenen: 18 kolon, 2 perde adayı, 31 kiriş.
IT/ES/SV demolarında deneysel EN 1998-1 profilini seçin. Gerçek paftaların kopyalarıyla çalışın.
Otomatik paket testleri, gerçek masaüstünde elle kullanım testinin yerini almaz.

## Kaynak koddan kurulum

Python 3.11 veya üstü gerekir; CI Python 3.14'ü ve Linux'ta ayrıca 3.11'i sınar.
Depoyu klonlayın veya kaynak ZIP'ini çıkarın. Komutları `pyproject.toml` dosyasının bulunduğu klasörde çalıştırın.

### Windows (PowerShell)

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[gui]"
.venv\Scripts\pafta-gui.exe
```

Python 3.12 kuruluysa ilk satırda `-3.12` kullanabilirsiniz. `activate` gerekmez;
PowerShell'in betik çalıştırma politikasını değiştirmeniz gerekmez.

### macOS ve Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[gui]'
.venv/bin/pafta-gui
```

Linux'ta `venv` yoksa dağıtımın `python3-venv` paketini kurun. Ubuntu paket CI'ında kullanılan Qt kitaplıkları:

```sh
sudo apt-get install libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
```

X11/Wayland düzeni ek sistem kitaplıkları gerektirebilir; eksik kitaplığı hata metninden belirleyin.
`QT_QPA_PLATFORM=offscreen` test içindir, normal kullanımda görünür pencereyi gizler.
Hazır paket Windows x64 ve macOS Apple Silicon içindir; Linux için kaynak kurulumu kullanın.

Marka ve işletim sistemi kimliği çalışmasının yeni (henüz yayımlanmamış) paketinde macOS giriş
noktası `Structural CAD Analyzer.app` olacaktır. Finder'dan açılan `.app` Dock/Finder kimliğini taşır;
Python yorumlayıcısından başlatmak aynı işletim sistemi paket kimliğini sağlamaz. Windows kullanıcı
kısayolları ve Linux uygulama menüsü kurulumu için [paket kimliği notuna](kimlik_ve_yardimci_surec_20261208.md) bakın.

## Kaynak kurulumunda DWG okuyucusu

DXF için ek okuyucu gerekmez. DWG okuyucusunu derlemek için [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0) gerekir.
Hedef platforma göre RID seçin:

| Hedef | RID |
|---|---|
| Windows 64 bit | `win-x64` |
| Linux x86-64 | `linux-x64` |
| Apple Silicon Mac | `osx-arm64` |
| Intel Mac | `osx-x64` |

Depo kökünde Windows örneği:

```sh
dotnet publish pafta/dwg_sidecar/PaftaDwgReader.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o pafta/dwg_sidecar/publish/win-x64
```

macOS/Linux için iki `win-x64` değerini kendi RID'inizle değiştirin. Her hedef ayrı derlenir.
Okuyucu `publish/<rid>/` altında otomatik bulunur. Self-contained sürüm kendi .NET çalışma zamanını taşır.
Yalnız DLL kullanırsanız uygun .NET 10 çalışma zamanı gerekir. `PAFTA_ACADSHARP_READER`, okuyucu ikili/EXE/DLL yolunu seçebilir.
SCA kendiliğinden yazılım indirmez veya okuyucuyu derlemez.

CLI örneği (sanal ortamın komutuyla):

```sh
pafta-temizle plan.dwg sonuc.dxf --dwg-okuyucu acadsharp --birim cm --tek-plan
```

`--tek-plan` yalnız dosya gerçekten tek kat planıysa kullanılır; karma paftada bölge seçin.
Dönüşüm desteklenmiyorsa kaynak kopyasını CAD programında ayrı DXF olarak kaydetmek alternatif olabilir.
Okuyucunun ayrıntıları: [DWG README](../pafta/dwg_sidecar/README.md).

## Test ve hata bildirimi

Sanal ortamın Python'u ile:

```sh
python -m pip install -e '.[gui,dev]'
python -m pytest -p no:cacheprovider -q
```

Windows'ta `.venv\Scripts\python`, macOS/Linux'ta `.venv/bin/python` kullanın.
Gerçek pafta testleri (`-m gercek`) depoda ve release'te bulunmayan özel yerel veriyi ister.
Arayüz açılmıyorsa adımı, işletim sistemi/mimarisini ve tam hata metnini bildirin.
Arayüz açılıyorsa **Yardım → Hata günlüğü klasörünü aç** komutunu kullanın.
Çizim yolu/adı, müşteri bilgisi ve gerçek pafta görüntülerini herkese açık hata bildirimine koymayın.

## Kaldırma

Windows portable sürümünde uygulamayı kapatıp çıkardığınız SCA klasörünü silin. İsteğe bağlı
kurduğunuz Structural CAD Analyzer masaüstü/Başlat menüsü kısayollarını da kaldırın.
macOS'ta uygulamayı kapatıp `.app` paketini silin ve isterseniz Dock sabitlemesini kaldırın.
Linux kullanıcı entegrasyonunda `$XDG_DATA_HOME/applications/sca.desktop` ve
`$XDG_DATA_HOME/icons/hicolor/256x256/apps/sca.png` dosyalarını kaldırın; değişken tanımlı değilse
kök `~/.local/share` olur. Kaynak kurulumunun proje sanal ortamı ayrıca kaldırılabilir.
Ortak sistem Python/.NET veya CAD kurulumunuzu kaldırmanız gerekmez.

Ayar, günlük ve inceleme kararlarını silmek isteğe bağlıdır. Önce uygulamanın gösterdiği günlük/veri
klasörünü kontrol edin; çizim klasörlerini silmeyin. Uygulama paketini kaldırmak kaynak paftaları
silmenizi gerektirmez.

Yayın öncesi Windows inceleme prosedürü: [ikinci bağımsız test](windows_ikinci_bagimsiz_test.md).
