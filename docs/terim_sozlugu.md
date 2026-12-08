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

| Rol | es | pt | it | de | fr | sv |
|---|---|---|---|---|---|---|
| kolon | pilar, columna | pilar | pilastro | Stütze | poteau | pelare |
| kiriş | viga | viga | trave | Balken, Unterzug | poutre | balk |
| perde | pantalla; muro + HA (yalnız EN profili) | — | setto | — | voile | betongvägg (yalnız EN profili) |
| aks | eje | eixo | asse | Achse | axe | axel, axlar, axelsystem |

İsveççe sütun gerçek bir İsveç paftasında doğrulanmadı (yalnız demo planı); 128 paftanın 7205 katman adında
`AXEL/AXLAR` geçmiyor (etki 0). "vägg" her duvardır, sözlükte yok.

Kaynak: Almanca sütun yukarıdaki DIN EN kaynaklarıyla aynı. Diğer diller yapı mühendisliğindeki
yaygın kullanımdır; resmî norm metninden ayrıca doğrulanmadı. "pilar" İspanya'da kolonun olağan
adıdır (CYPECAD katmanı `PILAR_RECT`, E04–E10 paftalarında görüldü); "columna" Latin Amerika
kullanımıdır. "muro" (es) ve "Wand" (de) her türlü duvarı adlandırır; 128 pafta karşılaştırmasında
`MUROS`/`AR-MUROS` mimari duvardı, bu yüzden sözlükte yoklar (eski `WALL` davranışı değişmedi).

## Çok dilli yapı terimleri: resmî metinden doğrulandı (2026-12-07)

Her terim aşağıdaki kaynağın metninde aranıp bulundu (sözcük tam metinde geçiyor; ezberden değil).
"—" = o kaynakta aranıp bulunamadı. "(d)" = bu turda metinden doğrulanmadı (yaygın kullanım).

| Türkçe (TBDY 2018) | İngilizce (EN 1998-1) | Almanca (DIN EN 1992-1-1) | İspanyolca (Código Estructural) | İtalyanca (NTC 2018 Circolare) | Fransızca (EC8 ders, ULiège) |
|---|---|---|---|---|---|
| kolon | column | Stütze | pilar | pilastro | poteau |
| kiriş | beam | Balken | viga | trave | poutre |
| perde (betonarme yapı duvarı) | (ductile) wall | Wand | muro (portante) | parete | voile (mur ductile) |
| döşeme | slab | Platte | forjado / losa | solaio | dalle / plancher |
| etriye | hoop / stirrup | Bügel | cerco / estribo | staffa | cadre / étrier |
| donatı | reinforcement | Bewehrung | armadura | armatura | armature |
| kalıp | formwork (d) | Schalung (d) | encofrado | — | — |
| yatay yük taşıyıcı sistem | lateral load resisting system (d) | Aussteifung (d) | — | — | contreventement |

Kaynaklar ve bulunan alıntılar:
- **İspanyolca:** Real Decreto 470/2021, Código Estructural, BOE-A-2021-13681, https://www.boe.es/eli/es/rd/2021/06/29/470/dof/spa
  (tam metin indirildi, aranarak doğrulandı). Alıntılar: "para pilares, forjados y vigas se utilizará un
  hormigón de consistencia fluida"; "Pilares y muros portantes de edificación"; "armadura (incluyendo cercos
  y estribos)"; "Losa superior de los forjados"; "65.4 Control de los encofrados y moldes". Not: bu
  metinde "soporte" kolon anlamında geçmiyor (kayıt ortamı anlamında).
- **İtalyanca:** Circolare n. 7/2019 (NTC 2018 uygulama genelgesi), Bölüm 4, https://www.studiopetrillo.com/files/ntc2018/circolare-ntc2018-cap4.pdf
  Alıntılar: "la ridistribuzione dei momenti nei pilastri e nei nodi consentendola nelle travi continue";
  "le frecce di travi e solai"; "utilizzando staffe chiuse". "pareti" bu bölümde bölme duvarı için de
  geçiyor ("pareti divisorie in muratura"): katman adı ipucu olarak tek başına perde demek değildir.
  "setti" yığma yapı bağlamında geçiyor. Kalıp (cassaforma) bu bölümde bulunamadı.
- **Fransızca:** A. Plumier, *Chapitre 10 Bâtiments en béton armé* (EC8), Université de Liège,
  https://orbi.uliege.be/bitstream/2268/61649/7/Chapitre%2010%20B%c3%a2timents%20en%20b%c3%a9ton%20arm%c3%a9-2010.pdf
  Alıntılar: "cisaillement alterné de poutres ou poteaux"; "les voiles ou murs ductiles"; "en cadres fermés";
  "par des étriers trop espacés"; "Planchers dalles"; "structure de contreventement en béton armé".
  Kalıp (coffrage) bu metinde bulunamadı.
- **Almanca:** Institut für Stahlbetonbewehrung, Arbeitsblatt 8 (2013-04), DIN EN 1992-1-1:2011-01 + NA'ya
  göre "Balken, Platten, Stützen und Wände" (https://de.scribd.com/document/472194335/AB8EC); diğerleri
  yukarıdaki ilk tablo ve kaynakları.
- **İsveççe (2026-12-07):** Chalmers yüksek lisans tezi (beton ve hibrit taşıyıcı sistem karşılaştırması),
  https://odr.chalmers.se/bitstreams/f4a531f0-f42d-47f9-b2d2-5bd4f304e616/download (indirildi, aranarak doğrulandı).
  Alıntılar: "Stommen är byggnadens skelett och består av balkar, bjälklag, pelare och bärande väggar";
  "ett hybridsystem med pelare, balkar och bjälklag i limträ, som kompletteras med två stabiliserande
  betongschakt". Böylece pelare (kolon), vägg (perde/duvar), balk (kiriş), bjälklag (döşeme) doğrulandı.
  Boverket ve LTH PDF'leri otomatik indirmeyi engelledi (PDF yerine HTML döndü). "vägg" mimari duvarı da
  adlandırır; katman sözlüğüne eklenirse MURO gibi 128 pafta ölçümüyle karar verilmeli.
- **İtalyanca, NTC 2018 kararnamesi (2026-12-07):** D.M. 17 gennaio 2018, https://ance.it/wp-content/uploads/archive/31620-Decreto%2017%20gennaio%202018_NTC.pdf
  (indirildi, aranarak doğrulandı). Başlıklar: "4.1.2.3.9 Indicazioni specifiche relative a pilastri e pareti";
  "4.1.6.1 ELEMENTI MONODIMENSIONALI: TRAVI E PILASTRI"; "7.4.4.5 PARETI". Metin içinde: "membrature verticali,
  tra i quali pilastri o setti". Motor çevirisinde perde = "parete" (NTC'nin deprem bölümü başlığı).
- **Fransızca, EC8 perde tanımı:** yukarıdaki ULiège Bölüm 10 metninde: "les voiles ou murs ductiles, qui sont
  des éléments de structure généralement verticaux ... avec un rapport longueur / épaisseur lw/bw supérieur à 4".
  Motor çevirisinde perde = "voile", kiriş = "poutre", kolon = "poteau".
- **Portekizce:** resmî metne erişilemedi; katman sözlüğündeki "pilar/viga/eixo" doğrulanmamış.

Sonuç: katman sözlüğündeki (yukarıda) es/it/fr kolon, kiriş ve aks karşılıkları resmî ya da akademik
metinle uyuşuyor. "pantalla" (es) bu metinde perde anlamında geçmiyor (koruyucu perde anlamında); CYPE
katman adı olarak tutuldu, ama ipucu değeri düşük. "MURO"/"PARETE" katman sözlüğüne bilerek eklenmedi:
iki dilde de mimari duvarı da adlandırıyor.
