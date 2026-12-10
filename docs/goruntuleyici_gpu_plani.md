# Görüntüleyici performansı ve GPU değerlendirmesi

Mevcut CadView, QGraphicsView'in QWidget tabanlı raster viewport'unu kullanır. GPU modelinin
bilgisayar bilgilerinde görünmesi, çizimin GPU'da işlendiğini göstermez. Mevcut LOD ve görünür
alan elemesi korunur. Bu tur yüksek performans düğmesi veya yeni render backend eklenmedi.

Qt, `setViewport(QOpenGLWidget())` yolunu destekler; OpenGL viewport için FullViewportUpdate
önerir ve bazı proxy widget/stil kombinasyonlarında sınırlamalar bildirir. Bu yüzden bir ayarı
açmak tek başına hız kazancı kanıtı değildir. Kaynak: [Qt QGraphicsView](https://doc.qt.io/qt-6/qgraphicsview.html).

Apple'ın desteklediği eGPU düzeni Intel işlemcili ve Thunderbolt 3 bağlantılı Mac gerektirir.
Bu Apple Silicon ARM64 Mac için harici GPU çözümü önerilmiyor.
Kaynak: [Apple eGPU desteği](https://support.apple.com/en-us/102363).

## Ölçülebilir deney planı

1. Normal masaüstünde aynı ekran çözünürlüğü/DPI, pencere boyutu ve pafta bölgesiyle raster
   temel ölçüm al. Soğuk açılışı ayrı tut. Aynı pan/zoom dizisini ısınma sonrası beş kez tekrarla.
2. `SCA_PERF_LOG` ile paint sürelerini; ayrıca etkileşim gecikmesi, p50/p95 kare süresi,
   tepe RSS ve çizgi/yazı görünümünü kaydet. Motor analiz süresini render süresiyle karıştırma.
3. Ayrı deney dalında OpenGL viewport + uygun güncelleme modu dene. Aynı diziyi ABBA sırayla
   ölç. Raster/GPU görünümünü canlı oturumda karşılaştır; ince çizgi, metin, seçim ve katman görünürlüğü farklarını yazılı kaydet. Ekran görüntüsü veya kayıt alma.
4. Entegre/ayrık GPU'lu Windows makinelerinde sürücü ve aktif adaptörü kaydet; kullanıcıya
   genel bir güç ayarı dayatma. Harici GPU testini ancak gerçekten bağlı donanımda yap.
5. Önceden kabul ölçütü: p95 etkileşim süresinde en az %15 tekrarlanabilir iyileşme, görsel kayıp
   ve kararlılık gerilemesi yok. Bu eşik bir test hedefidir, ölçülmüş kazanç değildir.
6. Başarısız OpenGL başlatmada raster'a geri dönüş gerekir. Qt/driver platform matrisi geçmeden
   varsayılanı değiştirme veya kullanıcıya işlevsiz bir performans seçeneği sunma.

Bu oturumda grafik oturumu erişimi yok; gerçek GPU kazancı ölçülmedi. Motor, birim veya tolerans
politikasını değiştirmek bu deneyin parçası değildir.
