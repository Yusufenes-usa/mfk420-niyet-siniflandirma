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

> **Bu deney neyi ölçmez.** Korpus sentetiktir. İşletmenin gerçek mesaj
> trafiğini temsil ettiği iddia edilmemektedir (ön kayıt §1.1, §9). Buradaki
> doğruluk, gerçek kullanımda beklenen doğruluğun tahmini değildir; farklı
> yöntemlerin **aynı korpus üzerinde** karşılaştırılmasıdır.

---

## 1. Özet

| Bulgu | Değer |
|---|---|
| Dil modeli, 700 olayın tamamında | **%86,4** doğruluk, Macro F1 **0,861** |
| En iyi klasik yöntem (TF-IDF karakter + LinearSVC) | %58,7 doğruluk, Macro F1 0,584 |
| Kural tabanlı temel çizgi | %51,3 doğruluk, Macro F1 0,546 |
| Güven aralıkları | **Örtüşmüyor** → H1 doğrulandı |
| Ön çalışma (dondurulmuş 200) ile fark | 97,5 → 86,4 (model), 74,0 → 51,3 (temel çizgi) |

**Dört hipotezden biri doğrulandı, üçü yanlışlandı.** Ön kaydın amacı buydu:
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

**Üretim açısından sonucu sınırlıdır:** her iki hata da olayı personele
götürür, yanlış bir otomatik işleme yol açmaz. Yine de kullanıcıya gecikmiş
yanıt demektir.

### 4.2 İkinci karışma: `randevu_talebi` → `program_bilgi` (14 olay)

"Akşam dersine gelebilir miyim" tipindeki mesajlar hem bir talep hem bir
program sorusudur. Bu da şema bitişikliğidir.

### 4.3 Bu bulgunun tez açısından değeri

Ön çalışmanın dondurulmuş 200'lük kümesinde `uyelik_sorgu` sorunu
görünmüyordu. Korpus büyüyüp zorlaşınca ortaya çıktı. Bu, Deney 5'in varlık
nedenidir: küçük ve kolay bir test kümesi, sistemin gerçek zayıflığını
gizleyebilir.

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
öğrenmeyen kural tabanlı temel çizginin aynı geçişte %74,0'ten %51,3'e
düşmesidir (Şekil 8). Düşüş yöntemden değil korpustan gelir.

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
bantta bir puan düşmedi, hatta hafifçe yükseldi (fark güven aralığının içinde;
anlamlı bir yükseliş iddiası kurulmuyor).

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
| 6 | **Ön kayıt §5.2'de adı geçen `tests/deney5/ham-700.tsv` saklanmadı** | Üretim sırasında | §6.1'e bakınız |

### 6.1 Ham korpus dosyası niçin yok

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

---

## 10. Ön çalışma ile ilişki (Şekil 8)

| | Dondurulmuş küme (n = 200) | Deney 5 korpusu (n = 700) |
|---|---|---|
| Model | %97,5 | %86,4 |
| Kural tabanlı temel çizgi | %74,0 | %51,3 |
| Aradaki fark | +23,5 puan | +35,1 puan |

İki sayı aynı şeyin ölçümü değildir ve birbirinin yerine kullanılamaz.
Okunması gereken şudur: **her iki yöntem de yeni korpusta düşüyor**, yani
düşüş modele özgü değil, korpus gerçekten daha zordur. Modelin temel çizgiye
üstünlüğü ise 23,5 puandan 35,1 puana **çıkmıştır** — zorluk arttıkça aradaki
mesafe açılıyor.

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
6. **Bağımsız doğrulama henüz tamamlanmadı** (§12). Bu belgedeki referans
   etiketler korpusu üreten tarafın etiketleridir.

---

## 12. Bekleyen: bağımsız doğrulama

Ön kayıt §6 iki doğrulama öngörüyor; ikisi de **henüz tamamlanmadı**:

| Ne | Kim | Form | Durum |
|---|---|---|---|
| Etiket uyumu (105 olay, 7 seçenek) | İki bağımsız etiketleyici (B, C) | `tests/deney5/dogrulama/etiketleme-formu.html` | Davet gönderilecek |
| Zorluk uyumu (60 olay, kolay/orta) | Bir bağımsız değerlendirici (Z1) | `tests/deney5/dogrulama/zorluk-formu.html` | Davet gönderilecek |
| Zorluk, araştırmacı (455 olay) | Araştırmacı | `tests/deney5/dogrulama/arastirmaci-zorluk-formu.html` | Doldurulacak |

Başarı ölçütü ön kayıt §6.3'te yazılıdır ve yanıtlar gelmeden önce
sabitlenmiştir. Hesap betiği `scripts/deney5_kappa.py` yanıtlar gelmeden
yazılmış ve commit'lenmiştir (`0d61881`) — yani eşik, sonuç görülerek
ayarlanamaz.

κ değerleri geldiğinde bu belgeye §13 olarak eklenecek, korpusun etiket
güvenilirliği oradan okunacaktır. **O bölüm yazılana kadar bu belgedeki
doğruluk değerleri, referans etiketlerin doğru olduğu varsayımına
dayanmaktadır.**
