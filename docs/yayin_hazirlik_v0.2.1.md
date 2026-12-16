# v0.2.1 yayın hazırlığı

Durum: doğrulama büyük ölçüde tamamlandı; Windows üretim derlemesi, imza/notarizasyon ve kullanıcı onayı beklediği için henüz yayınlanabilir değil. Commit, push ve release yapılmadı.

## Yayın kapsamına uygun, mevcut kanıtı bulunan değişiklikler

- Logo, uygulama kimliği, simge ve paket metadata'sı: dosya testleri mevcut; yerel paket testi ve platforma özgü doğrulama bekliyor.
- DWG Reader JSON şekil doğrulaması ve geçici çıktı temizliği: bozuk JSON senaryoları regresyon testleriyle kapsanıyor.
- Kaynak dosyaya aynı fiziksel dosyaya giden farklı yol üzerinden yazmayı reddetme: odaklı güvenlik testleri mevcut.
- INSERT kaynak zinciri arama azaltımı: 20.000 sabit tohumlu sentetik karşılaştırma eşit; G02 ölçümünde kaynak SHA ve normalize edilmiş rapor SHA aynı. Toplam süre farkı için genel hız iddiası yok.
- Paketlenmiş yardımcı süreç ve veri gizliliği kontrolleri: kaynak testleri var; Windows yerel paket doğrulaması bekliyor.

## Deneysel veya yayın öncesi ek kanıt isteyen değişiklikler

- `pafta/bolge.py`, `pafta/kiris.py` ve `pafta/profil.py` INSERT içi metin/öznitelik kopyalarını yalnızca etiket arama görünümüne ekliyor; fiziksel kaynak envanteri kaynak modelspace'ten okunuyor. Yeni INSERT regresyonları kaynak DWG/DXF SHA'sı ve kaynak entity veritabanının değişmediğini, etiket/handle/zincir bağını, tekil eşleşme şartını ve tek fiziksel kiriş sayımını doğruluyor.
- `pafta/perde_etiket.py` çizgi yönü değişikliğinin 32 sentetik yön/döndürme/öteleme varyantında aynı katman önerisini verdiği, üç ölçü/katman kanıtı bozulma durumunda öneri üretmediği test edildi.
- Tam v23→v24 128-pafta karşılaştırmasında otomatik durma/tamamlanma, dikey sınıf imzaları, kolon/perde/kiriş sayıları, eksen, katman ve bulgu özetlerinde **0 fark**. Kaynak SHA farkı 0. Gerçek metamorfik testler **4 geçti**; dikey imza ve geri dönüştürülmüş merkezler, kiriş imzaları/sayıları ve etiketli kirişler değişmeden kaldı. Bu kanıtlar ölçülen kapsamı destekler; doğruluk yüzdesi iddiası değildir.
- Geometriyi etkileyebilecek bu değişiklikler için ölçülen 128 pafta farkı yok; bu sürüme yeni motor davranışı eklenmedi.

PyInstaller tarifesi bütün `pafta/` kaynaklarını paketlediği için bu deneysel motor değişiklikleri mevcut çalışma ağacından üretilecek pakete de girer. İstenen logo, kimlik, Reader düzeltmesi ve INSERT optimizasyonu tarifede bulunuyor; fakat deneysel motor değişiklikleri ayrıştırılmadan 0.2.1 için yayın engeli sürer.

## Paket ve gizlilik

- PyInstaller yalnızca kullanıcı arayüzü varlıkları, kılavuzlar, lisans metinleri, bağımlılık runtime metadata'sı ve varsa platforma özel DWG Reader dosyalarını ekler.
- Windows iş akışı demo DXF'lerini sentetik kaynaktan üretir; `dogrulama/`, `test_verileri/`, DWG/DXF kaynakları ve test raporları paket girdisi değildir.
- `direct_url.json`, `RECORD`, `INSTALLER` ve `REQUESTED` dist-info kayıtları paket filtresiyle dışarıda bırakılır.
- macOS ARM64 PyInstaller paketi yerelde üretildi. Paket içi sentetik motor duman testi ve marka/kimlik testi geçti; bundle kimliği, simge ve sürüm 0.2.1 doğrulandı. Finder `open -a` ile başlatma başarılı oldu ve uygulama süreci kontrol anında çalışıyordu.
- Paketin içindeki app-local .NET DWG Reader ile 12 LINE içeren sentetik DWG dönüştürüldü (`converted_with_warnings`); kaynak DWG SHA'sı değişmedi. Bu sentetik okuyucu testi özel paftalarda dönüşüm kalitesini kanıtlamaz.
- Ek olarak yerel özel kümedeki anonim P004 DWG, paketin içindeki okuyucuyla gerçek dönüşümden geçirildi: `converted_with_warnings`, modelspace'te 332 entity, 18 uyarı, 0 kritik modelspace geometri kaybı; kaynak SHA'sı değişmedi. Kaynak dosya yolu ve SHA bu rapora yazılmadı.
- Oluşturulan `.app` içinde özel pafta, DWG/DXF, `dogrulama/`, `test_verileri/` veya rapor dosyası bulunmadı. Sentetik DWG test girdisi yalnızca `/tmp` altında tutuldu; DWG Reader pakete dahil.
- İlk paket içi kimlik denemesi stale editable-install metadata'sının 0.2.0 göstermesini yakaladı. Spec artık sürümü build metadata'sına yazıyor; yeniden oluşturulan pakette 0.2.1 doğrulandı.
- Bu yerel macOS içerik kontrolü Windows ZIP'inin veya imzalı/notarize edilmiş son arşivin yerini tutmaz.

## Bu oturumdaki doğrulama

- Tam regresyon (sandbox): **1666 geçti, 1 başarısız, 4 deselected (42,53 s)**. Tek hata `test_donanim.py::test_live_probe_on_this_system`: `sysctl -n hw.memsize` sandbox içinde “Operation not permitted” verdi ve toplam bellek `None` kaldı. Aynı test sandbox dışında **1 geçti (0,04 s)**. Test değiştirilmedi, gevşetilmedi veya gizlenmedi.
- Geometri/INSERT odak grubu: **184 geçti (1,06 s)**. Kaynak yazma güvenliği, gizlilik ve paket gizliliği alt grubu: **47 geçti (2,62 s)**. Önceki DWG Reader/kaynak zinciri/kimlik odak grubu: **94 geçti (4,70 s)**.
- Tam regresyon sandbox içinde `sysctl` engeli yüzünden **1666 geçti, 1 başarısız, 4 deselected (42,53 s)** verdi. Aynı tam test sandbox dışında **1667 geçti, 4 deselected (40,93 s)**; başarısız test/koşul değiştirilmedi.
- Gerçek pafta metamorfik regresyonu: **4 geçti, 1667 deselected (312,75 s)**. 128 pafta v23→v24: 128 satır/127 benzersiz kod (manifestte yinelenen anonim kod farklı iki kaynak dosyayı gösteriyor), 0 geometrik özet farkı, 0 analiz hatası, 0 kaynak SHA farkı. Süre toplamı 1178,9 s → 1153,6 s; bu tek koşu farkı performans iddiası olarak kullanılmıyor. Ham karşılaştırma özel dizinde ve Git dışı.
- macOS ARM64 PyInstaller derlemesi başarılı; paket motor testi `kolon=12`, kimlik testi ve gerçek dönüşüm hattında kullanılan sentetik DWG testi başarılı. Bundle ad-hoc imzalı (`TeamIdentifier` yok); Developer ID imzası ve Apple notarizasyonu yok. `spctl` sonucu sistem güvenlik politikası kapalıyken alındı, notarizasyon kanıtı değildir.
- Windows build/CI YAML sözdizimi ve adımlar gözden geçirildi. Windows runner'da gerçek EXE/ZIP build veya workflow koşusu yapılmadı; bu Mac'te PyInstaller çapraz derleme yapamaz. Workflow tetiklenmedi. Release işi `workflow_dispatch` ve açık `publish_release=true` koşuluyla kapılı.
- Kaynak/gizlilik son taraması: yayın kaynaklarında kullanıcı dizini/e-posta kalıbı **0 eşleşme**; `dogrulama/`, `test_verileri/` ve v24 raporu Git dışı. Paket dosya taramasında özel pafta veya test raporu yok.
- Bağımlılık envanterindeki 18 Python paketinin sürümü 8 Aralık OSV taramasından değişmemiş. Bu oturumda yeni çevrimiçi CVE taraması yapılmadı; `pip-audit` kurulu değil ve ağ erişimli `pip-audit`/Windows çözülmüş paket taraması hâlâ eksik. Bu belge güvenlik garantisi değildir.
- G02 INSERT kaynak zinciri mikro-optimizasyonu için 20.000 deterministik eşlemede sonuç eşitliği ve G02 rapor/kaynak SHA eşitliği mevcut. Perde bellek aday optimizasyonu anlamlı kazanç göstermediği için geri alındı; sayısal ölçüm `docs/gece_calisma_raporu.md` içinde.

## Kalan engeller

- CI/Windows ortamında tam regresyon koşusu henüz alınmadı. Sandbox'taki canlı donanım probe'u beklenen şekilde yetkisiz; sandbox dışındaki tam test geçti.
- Windows x64 EXE/ZIP ve DWG Reader gerçek Windows runner'da üretilip çalıştırılmadı; Windows ikinci bağımsız saha testi yok.
- macOS uygulaması açılıp çalıştı ve imza durumu incelendi; yalnızca ad-hoc imza var. **Apple Developer ID imzası ve notarizasyon tamamlanmadı.**
- **SignPath başvurusu/entegrasyonu ve imzalı Windows artefaktı tamamlanmadı.** Windows indirmesi imzalı diye sunulamaz.
- Paketleme CI'sı çalıştırılmadı; release iş akışı sadece yerel YAML/koşul denetiminden geçti.
- Ağ erişimli `pip-audit`, Windows hedef bağımlılık envanteri taraması ve önceki uzaktaki Git ref/geçmiş gizlilik konusunun güncel doğrulaması yapılmadı.
- Son yayın arşivi oluşturulmadı veya üçüncü taraf makinede açılıp doğrulanmadı.
