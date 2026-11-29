# Deney 5 — Ölçeklendirilmiş Korpus ve Yöntem Karşılaştırması (Sonuçlar)

**Ön kayıt:** `docs/deney5-on-kayit.md` (commit `298898c`, veri üretilmeden önce)
**Korpus:** `tests/deney5/korpus-700.tsv` (700 olay, 7 sınıf, 140 tohum × 5)
**Bölme:** `tests/deney5/bolme.json` (grup bazlı 70/15/15)
**Ham sonuçlar:** `tests/deney5/sonuclar.json`, `tests/deney5/ml-sonuclar.json`
**Üretim betikleri:** `scripts/deney5_metrik.py`, `scripts/deney5_ml.py`
**Şekiller:** Şekil 8–11 (`analysis/`), değerler yukarıdaki JSON dosyalarından okunur

Bu belgedeki her sayı adı geçen JSON dosyalarından gelir. Hiçbiri metne elle
yazılmamıştır; betikler yeniden çalıştırıldığında aynı sayılar üretilir
(bootstrap tohumu 42, 10.000 yeniden örnekleme).

> **Düzeltme kaydı (29 Kasım 2026).** Önceki sürümde §1, §6.1 ve §10'da
> temel çizginin bu korpustaki doğruluğu **%51,3** ve modelle farkı
> **35,1 puan** yazılmıştı. %51,3, temel çizginin **595 öğelik
> eğitim + doğrulama** bölmesindeki değeridir (305/595); dil modelinin
> %86,4'ü ise **699 olay** üzerindedir. İki farklı küme karşılaştırılmıştı ve
> değer betikte (`deney5_metrik.py`) elle yazılmıştı. Ön çalışmadaki
> karşılaştırma aynı 200 olay üzerinde olduğu için doğru karşılığı **aynı
> 699 olaydır**: temel çizgi **%51,9 (363/699)**, fark **34,5 puan**. Betik
> artık değeri korpustan hesaplıyor; `sonuclar.json` yeniden üretildi ve
> yalnızca `deney2_karsilastirma` anahtarı değişti. Şekil 8 yeniden çizildi.
> 595 öğelik yöntem karşılaştırmasındaki %51,3 (§5) doğrudur ve değişmedi.

> **Bu deney neyi ölçmez.** Korpus sentetiktir. İşletmenin gerçek mesaj
> trafiğini temsil ettiği iddia edilmemektedir (ön kayıt §1.1, §9). Buradaki
> doğruluk, gerçek kullanımda beklenen doğruluğun tahmini değildir; farklı
> yöntemlerin **aynı korpus üzerinde** karşılaştırılmasıdır.

---

## 1. Özet

| Bulgu | Değer |
|---|---|
| Dil modeli, 700 olayın tamamında (699 sınıflanan) | **%86,4** doğruluk, Macro F1 **0,861** |
| Aynı 595 öğede (eğitim + doğrulama): dil modeli | %86,7 doğruluk, Macro F1 0,864 |
| Aynı 595 öğede: en iyi klasik yöntem (TF-IDF karakter + LinearSVC) | %58,7 doğruluk, Macro F1 0,584 |
| Aynı 595 öğede: kural tabanlı temel çizgi | %51,3 doğruluk, Macro F1 0,546 |
| Güven aralıkları (595 öğe) | **Örtüşmüyor** → H1 doğrulandı |
| Ön çalışma (dondurulmuş 200) ile fark — her iki tarafta da aynı olaylar | 97,5 → 86,4 (model), 74,0 → 51,9 (temel çizgi; aynı 699 olay) |

**Dört hipotezden biri doğrulandı, ikisi yanlışlandı; H4 yalnızca temel çizgi
ayağında tuttu, iki aileyi birlikte kapsayan biçimiyle tutmadı** (29 Kas
netleştirmesi: önceki ifade "üçü yanlışlandı" §6 tablosundaki "Kısmen" ile
çelişiyordu). Ön kaydın amacı buydu:
beklentinin tersine çıkan sonuçların da yazılması. Ayrıntı §6'da.

Kurulan cümle (ön kayıt §8, birinci satır):

> Dil modeli katmanı, karşılaştırılabilir eğitim bütçesinde de klasik
> yöntemleri geçmektedir.

---

## 2. Yürütme

Korpus WF-03 üzerinden canlı işletildi (Claude Haiku 5.5, istem v1 — tezdeki
üretim istemiyle aynı). 700 mesajın 699'u sınıflandı.

**Teknik hata: 1 olay (%0,14)** — `D5K-413-4` ("gecen donmki tariftn
yenilesem"). Üç deneme sonunda boş yanıt döndü ve `insan_incelemesi` bayrağıyla
personele düştü. Üretim davranışı doğrudur: model yanıt üretemediğinde olay
sessizce kaybolmuyor, insana gidiyor. Metriklerden çıkarıldı; pay 699'dur.

Bu olay mühürlü test bölmesine düştüğü için **test bölmesi 105 değil 104
olaydır.**

---

## 3. Genel başarım

| Küme | n | Doğru | Doğruluk | %95 GA | Macro F1 | %95 GA |
|---|---|---|---|---|---|---|
| Tamamı | 699 | 604 | **%86,4** | 83,8 – 88,8 | **0,861** | 0,835 – 0,886 |
| Eğitim+doğrulama | 595 | 516 | %86,7 | — | 0,864 | 0,835 – 0,890 |
| **Mühürlü test** | 104 | 88 | **%84,6** | 77,9 – 91,3 | 0,843 | 0,764 – 0,906 |

Mühürlü bölme bir kez açıldı ve bir kez raporlandı. Değeri eğitim+doğrulama
bölmesinin 2,1 puan altındadır; bu fark mühürlü bölmenin güven aralığının
(±6,7 puan) çok içindedir, yani bölmeler arası seçim yanlılığına işaret eden
bir bulgu yoktur.

Ön kayıt §7.4 uyarınca mühürlü bölmeden **sınıf bazlı** hiçbir iddia
kurulmamıştır: sınıf başına 15 olayda tek bir hata recall'u 6,7 puan oynatır.

---

## 4. Sınıf bazlı metrikler

Ön kayıt §7.4: sınıf bazlı değerler eğitim+doğrulama bölmesinden (n = 595,
sınıf başına 85) hesaplanır.

| Sınıf | Kesinlik | Duyarlılık | F1 | Destek |
|---|---|---|---|---|
| randevu_talebi | 0,934 | 0,835 | 0,882 | 85 |
| randevu_iptal | 0,965 | 0,965 | **0,965** | 85 |
| uyelik_sorgu | 0,904 | **0,553** | **0,686** | 85 |
| fiyat_sorgu | 0,833 | 0,941 | 0,884 | 85 |
| program_bilgi | 0,828 | 0,906 | 0,865 | 85 |
| odeme | **1,000** | 0,918 | 0,957 | 85 |
| diger | **0,704** | 0,953 | 0,810 | 85 |

### 4.1 `uyelik_sorgu` — tek gerçek zayıflık

Duyarlılık %55,3. Sistem üyelik sorularının neredeyse yarısını kaçırıyor.
700 olaylık matriste 100 `uyelik_sorgu` olayının gittiği yer:

- 56 doğru
- **26 → `diger`**
- **15 → `fiyat_sorgu`**
- 2 → `program_bilgi`, 1 → `randevu_iptal`

İki karışmanın niteliği farklıdır. `fiyat_sorgu`'ya kayma anlamlıdır: Türkçede
"üyelik ne kadar" hem üyelik hem fiyat sorusudur ve sınıf tanımları bu noktada
gerçekten bitişiktir — bu, sınıf şemasının kusurudur, modelin değil.
`diger`'e kayma ise modelin kararsız kaldığında sığındığı yerdir; `diger`
sınıfının kesinliğinin 0,704'e düşmesinin (41 yanlış pozitif) başlıca sebebi
budur.

**Üretim açısından sonucu — 29 Kas 2026'da düzeltildi.** Bu paragrafın
önceki hâli *"her iki hata da olayı personele götürür, yanlış bir otomatik
işleme yol açmaz"* diyordu. **Yanlıştı:** güveni 0,70 eşiğini geçen yanlış
sınıflama otomatik işlenir. `model-tahminler.tsv`'den sayım:

| 44 `uyelik_sorgu` hatası | Eşiğin altında → personele | Eşiğin üstünde → otomatik |
|---|---|---|
| → `diger` (26) | 24 | **2** — model yanıtı üretilir |
| → `fiyat_sorgu` (15) | 8 | **7** — fiyat şablonuyla yanıtlanır |
| → `program_bilgi` (2) | 2 | 0 |
| → `randevu_iptal` (1) | 1 | 0 |
| **Toplam** | **35** | **9** |

Hataların 35'i personele düşer (gecikmiş ama doğru yanıt); **9'u müşteriye
yanlış türde otomatik yanıt olarak döner.** Bu 9 hata, 0,70 eşiğindeki toplam
31 kaçak hatanın **en büyük sınıf payıdır** (sonra `randevu_talebi` 8,
`randevu_iptal` ve `odeme` 4'er). Yani `uyelik_sorgu` zayıflığı yalnızca bir
iş yükü sorunu değil, sınırlı da olsa yanlış yanıt sorunudur.

### 4.2 İkinci karışma: `randevu_talebi` → `program_bilgi` (14 olay)

"Akşam dersine gelebilir miyim" tipindeki mesajlar hem bir talep hem bir
program sorusudur. Bu da şema bitişikliğidir.

### 4.3 Bu bulgunun tez açısından değeri

Ön çalışmanın dondurulmuş 200'lük kümesinde `uyelik_sorgu` sorunu
görünmüyordu. Korpus büyüyüp zorlaşınca ortaya çıktı. Bu, Deney 5'in varlık
nedenidir: küçük ve kolay bir test kümesi, sistemin gerçek zayıflığını
gizleyebilir.

### 4.4 İki eylem sınıfı arasındaki karışma (betimsel, ön kayıt dışı — 29 Kas 2026)

Ön çalışmada (dondurulmuş 200) hiçbir iş akışı tetikleyen sınıf diğeriyle
karıştırılmamıştı (tez Bölüm 5.2). Bu korpusta **`randevu_iptal` sınıfından
5 olay `randevu_talebi` olarak sınıflandı; 4'ü eşiği aştı** (güven 0,70–0,93)
ve insan incelemesine düşmedi. Beşinin beşi erteleme talebidir (*"Saati on
sekiz otuza alabilir miyiz?"*, *"Haftaya alalım lütfen."*); taksonomi
ertelemeyi `randevu_iptal` sayar (tez Ek F, DON-052 notu). Ters yönde 1 olay
vardır (D5K-114-4, 0,80); iptal talepleri her durumda personele işaretlendiği
için o yön güvenlidir.

Tez, temel çizgi için en ağır hata türünü tam olarak budur diye anlatır:
iptal ya da erteleme talebinin randevu talebi sayılıp yanlış iş akışını
çalıştırması (tez Bölüm 5.3). **Aynı hata türü dil modelinde de görülmüştür;
ön çalışmadaki "hiç karıştırmadı" gözlemi bu korpusa genellenemez.**
Kaynak: `tests/deney5/eylem-karisma.json` (`scripts/deney5_eylem_karisma.py`).

---

## 5. Yöntem karşılaştırması — H1

Aynı 595 öğe üzerinde. Klasik yöntemler grup bazlı 5 katlı çapraz doğrulamanın
kat dışı tahminlerinden (`StratifiedGroupKFold`, grup = `tohum_id`); dil modeli
eğitilmediği için aynı öğelerde doğrudan değerlendirildi.

| Yöntem | Doğruluk | Macro F1 | %95 GA |
|---|---|---|---|
| **Claude Haiku 5.5 (istem v1)** | **%86,7** | **0,864** | **0,835 – 0,890** |
| TF-IDF (karakter) + LinearSVC | %58,7 | 0,584 | 0,544 – 0,621 |
| TF-IDF (karakter) + LogReg | %57,0 | 0,569 | 0,528 – 0,606 |
| Kural tabanlı temel çizgi | %51,3 | 0,546 | 0,503 – 0,586 |
| TF-IDF (sözcük) + LinearSVC | %47,9 | 0,473 | 0,433 – 0,511 |
| TF-IDF (sözcük) + LogReg | %45,0 | 0,446 | 0,406 – 0,484 |
| TF-IDF (sözcük) + NB | %44,5 | 0,436 | 0,396 – 0,474 |

Dil modelinin aralığının alt sınırı (0,835) en iyi klasik yöntemin üst
sınırının (0,621) 0,21 üstündedir. **H1 doğrulandı** (Şekil 9).

**Yöntem sayısı.** Ön kayıt §7.2 yedi yöntem tanımlar: kural tabanlı temel
çizgi, **beş klasik makine öğrenmesi yöntemi** (sözcük 1–2 gram ×
MultinomialNB / LinearSVC / LogisticRegression; karakter 2–5 gram ×
LinearSVC / LogisticRegression) ve dil modeli. Karakter n-gram ile Naive Bayes
birleşimi tasarımda yoktur. *(29 Kas 2026 düzeltmesi: önceki belgelerde
"altı klasik yöntem" yazıyordu; yanlıştı.)* Ön kayıtta **isteğe bağlı** olarak
listelenen sekizinci yöntem, BERTurk ince ayarı, **yapılmamıştır**; isteğe
bağlı olduğu için sapma değildir, ama yapılmadığı yazılmalıdır.

### 5.0 Keşifsel ek analiz — ASCII katlama (ön kayıt dışı)

`scripts/deney5_ml.py --kesifsel` ile, klasik yöntemlere girdi verilmeden önce
Türkçe özel harfler ASCII karşılıklarına katlanmıştır (ş→s, ğ→g, ı→i ...).
**Ön kayıtta yoktur; sonuç hesabında ve hipotez kararlarında kullanılmaz.**
Koşulduğu için raporlanır. *(29 Kas 2026: bu analiz JSON'a kaydedilmiş ama bu
belgede raporlanmamıştı; eksiklik giderildi.)*

| Yöntem | Doğruluk (ön kayıtlı) | Doğruluk (katlamalı) | Fark (puan) | Macro F1 (ön kayıtlı) | Macro F1 (katlamalı) |
|---|---|---|---|---|---|
| Kural tabanlı temel çizgi | %51,3 | %51,3 | +0,0 | 0,546 | 0,546 |
| TF-IDF (sözcük) + NB | %44,5 | %47,2 | +2,7 | 0,436 | 0,465 |
| TF-IDF (sözcük) + LinearSVC | %47,9 | %48,6 | +0,7 | 0,473 | 0,479 |
| TF-IDF (sözcük) + LogReg | %45,0 | %47,2 | +2,2 | 0,446 | 0,465 |
| TF-IDF (karakter) + LinearSVC | %58,7 | %59,2 | +0,5 | 0,584 | 0,589 |
| TF-IDF (karakter) + LogReg | %57,0 | %57,1 | +0,2 | 0,569 | 0,568 |

Katlama klasik yöntemlere en fazla 2,7 puan doğruluk kazandırmıştır; en iyi
klasik Macro F1 0,589 olur. Kural tabanlı temel çizgi değişmez (desenleri zaten
ASCII'ye duyarsızdır). **Hiçbir sonuç değişmez:** dil modeliyle aradaki fark
yerinde durur. Katlama yalnızca Türkçe harf farkını giderir; harf düşmesini
ve yazım hatasını gidermez. Dolayısıyla bu sonuç yalnızca şunu söyler: Türkçe
harf farkı, klasik yöntemlerin düşük başarımını küçük bir ölçüde açıklar.

### 5.1 Karakter n-gramları sözcük n-gramlarını neden geçiyor

Korpusun tasarımı gereği %35'i yazım bozuk (`zor` bandı): küçük harf, eksik
noktalama, Türkçe harflerin ASCII karşılıkları, harf düşmesi. Sözcük tabanlı
TF-IDF için "randevu" ile "randvu" iki ayrı sözcüktür; karakter n-gramları için
büyük ölçüde aynı dizidir. Fark 11 puandır ve beklenen yöndedir.

### 5.2 Grup bazlı bölmenin etkisi

Korpus 140 tohumdan 5'er varyantla türetildi. Öğe düzeyinde rastgele bölme
aynı tohumun parafrazlarını eğitim ile test arasına dağıtır ve klasik
yöntemlerin başarımını yapay olarak yükseltir. Hem 70/15/15 bölmesinde hem
çapraz doğrulamada grup birimi `tohum_id`'dir (ön kayıt §7.1.1). Bu, ön kayıtta
başlangıçta belirtilmemiş, veri görülmeden önce düzeltilmiştir — sapma kaydı
§9'dadır.

---

## 6. Hipotezler

| Kod | Hipotez | Sonuç |
|---|---|---|
| H1 | Dil modeli en iyi klasik yöntemi Macro F1'de geçer | **Doğrulandı** |
| H2 | Klasik yöntemler ~85/sınıf bütçeyle pilotun (%63,0) belirgin üstüne çıkar | **Yanlışlandı** |
| H3 | Dil modelinin sınıf bazlı F1 yayılımı klasik yöntemlerinkinden düşüktür | **Yanlışlandı** |
| H4 | Her iki yöntem ailesinde `zor` bandı `standart` bandın altındadır | **Kısmen** |

### 6.1 H2 yanlışlandı — ama karşılaştırma temiz değil

En iyi klasik yöntem %58,7'de kaldı; pilot %63,0'tü. Eğitim verisi 81'den
~85/sınıfa (595'e) çıktığı hâlde başarım **düştü**.

Bunu "daha çok veri işe yaramadı" diye okumak yanlış olur: iki sonuç farklı
korpuslardan gelir ve Deney 5 korpusu daha zordur. Kanıt, hiçbir şey
öğrenmeyen kural tabanlı temel çizginin aynı geçişte %74,0'ten %51,9'a
düşmesidir (aynı 699 olay; Şekil 8). Düşüş yöntemden değil korpustan gelir.

Dürüst ifade: **H2 sınanabilir bir biçimde kurulmamıştı.** İki farklı korpustan
gelen iki sayıyı karşılaştırıyordu. Bu, ön kaydın tasarım hatasıdır ve
§9'da sapma değil **kusur** olarak kaydedilmiştir. H2 için gereken tasarım,
aynı korpusta eğitim kümesi büyüklüğünü değiştiren bir öğrenme eğrisidir;
bu deney onu içermiyor.

### 6.2 H3 yanlışlandı

Sınıf bazlı F1 standart sapması (aynı 595 öğe):

| Yöntem | F1 standart sapması | En düşük sınıf F1 |
|---|---|---|
| Kural tabanlı temel çizgi | **0,076** | 0,395 (`diger`) |
| TF-IDF (karakter) + LinearSVC | 0,087 | 0,450 (`diger`) |
| **Claude Haiku 5.5** | 0,088 | **0,686** (`uyelik_sorgu`) |
| TF-IDF (karakter) + LogReg | 0,097 | 0,452 (`diger`) |
| TF-IDF (sözcük) + LinearSVC | 0,119 | 0,316 (`uyelik_sorgu`) |
| TF-IDF (sözcük) + LogReg | 0,123 | 0,275 (`uyelik_sorgu`) |
| TF-IDF (sözcük) + NB | 0,134 | 0,250 (`uyelik_sorgu`) |

Dil modelinin yayılımı sözcük tabanlı yöntemlerden düşük, fakat kural tabanlı
temel çizgi ve karakter tabanlı LinearSVC ile **aynı düzeydedir**. Hipotezin
sınaması standart sapmaydı; sınama hipotezi desteklemiyor.

Betimsel bir not (hipotezin yerine geçmez): dil modelinin **en düşük** sınıf
F1'i 0,686, diğerlerinin hepsi 0,250–0,452 aralığındadır. Yayılım benzer olsa
da taban çok farklıdır. Metrik, sonuç görüldükten sonra değiştirilmemiştir;
ön kayıttaki sınama neyse o raporlanmıştır.

### 6.3 H4 kısmen — ve ilginç olan taraf modelin tarafı

| Yöntem | `standart` (n = 455) | `zor` (n = 244/245) | Fark |
|---|---|---|---|
| Claude Haiku 5.5 | %85,7 | **%87,7** | **+2,0** |
| Kural tabanlı temel çizgi | %58,9 | %38,8 | −20,1 |

Temel çizgi için H4 doğrulandı, dil modeli için **yanlışlandı**: model zor
bantta bir puan düşmedi, hatta hafifçe yükseldi. Fark +2,0 puan, %95 GA
[−3,3; +7,2] — sıfırı içerir; anlamlı bir yükseliş iddiası kurulmuyor. Temel
çizginin farkı −20,1 puan, %95 GA [−27,7; −12,4]. (Aralıklar 29 Kasım 2026'da
`scripts/deney5_zorluk_ga.py` ile eklendi; önceki sürüm "güven aralığının
içinde" diyordu ama aralık hiçbir dosyada hesaplanmamıştı. Betimseldir, ön
kayıtlı sınama değildir.)

İki uyarı:

1. **Temel çizgi ayağı kısmen tanım gereğidir** (ön kayıt §7.5). Zorluk
   cetvelinin O3 ölçütü "temel çizginin desen listesiyle eşleşmiyor"dur;
   eşleşmeyen mesajı temel çizgi zaten `diger` sayar. Bu yüzden temel
   çizginin zor bantta kötüleşmesi betimsel verilir, nedensel iddiaya
   çevrilmez.
2. **Modelin ayağı bu sorundan etkilenmez**, çünkü model desen listesini
   kullanmaz. Sonuç şudur: mekanik zorluk (yazım bozukluğu, kısalık,
   olumsuzluk) dil modeli için bir engel değildir. Modelin hatası yazımdan
   değil, §4.1'de görüldüğü gibi **sınıf şemasının bitişikliğinden** gelir.

**Sağlamlık — O6'ya bağımlılık (29 Kas 2026, betimsel).** O6 bir vekil
göstergedir: mesajda hiç `ş ğ ı ü ö ç` olmamasını ölçer ve doğru yazılmış
ama özel harf gerektirmeyen mesajlarda da tetiklenir (*"Randevu almak
istiyorum."*). 245 `zor` öğenin 50'si O6 olmasa `standart` kalırdı. Bu 50
öğe çıkarıldığında model `zor` bantta yine **%87,7** (171/195), temel çizgi
%32,3 (63/195) doğruluk verir. Modelin zor bantta düşmemesi O6'nın yanlış
pozitiflerinden kaynaklanmıyor.

Bu, tez için işe yarar bir bulgudur: doğruluğu artırmanın yolu daha iyi yazım
düzeltme değil, daha iyi sınıf tanımlarıdır.

---

## 7. Kalibrasyon ve eşik

| Ölçüt | Değer |
|---|---|
| ECE | 0,0869 |
| Brier skoru | 0,1093 |
| Ortalama güven | 0,780 |
| Ortalama doğruluk | 0,864 |
| Fark (güven − doğruluk) | **−0,084** |
| Güven–doğruluk korelasyonu (r) | 0,380 |

Model **az güvenlidir** (underconfident): doğru olduğundan daha az emin
olduğunu söylüyor. Tüm güven kovalarında (0,3'ün üstünde) gerçek doğruluk
bildirilen güvenin üstündedir.

Üretim açısından bu, aşırı güvenli olmaktan iyidir — sistem, hak ettiğinden
fazla olayı personele gönderir, ama yanlış olayı kendi işlemez. Yine de
gereksiz iş yükü demektir: 0,70 eşiğinde personele giden 190 olayın bir kısmı
model aslında doğru bilirken gidiyor.

### 7.1 Eşik taraması (Şekil 11)

| Eşik | Otomatik | Kapsam | Otomatik doğruluk | Personele | Kaçak hata |
|---|---|---|---|---|---|
| 0,50 | 648 | %92,7 | %88,4 | 51 | 75 |
| 0,60 | 621 | %88,8 | %90,0 | 78 | 62 |
| **0,70** | **509** | **%72,8** | **%93,9** | **190** | **31** |
| 0,80 | 426 | %60,9 | %94,6 | 273 | 23 |
| 0,90 | 295 | %42,2 | %97,6 | 404 | 7 |

"Kaçak hata" = eşiğin üstünde olduğu için otomatik işlenen, ama yanlış olan
olay sayısı. Üretimdeki 0,70 eşiği bu korpusta **699 olayda 31 kaçak hata**
verir (%4,4).

0,70 → 0,80 geçişi kaçak hatayı 31'den 23'e indirirken kapsamı 12 puan
düşürüyor: 8 hata karşılığında 83 olay daha personele gidiyor. Bu takas,
hatanın maliyeti bilinmeden kararlaştırılamaz; eşik seçimi teknik değil
işletme kararıdır ve tez metninde böyle sunulacaktır.

---

## 8. Maliyet ve hız

`tests/deney5/olcum-ozet.json` — 15 parti, 2026-11-27 15:35:58–15:39:36 UTC.

| Ölçüt | Değer |
|---|---|
| Mesaj | 700 |
| Sınıflandırma çağrısı | 706 (6 yeniden deneme) — **çıkarım**, parti token sayılarından; kayıttan sayılmadı |
| Girdi jetonu | 390.141 (mesaj başına 557,3) |
| Çıktı jetonu | 134.797 (mesaj başına 192,6) |
| **Toplam maliyet** | **0,106437 USD** |
| **Mesaj başına maliyet** | **0,000152 USD** |
| Toplam süre | 54,5 sn |
| İşleme hızı | 77,9 ms/mesaj (koşut) |

**77,9 ms/mesaj** toplu işleme verimidir — n8n partileri koşut işlediği için
duvar saati süresi mesaj sayısına bölünerek elde edilir. **Bu, kullanıcının
beklediği süre değildir.**

Tek mesajın yanıt gecikmesi bu deneyde ölçülmemiştir. `olcum-ozet.json`
dosyasındaki `tek_mesaj_gecikmesi_ms_ortalama` alanı (1.097 ms) Deney 5
penceresine ait değildir: **19–21 Kasım 2026 tarihli dokuz tek mesajlı
koşunun** ortalamasıdır (836–1.513 ms). Bu dokuz koşu normal sohbet
yolundandır ve Deney 5 korpusuyla ilgisi yoktur. Değer kullanılacaksa bu
kapsamla kullanılmalı, Deney 5 sonucu olarak sunulmamalıdır.

### 8.1 Ölçümün sınırı

Ölçüm **parti düzeyindedir**: `Ozetle` düğümü koşu başına tek bir satır üretir
ve `Olcum` düğümüne `olay_id` geçmez. Dolayısıyla **mesaj başına süre ve
maliyet doğrudan ölçülemez**, ortalamadan türetilir. Yukarıdaki mesaj başına
değerler bu nedenle bölme sonucudur, dağılım değildir; bir mesajın gerçekten
ne kadar sürdüğü bu kurulumla bilinemez. Bu bir ölçüm tasarımı kusurudur ve
tezde böyle belirtilecektir.

İki şey daha açık bırakılmaktadır:

**Hariç tutulan parti.** `olcum-partileri.csv` dosyasında 27 Kasım 15:45:47'de,
ölçüm penceresinin bitişinden altı dakika sonra başlayan on altıncı bir parti
vardır (27.584 girdi jetonu, 0,007473 USD — diğerleriyle aynı büyüklükte).
Özete dâhil edilmemiştir, çünkü 700 mesaj o saatte zaten sınıflanmıştı. Araştırmacı tarafından elle başlatılmış bir ek çalıştırmadır (araştırmacı beyanı, 29 Kasım 2026). Hangi mesajları işlediği parti düzeyi kayıttan belirlenemez. Toplu sorgu yalnızca niyeti boş ve deneme sayısı 3'e ulaşmamış mesajları seçtiğinden (tez s. 65), bu koşullar geçerliyse sınıflanmış Deney 5 mesajlarını yeniden işlemiş olamaz; Deney 5 tahminleri bu partiden etkilenmez. Yukarıdaki maliyet ve süre değerleri pencere
içindeki 15 partiyi kapsar; bu parti sayılırsa toplam maliyet 0,113910 USD
olur.

**Çağrı ve hata sayıları — tutarlı, ama çıkarıma dayalı (28 Kasım 2026'da
düzeltildi).** Bu paragrafın önceki hâli sayıların "mutabık olmadığını"
söylüyordu; bu yanlıştı. Altı parti `kismi` durumuyla kapanmış ve toplam yedi
mesaj hatası bildirilmiştir. Sayılar şu açıklamayla tutarlıdır: 706 çağrı =
700 ilk deneme + 6 yeniden deneme; 7 başarısız çağrı = `D5K-413-4`'ün üç
başarısız denemesi + dört mesajın birer başarısız ilk denemesi (bu dört mesaj
yeniden denemede sınıflanmıştır); başarılı çağrı 706 − 7 = 699 = sınıflanan
mesaj sayısı. **Ancak 706 kayıttan sayılmamış, parti token sayılarından
çıkarılmıştır** (14 tam parti × 50 + bir küçük parti; küçük partinin 6 çağrısı
girdi token sayısından). Açıklama, mesaj tablosunda D5 olayları için
`public.messages` tablosunda `sum(siniflama_denemesi) = 706` (alanın her denemede bir arttığı varsayımıyla) ve birden fazla denenen mesaj sayısının 5
çıkmasıyla doğrulanır; bu sorgu henüz çalıştırılmamıştır. Mesaj başına
maliyet bu yüzden çağrı sayısına değil **mesaj sayısına (700)** bölünerek
verilir ve yeniden denemelerin maliyetini içerir.

---

## 9. Ön kayıttan sapmalar

| # | Sapma | Ne zaman | Gerekçe |
|---|---|---|---|
| 1 | Zorluk cetveline O6 eklendi, O4 düzeltildi | **Korpus üretilmeden önce** | §4.5'te ölçümle belgelendi; F1 0,826 → 0,880. Eşik (≥ 2) değişmedi |
| 2 | Bölme birimi öğe değil **grup** (`tohum_id`) | Veri görülmeden önce | Parafraz sızıntısı; §7.1.1 |
| 3 | Çapraz doğrulama `StratifiedKFold` → `StratifiedGroupKFold` | Veri görülmeden önce | Aynı gerekçe |
| 4 | Mühürlü test 105 değil **104** olay | Yürütme sonrası | 1 teknik hata test bölmesine düştü (§2) |
| 5 | `zorluk_temel_cizgi` kırılımı sonradan hesaplandı | Yürütme sonrası | H4'ün temel çizgi ayağı ön kayıtta ayrı bir çıktı olarak tanımlanmamıştı; kural tabanlı sınıflayıcı belirlenimci olduğu için korpustan yeniden üretildi |
| 6 | **Ön kayıt §5.2'de adı geçen `tests/deney5/ham-700.tsv` saklanmadı** | Üretim sırasında | §9.3'e bakınız |
| 7 | **Zorluk uyumu: bir yerine iki bağımsız değerlendirici (B, C); araştırmacının 455 olaylık formu doldurulmadı.** Ön kayıtlı A–Z1 karşılaştırması koşulamadı; yerine B–C uyumu hesaplandı | Doğrulama sırasında (28 Kas 2026) | §13'e bakınız. Hesap, ön kayıtlı fonksiyonlarla ama **yanıtlar geldikten sonra yazılmış** ayrı bir betikle yapıldı; ön kayıtlı betik değiştirilmedi |
| 8 | **Zorluk kotası (ön kayıt §3.3) denetlenmedi; üç hücrede tolerans dışında.** Hedef sınıf başına 33 `kolay` / 33 `orta` / 34 `zor`, tolerans ±3; §5.3 ayıklamada "kota denetimi" istiyordu. Korpus denetiminin 11 kontrolü bu kotayı içermiyordu (8. kontrol yalnızca her sınıfta en az bir `standart` ve bir `zor` olay arar). Mekanik `zor` sayısı sınıf başına 30–42: `randevu_iptal` 41, `diger` 42, `fiyat_sorgu` 30 toleransın (31–37) dışında; toplam 245 (hedef 238). `kolay`/`orta` hücreleri hiç atanmadığı için (sapma 7) denetlenemez | **Sonuçlardan sonra fark edildi (29 Kas 2026)** | Zorluk kırılımı sınıf bazında değil bant bazında raporlandığından doğrudan etkisi sınırlıdır. Sınıf F1 değerleri, `zor` payı %30–42 arasında değişen sınıflar arasında karşılaştırılır; modelin `zor` bantta düşmemesi (§6.3) bu farkın sınıf sıralamasını açıklamasını beklenmedik kılar, ama bu bir çıkarımdır, sınanmamıştır. Kaynak: `python3 scripts/deney5_korpus_denetle.py` DAĞILIM tablosu |

### 9.1 Sapma değil, ön kaydın kusuru

**H2 sınanabilir biçimde kurulmamıştı** (§6.1). İki farklı korpustan gelen iki
sayıyı karşılaştırıyordu; hangi sonuç çıkarsa çıksın yorumlanamazdı. Bu,
sonucu görüp değiştirilen bir şey değil, baştan hatalı bir hipotezdir. Olduğu
gibi bırakılıp yanlışlandığı yazılmıştır.

### 9.2 Ön kayıt §8.1 — kurulmayan cümleler

Beşinin beşi de bu belgede kurulmamıştır:

1. "Model insan seviyesindedir" — bu deneyde insan tavanı ölçülmedi.
2. Mühürlü bölmeden sınıf bazlı iddia — kurulmadı (§3).
3. "Temel çizgi zor mesajlarda kötüdür" nedensel iddiası — betimsel verildi (§6.3).
4. Korpusun gerçek trafiği temsil ettiği iması — başlıktaki uyarı kutusu.
5. %97,5 ile %86,4'ün aynı sayı olduğu iması — ayrı raporlandı (§10).

### 9.3 Ham korpus dosyası niçin yok

Ön kayıt iki aşamalı bir boru hattı tanımlar: ham üretim (§5.2, çıktı
`ham-700.tsv`) → yakın-tekrar temizliği (§5.3, eşik 0,85, yalnızca sınıf içi)
→ nihai korpus. **Ham dosya ayrı bir dosya olarak kaydedilmemiştir**; yalnızca
`korpus-700.tsv` vardır.

**Kanıt, iki dosyanın aynı olduğunu gösterir.** `deney5_korpus_denetle.py`'nin
3. denetimi, nihai korpusta sınıf içi yakın-tekrar ölçütünü aynı eşikle
(karakter 3-gram kosinüs ≥ 0,85) ölçer ve **sıfır çift** bulur. Korpus
140 × 5 = **tam 700** olaydır, yani temizlik aşamasında hiçbir öğe
çıkarılmamış ve yerine yenisi üretilmemiştir. Dolayısıyla ham korpus ile
nihai korpus **aynı 700 olaydır.**

Yine de ön kayıtta adı geçen bir çıktı üretilmediği için bu bir sapma olarak
kaydedilmiştir. Yeniden koşulduğunda temizlik aşamasının ne yaptığı, ham
dosya olmadan **doğrudan** denetlenemez; yalnızca sonuçtan çıkarsanabilir.

---

## 10. Ön çalışma ile ilişki (Şekil 8)

| | Dondurulmuş küme (n = 200) | Deney 5 korpusu (n = 699, eşli) |
|---|---|---|
| Model | %97,5 (195/200) | %86,4 (604/699) |
| Kural tabanlı temel çizgi | %74,0 (148/200) | %51,9 (363/699) |
| Aradaki fark | +23,5 puan | +34,5 puan |

Her iki sütunda da iki yöntem **aynı olaylarda** ölçülmüştür. Deney 5
sütununda teknik hatalı D5K-413-4 iki yöntemden de çıkarılmıştır; temel çizgi
700 olayın tamamında da 363/700 = %51,9'dur.

İki sayı aynı şeyin ölçümü değildir ve birbirinin yerine kullanılamaz.
Okunması gereken şudur: **her iki yöntem de yeni korpusta düşüyor**, yani
düşüş modele özgü değil, korpus gerçekten daha zordur. Modelin temel çizgiye
üstünlüğü ise 23,5 puandan 34,5 puana **çıkmıştır** — zorluk arttıkça aradaki
mesafe açılıyor.

### 10.1 Eşli tablo — "tam kapsama" ilişkisi bu korpusta yok (betimsel, 29 Kas 2026)

Ön çalışmada temel çizginin doğru, modelin yanlış bildiği olay yoktu
(148 / 47 / **0** / 5; tez Bölüm 5.3). Aynı 699 olayda:

| | Temel çizgi doğru | Temel çizgi yanlış |
|---|---|---|
| **Model doğru** | 329 | 275 |
| **Model yanlış** | **34** | 61 |

Yalnız temel çizginin doğru bildiği 34 olayın **22'si `uyelik_sorgu`**
sınıfındadır (14'ünü model `fiyat_sorgu` saymıştır); 34'ün 24'ünde modelin
güveni 0,70'in altındadır. Model temel çizgiyi bu korpusta da açık farkla
geçer, ama ön çalışmadaki "temel çizginin bildiği her olayı model de bilir"
cümlesi bu korpusta **tutmaz**. Ön kayıtta yoktur; betimseldir, anlamlılık
testi yapılmamıştır. Kaynak: `tests/deney5/esli-temel-cizgi.json`.

Tezde %97,5 değeri, ölçeklendirme öncesi ön çalışma sonucu olarak ve bu
şerhle birlikte kalacaktır.

---

## 11. Geçerlilik tehditleri

1. **Korpus sentetiktir.** Tohum mesajlar insan yazımı, varyantlar yapay zekâ
   destekli üretimdir (ön kayıt §5). Gerçek trafik dağılımı bilinmiyor; sınıf
   dağılımı tasarım gereği dengeli (100/sınıf), gerçekte olmayacağı kesindir.
2. **Sınıf dengesi doğruluğu yukarı çeker.** Gerçek trafikte baskın bir sınıf
   olursa makro ortalama ile genel doğruluk ayrışır.
3. **Tek istem, tek model, tek koşu.** İstem duyarlılığı ölçülmedi. Aynı
   korpusun ikinci bir koşusu yapılmadı; model çıktısındaki rastlantısallığın
   sonuca etkisi bilinmiyor.
4. **Mühürlü bölme tek kez açıldı** — doğru olan budur, ama 104 olayın güven
   aralığı ±6,7 puandır. Bu bölmeden ince ayrımlar okunamaz.
5. **Ölçüm parti düzeyindedir** (§8.1).
6. **Etiket doğrulaması henüz tamamlanmadı** (§12). Bu belgedeki referans
   etiketler korpusu üreten tarafın etiketleridir.
7. **`kolay` / `orta` ayrımı güvenilir değildir** (§13): iki bağımsız
   değerlendirici arasında κ = 0,321. Deney 5 yalnızca `zor` / `standart`
   bantlarıyla raporlanır.
8. **O6 vekil bir göstergedir** ve doğru yazılmış mesajlarda da tetiklenir;
   `zor` bandının 50 öğesi ona bağlıdır. H4 bulgusu bundan etkilenmez (§6.3).

### 11.1 Keşifsel analiz — insan yazımı ile model türetimi mesajlar (ön kayıt dışı)

**Kaynak:** `scripts/deney5_kesifsel_kaynak.py` → `tests/deney5/kesifsel-kaynak.json`
(29 Kas 2026). **Ön kayıtta yoktur; hiçbir hipotez kararında kullanılmaz.**

Tez 6.4, döngüselliğin "üretken modelin yazmadığı mesajlardan oluşan" bir
kümeyle ölçülebileceğini söyler. Bu korpusun 140 tohumu tez sahibi tarafından
yazılmıştır; veri zaten vardır.

| Bant | Tohum (insan yazımı) | Varyant (model türetimi) | Fark (varyant − tohum) | %95 GA |
|---|---|---|---|---|
| Tamamı | %85,0 (119 / 140) | %86,8 (485 / 559) | +1,8 puan | −3,4 – +7,4 |
| `standart` | %82,6 (76 / 92) | %86,5 (314 / 363) | +3,9 puan | −3,4 – +11,5 |
| `zor` | %89,6 (43 / 48) | %87,2 (171 / 196) | −2,3 puan | −10,1 – +6,6 |

GA, **tohum grubu** düzeyinde bootstrap ile hesaplanmıştır (140 grup, 10 000
tekrar, tohum 42) — bölmedeki birimle aynı.

**Okuma:** güven aralığı sıfırı içerir; bu örneklemle insan yazımı mesajlar ile
model türetimi mesajlar arasında doğruluk farkı **saptanamamıştır.** Aralığın
üst sınırı +7,4 puan olduğundan, döngüselliğin varyant sonuçlarını bu kadar
şişirmiş olması **dışlanamaz.**

**Bu bir döngüsellik sınaması değildir:** varyantlar tohumlardan türetildiği
için iki grup bağımsız değildir (aynı niyet, aynı içerik); grupların zorluk
dağılımı da farklıdır. Kurulabilecek en güçlü cümle şudur: *ana korpusta,
araştırmacının yazdığı mesajlardaki doğruluk model türetimi mesajlardakinden
belirgin biçimde düşük değildir.* "Döngüsellik yoktur" ya da "giderilmiştir"
denmez.

---

## 12. Bekleyen: bağımsız doğrulama

Ön kayıt §6 iki doğrulama öngörüyor. **Durum, 29 Kasım 2026:**

| Ne | Kim | Form | Durum |
|---|---|---|---|
| Etiket uyumu (105 olay, 7 seçenek) | İki bağımsız etiketleyici (B, C) | `tests/deney5/dogrulama/etiketleme-formu.html` | ✔ **Tamamlandı, 29 Kas 2026** — §14. Fleiss κ = 0,837, eşik geçildi |
| Zorluk uyumu (60 olay, kolay/orta) | Ön kayıtta bir değerlendirici (Z1); **fiilen iki (B, C)** | `tests/deney5/dogrulama/zorluk-formu.html` | ✔ **Tamamlandı, 28 Kas 2026** — §13 |
| Zorluk, araştırmacı (455 olay) | Araştırmacı | `tests/deney5/dogrulama/arastirmaci-zorluk-formu.html` | Doldurulmadı. §13.6'ya göre **artık zorunlu değil** |

Başarı ölçütü ön kayıt §6.3'te yazılıdır ve yanıtlar gelmeden önce
sabitlenmiştir. Hesap betiği `scripts/deney5_kappa.py` yanıtlar gelmeden
yazılmış ve commit'lenmiştir (`0d61881`) — yani eşik, sonuç görülerek
ayarlanamaz.

Zorluk uyumu §13'te, etiket uyumu §14'tedir. Etiket uyumu ön kayıt
eşiğini geçmiştir; korpus ana deneyde kullanılabilir.

---

## 13. Zorluk uyumu — kolay / orta (28 Kasım 2026)

**Kaynak:** `tests/deney5/dogrulama/zorluk-B.txt`, `zorluk-C.txt` (ham, birebir) ·
**Hesap:** `scripts/deney5_zorluk_uyum_bc.py` → `zorluk-uyum-bc.json`

### 13.1 Ne yapıldı

60 olaylık zorluk örneklemi (hepsi mekanik `standart` bandında, 33 ayrı tohum,
etiket örneğiyle ortak tohum yok) iki bağımsız değerlendiriciye verildi.
Değerlendiriciler sınıfı görmedi; ölçüt *"niyeti anlamak için varsayım gerekti
mi"* sorusuydu ve formda yazım hatasının, kısalığın bu kararı etkilemeyeceği
yazılıydı (ön kayıt §6.2.1).

| | B | C |
|---|---|---|
| Tarih (UTC) | 28 Kas 2026, 19:19–19:23 | 28 Kas 2026, 20:43–20:47 |
| Süre | 222 sn | 296 sn |
| Yanıt | 60 / 60 | 60 / 60 |
| Form sürümü | 1 | 1 |
| Medyan yanıt süresi | 2.454 ms | 3.024 ms |

Girdi denetimi: iki dosyada da eksik, fazla veya geçersiz yanıt yok; sıra
örneklem sırasıyla aynı.

### 13.2 Sonuç

| B \\ C | kolay | orta | toplam |
|---|---|---|---|
| **kolay** | 30 | 4 | 34 |
| **orta** | 15 | 11 | 26 |
| **toplam** | 45 | 15 | 60 |

| Ölçüt | Değer |
|---|---|
| **Cohen κ (B–C)** | **0,321** |
| %95 GA (bootstrap, 10 000, tohum 42) | 0,086 – 0,549 |
| Landis & Koch bandı | orta altı (fair) |
| Ham uyum | %68,3 (41 / 60) |
| Şans düzeyinde beklenen uyum | %53,3 |

**κ ön kayıt eşiğinin (≥ 0,60) altındadır ve güven aralığının üst sınırı
(0,549) bile eşiğe ulaşmaz.**

### 13.3 Uyuşmazlığın yönü — sistematik

19 uyuşmazlığın **15'inde B `orta`, C `kolay`** demiştir; ters yönde yalnızca
4 olay vardır. B 26 olayı, C 15 olayı `orta` saymıştır. Bu rastgele gürültü
değil, **iki değerlendiricinin aynı ölçütü farklı eşikle uygulamasıdır:** B,
"varsayım gerekti" yargısını daha kolay vermektedir.

Uyuşmayan 19 olay:

| Olay | Sınıf | B | C | Mesaj |
|---|---|---|---|---|
| `D5K-419-1` | `fiyat_sorgu` | orta | kolay | Eğitmenle çalışırsam ek ücret çıkar mı? |
| `D5K-309-1` | `uyelik_sorgu` | kolay | orta | Bir ay gidiyorum, süremi koruyabilir miyim? |
| `D5K-116-2` | `randevu_talebi` | kolay | orta | Misafirim için yer alalım. |
| `D5K-215-3` | `randevu_iptal` | kolay | orta | Bugün gelemiyorum, kaydı kaldırın. |
| `D5K-201-2` | `randevu_iptal` | orta | kolay | Ödediğim seansı iptal edelim. |
| `D5K-517-2` | `program_bilgi` | orta | kolay | Hocaların uzmanlık alanları neler? |
| `D5K-414-3` | `fiyat_sorgu` | orta | kolay | Bu ay promosyon var mı? |
| `D5K-305-3` | `uyelik_sorgu` | orta | kolay | Öğrenci paketi bulunuyor mu? |
| `D5K-419-3` | `fiyat_sorgu` | kolay | orta | Eğitmenle ek ücret çıkıyor mu? |
| `D5K-602-2` | `odeme` | orta | kolay | Yıllıkta bölme imkanı var mı? |
| `D5K-204-1` | `randevu_iptal` | orta | kolay | Bu haftanın tamamını iptal edelim. |
| `D5K-714-3` | `diger` | orta | kolay | Oyun köşesi bulunuyor mu? |
| `D5K-307-1` | `uyelik_sorgu` | orta | kolay | On iki derslik paket kaç ay geçerli? |
| `D5K-514-3` | `program_bilgi` | orta | kolay | Sıra beklemeden hangi saatler uygun? |
| `D5K-204-3` | `randevu_iptal` | orta | kolay | Tüm haftayı iptal edelim. |
| `D5K-520-1` | `program_bilgi` | orta | kolay | Fonksiyonel antrenman hangi saatlerde? |
| `D5K-305-1` | `uyelik_sorgu` | orta | kolay | Öğrencilere özel paket var mı? |
| `D5K-309-2` | `uyelik_sorgu` | orta | kolay | Bu haftayı şimdilik dondurun. |
| `D5K-517-3` | `program_bilgi` | orta | kolay | Eğitmen kadronuz kimlerden? |

Sınıf bazlı uyuşmazlık (betimsel, alt gruplar 7–10 olay):

| Sınıf | Uyuşmayan / toplam |
|---|---|
| `program_bilgi` | 4 / 7 |
| `randevu_iptal` | 4 / 7 |
| `uyelik_sorgu` | 5 / 10 |
| `fiyat_sorgu` | 3 / 10 |
| `diger` | 1 / 7 |
| `randevu_talebi` | 1 / 9 |
| `odeme` | 1 / 10 |

### 13.4 Yanıt süresi — betimsel

Ön kayıtta bir dışlama kuralı **yoktur**; hiçbir olay dışlanmamıştır. B'nin
2, C'nin 3 yanıtı 1 saniyenin altındadır. **Duyarlılık (ön kayıtta yok,
yalnızca betimsel):** herhangi bir değerlendiricide 1 sn altı olan 5 olay
çıkarıldığında n = 55, κ = **0,277**. Düşük uyum hızlı yanıtlardan kaynaklanmıyor;
onlar çıkarılınca κ daha da düşüyor.

### 13.5 Yorum — iki bağımsız kanıt aynı yeri gösteriyor

1. **Mekanik kanıt (ön kayıt §4.2, ön çalışmanın 281 olayı):** O1–O6
   cetveli elle verilen `zor` etiketini ayırıyor (ortalama puan 2,45) ama
   `kolay` (0,38) ile `orta`yı (0,51) ayırmıyor. (29 Kas: hangi kümede
   ölçüldüğü eklendi; bu, Deney 5 korpusunun değil ön çalışmanın değeridir.)
2. **İnsan kanıtı (bu bölüm):** iki bağımsız değerlendirici aynı ölçütle
   `kolay`/`orta` ayrımında κ = 0,321 düzeyinde uyuşuyor.

Sonuç: **bu korpusta `kolay` ile `orta` arasındaki sınır, ne mekanik bir
cetvelle ne de bağımsız insan yargısıyla güvenilir biçimde çizilebilmektedir.**
`zor` / `standart` ayrımı bundan etkilenmez: mekanik ve ön kayıtlıdır.

### 13.6 Karar

Ön kayıt §6.3'ün eşik-altı yolu: *"Zorluk kırılımı yayımlanmaz; yalnızca
mekanik `zor`/`standart` ayrımı raporlanır."*

Eşik biçimsel olarak A–Z1 çifti için tanımlanmıştır ve o çift ölçülmemiştir.
Yine de bu yol **şimdi raporlama kararı olarak benimsenmiştir.** Gerekçe:
araştırmacının 455 olaylık formu doldurulsa bile üç bantlı bir kırılım tek
kişinin yargısına dayanacak, iki bağımsız değerlendiricinin yeniden
üretemediği bir sınırı kullanacaktır.

**Araştırmacı formu ileride doldurulursa bağlayıcı kural — A'dan ÖNCE
yazılmıştır (29 Kas 2026):** A–B **ve** A–C Cohen κ'larının **ikisi de**
≥ 0,60 olmalıdır. Biri bile altındaysa eşik-altı yolu geçerli kalır. Daha iyi
çifti seçmek yasaktır.

**Tohumların `hedef_zorluk` alanı A yerine kullanılmamıştır.** Ön kayıt A'yı
araştırmacı formu olarak tanımlar; alan yalnızca 140 tohumda vardır, 560
varyantta karşılığı yoktur ve sonuç görüldükten sonra referans seçmek çatallı
yol hatasıdır.

### 13.7 Ön çalışmanın kolay / orta / zor bantlarına etkisi

Ön çalışmanın bantları (kolay 73 / orta 66 / zor 61) araştırmacı tarafından tez
4.9.2'deki sözel tanımla atanmıştır ve **hiçbir zaman doğrudan bağımsız
derecelendirmeye tabi tutulmamıştır.** Deney 3 zorluğu derecelendirmemiş,
yalnızca sınıf etiketlemiştir. Deney 3'teki dolaylı işaret, sınıf uyumunun bant
sırasıyla düşmesidir (kolay 0,963 > orta 0,801 > zor 0,728). Bu işaret yalnızca
nokta tahminlerine dayanır, güven aralıkları örtüşür.

Bu bölümün sonucu ön çalışmanın bantlarını **doğrudan ölçmez**: korpus
farklıdır ve ölçüt farklı sözcüklerle ifade edilmiştir. Ama şu şerhi
gerektirir: **ön çalışmanın kolay/orta ayrımı tek değerlendiricinin
yargısıdır; aynı tür bir ayrım, Deney 5'te iki bağımsız değerlendirici
tarafından güvenilir biçimde yeniden üretilememiştir.** Ön çalışmanın üç bantlı
sonuçları (Şekil 1) tezde kalır, bu şerhle birlikte.

---

## 14. Etiket uyumu — sınıf etiketleri (29 Kasım 2026)

**Kaynak:** `tests/deney5/dogrulama/yanitlar-B.txt`, `yanitlar-C.txt`
(kullanıcının 29 Kasım'da ilettiği form çıktıları; kullanıcı yanıtların
iki gerçek kişiye ait olduğunu beyan etti) → ön kayıtlı betik
`scripts/deney5_kappa.py --yalnizca etiket` (commit `0d61881`, yanıtlardan
önce yazıldı, değiştirilmedi) → `tests/deney5/dogrulama/kappa-sonuclar.json`.

| | κ | %95 GA | Ham uyum | Landis & Koch |
|---|---|---|---|---|
| Referans – B | 0,900 | 0,832–0,955 | %91,4 (96/105) | neredeyse tam |
| Referans – C | 0,822 | 0,742–0,899 | %84,8 (89/105) | neredeyse tam |
| B – C | 0,789 | 0,699–0,875 | %81,9 (86/105) | önemli |
| **Fleiss (üçlü)** | **0,837** | **0,774–0,895** | — | **neredeyse tam** |

Üçü aynı 83 olay, ikisi aynı 22, üçü farklı 0. Oturumlar: B 466 sn, C 776 sn.

**Eşik denetimi (ön kayıt §6.3, bağlayıcı):** Fleiss κ = 0,837 ≥ 0,70 →
**GEÇTİ.** Korpus ana deneyde kullanılır; manşet %86,4 bu koşulu sağlar.
GA'nın alt sınırı (0,774) da eşiğin üstündedir.

**Sınıf dökümü (referansla aynı):** B en düşük `odeme` 11/15, C en düşük
`uyelik_sorgu` 8/15 ve `randevu_talebi` 10/15.

### 14.1 İki değerlendiricinin birlikte referanstan ayrıldığı 3 olay

| Olay | Mesaj | Referans | B | C | Model |
|---|---|---|---|---|---|
| D5K-304-3 | Uzaktan takip seçeneği var mı? | uyelik_sorgu | program_bilgi | program_bilgi | program_bilgi |
| D5K-308-3 | Turnike hata verdi, bakar mısınız? | uyelik_sorgu | diger | diger | diger |
| D5K-408-1 | Gündüz gelebilirim, uygun seçenek var mı? | fiyat_sorgu | randevu_talebi | randevu_talebi | randevu_talebi |

Üçünde de model değerlendiricilerle aynı karardadır; bu olaylarda referans
etiket muhtemelen hatalıdır ve modelin doğruluğu bu ölçüde **düşük**
gösterilmiştir. Ön kayıt yeniden etiketleme öngörmediği için **referans
değiştirilmemiştir**; değerler olduğu gibi raporlanır.

### 14.2 Betimsel — model ve değerlendiriciler (ön kayıt dışı)

Kaynak: `scripts/deney5_etiket_model.py` → `tests/deney5/dogrulama/etiket-model.json`.

- Aynı 105 olayda ham uyum: model–referans 90, model–B 88, model–C 91;
  referans–B 96, referans–C 89, B–C 86.
- Modelin referanstan ayrıldığı 15 olayın 8'inde en az bir değerlendirici,
  3'ünde ikisi de modelle aynı karardadır.
- `uyelik_sorgu` (15 olay): referansla aynı karar B 13, C 8, model 7. C de
  bu sınıfın mesajlarını fiyat (3), diger (2), program (1) ve iptal (1)
  sınıflarına vermiştir. Modelin bu sınıftaki zayıflığının bir kısmı bir
  insanın da yaşadığı sınır belirsizliğidir; §4'teki "sınıf tanımı
  bitişikliği" okumasıyla tutarlıdır. Bu, modelin hatasını ortadan
  kaldırmaz: B aynı mesajlarda 13/15 referansla uyuşmuştur.

