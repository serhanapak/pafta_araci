# Terim sözlüğü — arayüz ve motor çevirileri

Çevirilerde her kritik terim yalnız buradaki karşılıkla kullanılır. Testler bunu denetler:
`testler/test_motor_dil.py` (motor: Türkçe kaynak → İngilizce) ve `testler/test_gui_dil.py`
(arayüz: İngilizce kaynak → Almanca). Kaynakta terim geçen her metnin çevirisinde sözlükteki
karşılık bulunmalı.
Kaynak sütunu terimin nereden alındığını gösterir. IATE'ye (iate.europa.eu) bu çalışmada
erişilemedi; karşılıklar DIN EN normları ve Almanca teknik literatürden alındı. Ana dili Almanca
olan bir mühendisin okuması yapılmadı.

| Türkçe | İngilizce | Almanca | Kaynak (Almanca) |
|---|---|---|---|
| kolon | column | Stütze | DIN EN 1992-1-1 / DIN EN 1998-1 (Stützen) |
| perde (betonarme) | structural wall | Wand (Stahlbetonwand) | DIN EN 1998-1 (Wände, duktile Wände); Wandscheibe: Bauforum Stahl B.2.8 |
| kiriş | beam | Balken | DIN EN 1992-1-1 (Balken) |
| aks | grid line | Achse | Bauzeichnungen: Achsraster/Rasterachse |
| aks balonu | grid bubble | Achssymbol | teknik çizim kullanımı |
| kalıp planı | formwork plan | Schalplan | DIN 1356 / Stahlbeton-Lehrbücher (Schalplan vs. Bewehrungsplan) |
| kat planı | floor plan | Grundriss | DIN 1356 |
| kesit | section | Querschnitt (Bauteil) / Schnitt (Zeichnung) | DIN EN 1992-1-1; DIN 1356 |
| detay | detail | Detail | DIN 1356 |
| donatı | reinforcement | Bewehrung | DIN EN 1992-1-1 |
| etriye | stirrup | Bügel | DIN EN 1992-1-1 |
| çiroz | cross-tie | Querhaken / Verbindungshaken | DIN 1045-1 (Haken) |
| nervür | rib | Rippe | DIN EN 1992-1-1 (Rippendecke) |
| hatıl | tie beam | Ringbalken | Mauerwerksbau (DIN EN 1996) |
| mesnet | support | Auflager | DIN EN 1992-1-1 |
| süneklik düzeyi yüksek | high ductility level | hohe Duktilität (DCH) | DIN EN 1998-1 (Duktilitätsklasse DCH) |
| ön tarama | prescreen | Vorprüfung | — |
| yönetmelik uygunluğu | code compliance | Normkonformität | — |
| katman | layer | Layer | CAD-Sprachgebrauch (AutoCAD deutsch: Layer) |
| ölçek | scale | Maßstab | DIN 1356 |
| birim | unit | Einheit | — |
| kalibrasyon | calibration | Kalibrierung | — |
| bölge | region | Bereich | — |
| pafta | sheet | Planblatt / Plan | DIN 1356 |
| ham CAD birimi | raw CAD units | CAD-Rohwerte (Zeichnungseinheiten) | — |
| aday | candidate | Kandidat | — |
| bulgu | finding | Befund | — |

Kaynaklar (erişim 2026-12-07):
- Bauforum Stahl, *B.2.8 Arbeitshilfe Scheiben im Geschossbau*: https://bauforumstahl.de/wp-content/uploads/2024/06/B.2.8_Arbeitshilfe_Scheiben_im_Geschossbau.pdf
- Dlubal RFEM 6, Stahlbeton-Handbuch (Schubwand): https://www.dlubal.com/de/downloads-und-infos/dokumente/online-handbuecher/rfem-6-gebaeudemodell/005744
- mb AEC, *mb-news 1|2025 Erdbeben* (DCL/DCM/DCH, Stützen/Wände): https://www.mbaec.de/fileadmin/documents/mb-news/2025/mb-news_01-25_Erdbeben.pdf
- DIN 1045-1 (Bügel, Haken): https://umwelt-online.de/recht/bau/din/1045_1k.htm
- Schalplan/Bewehrungsplan: https://greenox-group.de/bewehrungsplan/

## Katman adı sözlüğü (`pafta/katman.py` ESLESMELER)

Katman adı yalnız ipucudur; elemanın kolon/kiriş/perde olduğuna geometri kontrolleri karar verir.
Ad, aksanları atılmış ve büyük harfe çevrilmiş bütün bir parça olarak eşleşir (`PILAR_RECT` → PILAR).

| Rol | es | pt | it | de | fr |
|---|---|---|---|---|---|
| kolon | pilar, columna | pilar | pilastro | Stütze | poteau |
| kiriş | viga | viga | trave | Balken, Unterzug | poutre |
| perde | pantalla | — | setto | — | voile |
| aks | eje | eixo | asse | Achse | axe |

Kaynak: Almanca sütun yukarıdaki DIN EN kaynaklarıyla aynı. Diğer diller yapı mühendisliğindeki
yaygın kullanımdır; resmî norm metninden ayrıca doğrulanmadı. "pilar" İspanya'da kolonun olağan
adıdır (CYPECAD katmanı `PILAR_RECT`, E04–E10 paftalarında görüldü); "columna" Latin Amerika
kullanımıdır. "muro" (es) ve "Wand" (de) her türlü duvarı adlandırır; 128 pafta karşılaştırmasında
`MUROS`/`AR-MUROS` mimari duvardı, bu yüzden sözlükte yoklar (eski `WALL` davranışı değişmedi).
