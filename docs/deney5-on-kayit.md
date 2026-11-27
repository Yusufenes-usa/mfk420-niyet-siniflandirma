# Deney 5 — Ölçeklendirilmiş Kontrollü Korpus ve Yöntem Karşılaştırması (Ön Kayıt)

**Durum:** ÖN KAYIT — veri üretilmeden önce yazılmıştır.
**Tarih:** 27 Kasım 2026
**Araştırma soruları:** RQ1 (sınıflandırma başarımı), RQ2 (model katmanının
gerekliliği)
**Tetikleyen:** Danışman geri dönütü, 27 Kasım 2026

> Bu belge **tek mesaj üretilmeden önce** commit edilmiştir. Amaç, sonucu
> görüp çerçeveyi ona göre seçmeyi engellemektir. §8'deki karar tablosu
> sonuçtan bağımsız olarak bağlayıcıdır. Deney 3 ve Deney 4'te uygulanan
> disiplinin aynısıdır.

---

## 1. Neden bu ölçüm gerekli

Deney 2, dondurulmuş 200 olaylık kümede şu sonucu verdi: dil modeli %97,5,
kural tabanlı temel çizgi %74,0. Bu karşılaştırma geçerlidir ama **eksiktir**,
çünkü üçüncü bir aday hiç sınanmadı: eğitilmiş klasik bir sınıflandırıcı.

Keşifsel bir ön çalışmada (ön kayıt dışı, `pilot/ml.py`) TF-IDF tabanlı
yöntemler denendi. En iyisi %63,0'te kaldı. Ancak bu karşılaştırma klasik
yöntemlere haksızlık eder: eğitim için yalnızca 81 örnek vardı. Bir hakem haklı
olarak şunu söyleyecektir:

> TF-IDF'e 81 örnek verdiniz, dil modeline önceden eğitilmiş bir model
> verdiniz. Bu bir yöntem karşılaştırması değil, veri bütçesi
> karşılaştırmasıdır.

Deney 5 bu açığı kapatır. Kıyaslama noktası: yayınlanmış bir Türkçe çağrı
merkezi niyet sınıflandırıcısı 10 sınıf için 856 örnekle eğitilmiştir, yani
sınıf başına yaklaşık 86 örnek. Bu deneyde eğitim bölmesi sınıf başına ~85
örnek sunacaktır — karşılaştırılabilir bir bütçe.

İkinci gerekçe veri kökenidir. Danışman, test verisinin bilimsel bir dayanağı
olmasını istedi; üretimde yapay zekâdan alternatif ifade desteği alınmasına
izin verdi, ancak **bağımsız değerlendiricilerle doğrulanmasını** şart koştu.
Deney 5'in üretim ve doğrulama prosedürü bu şarta göre tasarlanmıştır.

### 1.1 Bu deneyin ÖLÇMEDİĞİ şey

Bu deney gerçek müşteri davranışını ölçmez. Korpus sentetiktir ve gerçek
işletme kayıtlarını temsil etmez. Ölçülen şey, **tanımlı yedi sınıflı bir
taksonomide, kontrollü bir mesaj dağılımı üzerinde yöntemlerin birbirine göre
başarımıdır.** Dış geçerlilik iddiası kurulmayacaktır (§9).

Deney, dondurulmuş 200 olaylık kümenin sonuçlarını da geçersiz kılmaz. O küme
mühürlü kalır ve **ön çalışma** olarak ayrıca raporlanır.

---

## 2. Hipotezler

| Kod | Hipotez | Sınama |
|---|---|---|
| H1 | Dil modeli, en iyi klasik yöntemi Macro F1'de geçer | Macro F1 karşılaştırması, bootstrap GA ile |
| H2 | Klasik yöntemler, eğitim bütçesi ~85/sınıfa çıktığında 81 örnekle elde edilen başarımın belirgin üstüne çıkar | Deney 5 CV sonucu vs pilot sonucu (%63,0) |
| H3 | Dil modelinin sınıf bazlı F1 değerleri arasındaki yayılım, klasik yöntemlerinkinden düşüktür | Sınıf bazlı F1 standart sapması |
| H4 | Her iki yöntem ailesinde de `zor` bandındaki başarım `standart` banda göre düşüktür | Zorluk kırılımı (§7.4 uyarısıyla) |

H1 ve H2 birbirinden bağımsızdır. H2 doğrulanıp H1 yanlışlanabilir; bu durumda
RQ2'nin tezdeki yanıtı revize edilecektir (§8).

---

## 3. Korpus tasarımı

### 3.1 Büyüklük ve dağılım

Yeni korpus **700 mesaj**, sınıf başına **100**. Mevcut ön çalışma kümesiyle
birlikte toplam 900 mesaj.

| Sınıf | Ön çalışma (mevcut) | Deney 5 (yeni) | Toplam |
|---|---|---|---|
| `randevu_talebi` | 39 | 100 | 139 |
| `randevu_iptal` | 32 | 100 | 132 |
| `uyelik_sorgu` | 29 | 100 | 129 |
| `fiyat_sorgu` | 29 | 100 | 129 |
| `program_bilgi` | 27 | 100 | 127 |
| `odeme` | 23 | 100 | 123 |
| `diger` | 21 | 100 | 121 |
| **Toplam** | **200** | **700** | **900** |

Birleşik dağılımda sınıf aralığı 121–139, en büyük/en küçük oranı 1,15:1.
Danışmanın "tamamen eşit olması zorunlu değil, dengeliye yakın olsun" şartı
bu oranla karşılanmıştır.

Yeni korpusun kendi içinde tam dengeli (100/100) olması, ana deneyin sınıf
bazlı metriklerinin eşit güçte olmasını sağlar.

### 3.2 Niçin 100/sınıf, 200 değil

Ön çalışmada `fiyat_sorgu` sınıfında 42 mesaj vardır ve bunların içinde zaten
tek bir dilsel kalıbın yedi varyantı bulunmaktadır: *ne kadar / kac tl / kac
para / ucret / tutari nedir / rakam verebilir misiniz / fiyat?*

Sınıf başına 200'e çıkıldığında Türkçede gerçek ifade çeşitliliği tükenir ve
korpus yakın-tekrarla şişer. Şişen bir korpus eğitimde bilgi eklemez, testte
ise başarımı yapay olarak yükseltir. 100, çeşitliliğin korunduğu üst sınır
olarak seçilmiştir.

### 3.3 Zorluk kotası

Her sınıfın içinde üç zorluk bandından da örnek bulunacaktır (danışman şartı).
Sınıf başına hedef:

| Bant | Sınıf başına | Toplam |
|---|---|---|
| kolay | 33 | 231 |
| orta | 33 | 231 |
| zor | 34 | 238 |

Sapma toleransı: her hücrede ±3 olay. Bu toleransın aşıldığı hücre, §10 sapma
kaydına yazılır.

**Kotanın kapsamı.** Bu kota **700 olaylık korpus** için geçerlidir, 140
tohum için değil. Tohumların görevi her sınıfta üç bandı da temsil etmektir;
kota ayıklama adımında (§5.3) sağlanır. Tohum kümesinde mekanik bant dağılımı
92 standart / 48 zor olup her sınıfta en az 6 zor olay bulunmaktadır, yani
temsil şartı karşılanmıştır.

### 3.3.1 Uzunluk profili — ayıklamada bağlayıcı

Tohum kümesi ölçüldüğünde mesaj uzunluğunun ön çalışma korpusundan belirgin
biçimde saptığı görülmüştür:

| Küme | Ortalama | Ortanca | kolay | orta | zor |
|---|---|---|---|---|---|
| Ön çalışma (281) | 5,1 sözcük | 5 | 4,7 | 6,7 | 3,8 |
| Tohum (140) | 9,5 sözcük | 10 | 8,2 | 12,2 | 7,9 |

Ön çalışma korpusu gerçek işletme trafiğinin eldeki en iyi vekilidir ve
müşteri mesajları tipik olarak kısadır. Uzun mesaj daha fazla sinyal taşır,
dolayısıyla sınıflandırmayı kolaylaştırır; 700 olaylık korpus tohumların
uzunluk profilini devralırsa ölçülen başarım gerçek trafiğe göre şişer.

Bu nedenle genişletme adımında (§5.2) uzunluk hedefi **bağlayıcıdır**:
korpus ortalaması **6,5 sözcüğü aşmayacak** ve her sınıfta 3 sözcük veya
daha kısa en az 10 olay bulunacaktır. Hedef, tohumları kısaltmakla değil,
genişletmede kısa varyantlar üretmekle sağlanır.

### 3.4 Varyasyon eksenleri

Üretimde tek eksende çeşitlilik üretmek yasaktır. Her sınıfta aşağıdaki beş
eksenin tamamından örnek bulunacaktır:

1. **Resmiyet** — "Fiyat bilgisi alabilir miyim?" / "fiyat ne kadar abi"
2. **Uzunluk** — tek sözcükten iki cümleye
3. **Yazım sapması** — doğru yazım / noktalama eksikliği / ASCII indirgeme / yazım hatası
4. **Ek bağlam** — çıplak soru / gerekçe veya durum eklenmiş soru
5. **Kanal üslubu** — selamlama var/yok, emoji yok (sistem emoji işlemiyor)

Bu liste, Türkçe açık veri kümelerinde gözlenen şablon tuzağına karşı
konulmuştur: kamuya açık bir Türkçe niyet veri kümesi kendi dokümantasyonunda
korpusunun kasıtlı olarak şablon temelli olduğunu ve lehçe çeşitliliğini, yazım
hatalarını ve çok niyetli istekleri temsil etmediğini kabul etmektedir.

---

## 4. Zorluk ölçütü — iki katmanlı

Danışman şartı: *"kolay, orta ve zor etiketlerinin hangi ölçütlere göre
verildiğinin önceden belirlenmesi. Böylece zorluk değerlendirmesi kişisel
yoruma dayalı kalmaz."*

### 4.1 Mekanik katman — `scripts/zorluk_puanla.py`

Altı ölçüt, her biri 1 puan. Hiçbiri yargı gerektirmez.

| Kod | Ölçüt | Mekanik tanım |
|---|---|---|
| O1 | Biçim sapması | Mesaj küçük harfle başlıyor **veya** sonunda `.` `?` `!` yok |
| O2 | Kısalık | 3 sözcük veya daha kısa |
| O3 | Desen boşluğu | Temel çizgi kural listesinde hiçbir desen eşleşmiyor |
| O4 | Çok istek | Soru eki/kelimesi **geçiş sayısı** ≥ 2, ya da ek talep belirteci (`bide`, `bir de`, `ayrıca`, `hem de`). `var` tek başına gösterge **değildir** (§4.5) |
| O5 | Olumsuzlama/koşul | Olumsuzlama veya koşul ifadesi listesinden eşleşme |
| O6 | ASCII indirgeme | 3+ sözcüklü mesajda `ş ğ ı ü ö ç` harflerinden **hiçbiri** yok |

**Puan ≥ 2 → `zor`.** Bu karar tartışmaya kapalıdır.

### 4.2 Kalibrasyon kanıtı

Eşik, ön çalışmanın 281 olayı üzerinde bir kez seçilmiş ve dondurulmuştur.
Eşik taraması 1–5 aralığında yapılmış, en yüksek F1 eşik 2'de elde edilmiştir.

| Elle verilen etiket | n | Ortalama puan |
|---|---|---|
| kolay | 95 | 0,38 |
| orta | 93 | 0,51 |
| zor | 93 | **2,45** |

İkili ayrım başarımı (elle `zor` = pozitif sınıf): kesinlik %82,2, duyarlılık
%94,6, **F1 0,880**, genel isabet %91,5 (257/281).

Ölçüt tetiklenme sıklığı: O1 %34,2, O2 %25,3, O3 %25,6, O4 %4,6, O5 %3,9,
O6 %17,1.

### 4.5 Değişiklik kaydı — 27 Kasım 2026

Cetvel, **korpus üretimi başlamadan önce** iki kez düzeltilmiştir. İlk hâli
(beş ölçüt, F1 0,826) commit `298898c`'de kayıtlıdır; aşağıdaki iki kusur
birinci sınıfın tohum mesajları yazılırken ortaya çıkmış ve ölçümle
doğrulanmıştır.

**Kusur 1 — O4 "var mı" yapısında yanlış tetikleniyordu.** Gösterge listesinde
hem `var` hem `mi` bulunduğu için, Türkçede tek bir soru yapısı olan "var mı"
iki ayrı talep olarak sayılıyordu. Ölçüm: ön çalışma korpusunda "var mı" geçen
23 olayın 22'si O4 tetikliyordu; bu olayların elle etiketleri 6 kolay, 13 orta,
3 zor idi — yani çoğunluk zor değildi.

Düzeltme: `var` tek başına gösterge listesinden çıkarıldı ve gösterge sayımı
"ayrı desen sayısı" yerine "geçiş sayısı" olarak değiştirildi, böylece
"... var mı, ... var mı?" biçiminde gerçekten iki talep taşıyan mesajlar
yakalanmaya devam etti. O4 tetiklenmesi %10,3'ten %4,6'ya düştü.

**Kusur 2 — yazım hatasının bir biçimi hiç ölçülmüyordu.** O1 yalnızca
büyük/küçük harf ve sonda noktalamaya bakıyordu. Türkçe'ye özgü harflerin
ASCII karşılıklarıyla yazıldığı mesajlar (örnek: *"arkadasimla birlikt gelmek
istiyorz"*) yalnızca 1 puan alıp `standart` sayılıyordu.

Ölçüm: "3+ sözcüklü mesajda Türkçe özel harf yok" ölçütü 48 olay işaretliyor
ve bunların **40'ı elle `zor` etiketlidir (%83)**. Mevcut ölçütlerin bir
kısmından daha güçlü bir ayırt edicidir.

Düzeltme: O6 olarak eklendi.

**Sonuç.** F1 0,826 → 0,880; duyarlılık %81,7 → %94,6; `zor` bandının ortalama
puanı 2,05 → 2,45. Eşik değeri (≥ 2) değişmedi; yeni tarama da aynı eşiği
verdi. Her iki düzeltme de **tek bir korpus mesajı üretilmeden önce** yapıldığı
için sonuç görülerek yapılmış bir ayarlama değildir. Bu noktadan sonra cetvel
dondurulmuştur.

### 4.3 Anlamsal katman — yazılı ölçüt

Puanı 2'nin altında kalan mesajlar için `kolay` / `orta` ayrımı aşağıdaki
yazılı ölçütle yapılır:

- **kolay:** Niyet, mesajdaki sözcüklerden doğrudan okunur. Sınıfı belirlemek
  için varsayım gerekmez.
  *Örnek:* "Aylık üyelik ne kadar?"
- **orta:** Niyet çıkarım gerektirir. Mesaj bir durum veya koşul anlatır ve
  istek bundan türetilir, **veya** mesaj birden fazla sınıfa yakın durur.
  *Örnek:* "Kampanyanız var mı şu sıralar?", "Sınav haftam başlıyor, iki hafta
  ara vermek istiyorum."

### 4.4 Neden iki katman

Ön çalışma ölçümü gösterdi ki mekanik ölçütler `zor` bandını ayırır
(2,05 vs 0,39/0,55) ancak `kolay` ile `orta` arasında ayırt edici değildir;
iki bandın puan dağılımı örtüşür. Sebep yapısaldır: zorluk yüzeysel
özelliklerden doğar ve ölçülebilir; kolay/orta ayrımı ise niyetin çıkarım
gerektirip gerektirmemesiyle ilgilidir ve metnin yüzeyinde iz bırakmaz.

Bu nedenle `zor` tamamen nesnel, `kolay`/`orta` ayrımı ise yazılı ölçüte
dayalı ve **uyum katsayısıyla denetlenmiş** olarak belirlenir (§6.2).

Bu, danışmanın şartını karşılar ancak mekanizması danışmanın tarif ettiğinden
farklıdır. Fark, §6.2 sonuçlarıyla birlikte danışmana bildirilecektir.

---

## 5. Üretim prosedürü

### 5.1 Adım 1 — Tohum mesajlar (insan yazımı)

Sınıf başına **20 mesaj**, toplam 140. Tamamı tez sahibi tarafından, üretken
model kullanılmadan yazılır. Sınıf içi dağılım: 7 kolay, 7 orta, 6 zor.

Zor tohumlar yazılırken `zorluk_puanla.py --metin` ile puan kontrol edilir;
2'nin altında kalan mesaj zor sayılmaz ve düzeltilir.

Çıktı: `tests/deney5/tohum.tsv`

### 5.2 Adım 2 — Genişletme (yapay zekâ destekli)

Her tohumdan 4 varyant üretilir: 140 × 5 = 700. Varyantlar §3.4'teki beş
eksende dağıtılır. Danışman bu desteğe açıkça izin vermiştir.

Üretimde kullanılacak model ve istem metni `tests/deney5/uretim-istemi.md`
dosyasına kaydedilir ve sonradan değiştirilmez.

**Genişletmenin iki bağlayıcı hedefi.**

1. **Uzunluk** — §3.3.1'deki profil: korpus ortalaması ≤ 6,5 sözcük, her
   sınıfta ≥ 10 adet 3 sözcük veya kısa olay.
2. **Sınıf arası karıştırılabilirlik** — Tohum kümesinde sınıf arası karakter
   3-gram kosinüs benzerliği 0,60'ı aşan **hiçbir çift yoktur**. Ön çalışma
   korpusunda ise böyle çiftler mevcuttur ("ne kadar" / "ne kadar kaldi bana",
   0,694). Sınıfların sözcük düzeyinde tamamen ayrışması sınıflandırmayı
   kolaylaştırır ve yöntemler arasındaki farkı gizler; Deney 5'in amacı tam
   olarak o farkı ölçmektir. Genişletmede her sınıf çifti için en az bir
   karıştırılabilir olay üretilecektir. Bu olaylar §5.3'te **silinmez**
   (yakın-tekrar temizliği yalnızca sınıf içinde uygulanır).

Çıktı: `tests/deney5/ham-700.tsv`

### 5.3 Adım 3 — Ayıklama

**Yakın-tekrar temizliği.** Karakter 3-gram kosinüs benzerliği, eşik **0,85**,
**yalnızca aynı sınıf içinde** uygulanır.

Eşiğin gerekçesi: ön çalışmanın 281 olayı arasındaki 39.340 çiftte en yüksek
benzerlik 0,892'dir ve 0,85 üstünde yalnızca 1 çift vardır. Yani 0,85, kabul
edilmiş bir korpusun doğal üst sınırının hemen altındadır.

Sınıf içi kısıtlamanın gerekçesi: yüksek benzerlikli çiftlerin bir kısmı farklı
sınıflardadır — "ne kadar" (`fiyat_sorgu`) ile "ne kadar kaldi bana"
(`uyelik_sorgu`) arasındaki benzerlik 0,694'tür. Bunlar sınıflandırmayı
zorlaştıran değerli örneklerdir ve **silinmeyecektir**.

**Zorluk atama.** Mekanik katman betikle, anlamsal katman §4.3 ölçütüyle.

**Kota denetimi.** §3.1 ve §3.3 hedefleri, §3.3 toleransı içinde.

Çıktı: `tests/deney5/korpus-700.tsv`

---

## 6. Bağımsız doğrulama

### 6.1 Etiket uyumu

Katmanlı **105 olaylık** örneklem (sınıf başına 15), iki bağımsız
değerlendiriciye verilir. Deney 3'ün etiketleme formu ve yönergesi yeniden
kullanılır; değerlendiriciler referans etiketi ve zorluk alanını görmez.

**Çekim birimi gruptur — ön kaydın netleştirilmesi.** Bu madde "sınıf başına
15 olay" diyordu ama çekim biriminden söz etmiyordu. Korpus 140 grup × 5
öğeden oluşur ve bir grubun öğeleri birbirinin yakın yeniden ifadesidir.
Rastgele öğe çekiminde aynı tohumun birkaç varyantı örnekleme girerdi;
değerlendirici aynı mesajın birkaç halini görür, uyum **yapay olarak yükselir**
(aynı kararı tekrar vermek kolaydır) ve emek boşa harcanır.

Bu nedenle sınıf başına 20 grubun 15'i seçilir ve her gruptan **yalnızca bir
öğe** alınır: 105 öğe, 105 ayrı tohumdan. Mühürlü test ve doğrulama
gruplarının tamamı örnekleme girer (sınıf başına 3 + 3), kalan 9 grup eğitim
bölmesinin 14 grubundan çekilir.

Sonuç (`scripts/deney5_ornekle.py`, tohum 42): 105 olay, 105 ayrı tohum,
sınıf başına tam 15, mekanik `zor` payı %34,3 (korpus %35,0).

Hesaplanacak: Cohen κ (ikili), Fleiss κ (üçlü), bootstrap %95 GA
(10.000 yeniden örnekleme, tohum 42), Landis & Koch bandı.

### 6.2 Zorluk uyumu

`kolay` / `orta` ayrımı yargıya dayandığı için ayrıca denetlenir. Mekanik
katmanda `standart` çıkan mesajlardan **60 olaylık** örneklem bir bağımsız
değerlendiriciye §4.3 ölçütü verilerek yeniden derecelendirilir.

Hesaplanacak: Cohen κ, ham uyum oranı.

**Örneklemler ayrıktır — ön kaydın netleştirilmesi.** Zorluk örneği, §6.1'in
etiket örneğinde kullanılmayan **35 gruptan** çekilir (grup başına en çok iki
öğe). Böylece aynı kişi istenirse iki görevi de yapabilir; aynı mesajı iki
ayrı görevde görmenin yarattığı hazırlama (priming) etkisi ortadan kalkar.

Sonuç: 60 olay, 33 ayrı tohumdan, hepsi mekanik `standart` bandında; etiket
örneğiyle ortak tohum sayısı **sıfır**.

### 6.2.1 Değerlendiricinin görmediği

Zorluk formunda **sınıf gösterilmez.** Ölçüt "niyeti anlamak için varsayım
gerekti mi" sorusudur; doğru sınıfı peşin vermek soruyu anlamsız kılar.
Değerlendirici yalnızca mesaj metnini görür ve `kolay` / `orta` der.

Formda ayrıca şu uyarı yazılıdır: *mesajın yazım hatası taşıyıp taşımaması,
kısa veya uzun olması bu kararı etkilemez.* Bu, mekanik katmanın (O1–O6)
ölçtüğü yüzey özellikleriyle anlamsal katmanın karışmasını engeller; iki
katman birbirinden bağımsız ölçülmelidir.

### 6.3 Başarı ölçütü

| Ölçüm | Eşik | Eşik altında kalırsa |
|---|---|---|
| Etiket Fleiss κ | ≥ 0,70 | Korpus ana deney için kullanılmaz; sınıf sınırları (K1–K3) revize edilip yeniden ölçülür |
| Zorluk Cohen κ | ≥ 0,60 | Zorluk kırılımı yayımlanmaz; yalnızca mekanik `zor`/`standart` ayrımı raporlanır |

---

## 7. Bölme, yöntemler ve metrikler

### 7.1 Bölme

Katmanlı (sınıf × zorluk) **%70 / %15 / %15**, tohum 42.

| Bölme | n | Sınıf başına |
|---|---|---|
| Eğitim | 490 | 70 |
| Doğrulama | 105 | 15 |
| Test (mühürlü) | 105 | 15 |

Çıktı: `tests/deney5/bolme.json`

Mühürlü test bölmesi **bir kez** çalıştırılır.

### 7.1.1 Bölme birimi GRUPTUR — ön kayıtta belirtilmemişti

Bu ön kayıt bölmenin **birimini** belirtmemişti. Korpus üretildikten sonra
(Adım 5), herhangi bir model koşusundan önce şu sorun görüldü:

Korpus 140 grup × 5 öğeden oluşur — her grup bir tohum ve ondan türetilmiş
dört varyant. Varyantlar tohumun yakın yeniden ifadesidir. Rastgele **öğe
bazlı** bölmede aynı tohumun bir varyantı eğitime, bir başkası teste düşerdi.
O durumda sınıflandırıcı, test öğesinin yakın bir yeniden ifadesini eğitimde
görmüş olur; ölçülen başarım genellemeyi değil ezberlemeyi yansıtır. Bu bir
**sızıntıdır** ve yöntem karşılaştırmasını geçersiz kılar.

Bu nedenle bölme birimi öğe değil **gruptur**: bir tohumun beş öğesi her zaman
aynı bölmeye gider. Sayılar tam oturmaktadır:

| | Grup | Öğe | Sınıf başına tohum |
|---|---|---|---|
| Eğitim | 98 | 490 | 14 |
| Doğrulama | 21 | 105 | 3 |
| Test | 21 | 105 | 3 |
| **Toplam** | **140** | **700** | **20** |

Katmanlama iki yönlüdür: her sınıfın 20 tohumu kendi hedef zorluğuna göre
üçe ayrılır (7 kolay / 7 orta / 6 zor) ve her bandan ayrı çekilir —
kolay 5/1/1, orta 5/1/1, zor 4/1/1.

Sonuç (`scripts/deney5_bol.py`, tohum 42): her sınıfta tam 70/15/15 öğe;
mekanik `zor` payı eğitimde %34,9, doğrulamada %34,3, testte %36,2; 140
grubun tamamı tek bölmede.

Bu bir **sapma değil**, ön kaydın belirtmediği bir noktanın sıkı yönde
doldurulmasıdır ve hiçbir model koşusundan **önce** yapılmıştır. Gerekçe
`docs/deney5-sonuclari.md` içine aynen alınacaktır.

### 7.2 Karşılaştırılacak yöntemler ve sabitlenmiş hiperparametreler

| # | Yöntem | Hiperparametreler (şimdi sabitlendi) |
|---|---|---|
| 1 | Kural tabanlı temel çizgi | Desenler Deney 2'de donduruldu, eğitim yok |
| 2 | TF-IDF (sözcük 1–2) + MultinomialNB | `alpha=1.0`, `min_df=1`, `sublinear_tf=True` |
| 3 | TF-IDF (sözcük 1–2) + LinearSVC | `C=1.0`, `max_iter=5000` |
| 4 | TF-IDF (sözcük 1–2) + LogisticRegression | `C=1.0`, `max_iter=2000` |
| 5 | TF-IDF (karakter_wb 2–5) + LinearSVC | `C=1.0`, `max_iter=5000` |
| 6 | TF-IDF (karakter_wb 2–5) + LogisticRegression | `C=1.0`, `max_iter=2000` |
| 7 | Claude Haiku 5.5 + donmuş istem v1 | Eğitim yok, istem v1 değişmez |
| 8 | *(isteğe bağlı)* BERTurk ince ayarı | `lr=2e-5`, `batch=16`, `epoch=3`, `max_len=64`, tohum 42 |

Hiperparametreler **test bölmesinde ayarlanmayacaktır.** Ayarlama gerekirse
yalnızca doğrulama bölmesinde yapılır ve sapma olarak kaydedilir.

### 7.3 Hesaplanacak metrikler

Danışmanın istediklerinin tamamı:

- Her sınıf için **Precision, Recall, F1, destek (support)**
- **Macro F1**, ağırlıklı F1, genel doğruluk
- **7×7 karışıklık matrisi**
- Bootstrap %95 GA (10.000 yeniden örnekleme, tohum 42) — doğruluk ve Macro F1
- Dil modeli için ek: ECE, Brier skoru, eşik altı yakalama oranı

### 7.4 Sınıf bazlı metrikler nereden hesaplanacak

Sınıf bazlı Precision/Recall/F1 ve karışıklık matrisi, **eğitim+doğrulama
bölmesi üzerinde 5-kat çapraz doğrulamadan** hesaplanacaktır
(`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`), yani sınıf
başına ~85 olaydan.

Gerekçe: mühürlü test bölmesi sınıf başına 15 olaydır. Tek bir yanlış
sınıflama recall'u 6,7 puan oynatır; bu güçte sınıf bazlı iddia kurulamaz.
Mühürlü bölme yalnızca **genel doğruluk ve Macro F1'in tek seferlik teyidi**
için kullanılacaktır.

Dil modeli eğitilmediği için 700 olayın tamamında değerlendirilir; klasik
yöntemlerle karşılaştırma, her olayın tam bir kez test edildiği CV katları
üzerinden yapılır.

### 7.5 O3 ölçütü hakkında yapısal uyarı

O3 (desen boşluğu) temel çizgi kural listesine dayanır. Desen eşleşmeyen bir
mesajı temel çizgi zaten `diger` olarak sınıflar. Dolayısıyla O3, temel
çizginin hatasıyla **yapısal olarak ilişkilidir** ve "temel çizgi zor
mesajlarda daha kötü" bulgusu kısmen tanım gereğidir.

Sonuç: temel çizginin zorluk kırılımı **betimsel** olarak sunulacak, nedensel
bir iddiaya dönüştürülmeyecektir. Dil modeli bu desenleri kullanmadığı için
modelin zorluk kırılımı bu sorundan etkilenmez. Bu uyarı tez ve makale
metnine aynen alınacaktır.

---

## 8. Karar tablosu — sonuçtan bağımsız, bağlayıcı

| Sonuç | Kurulacak cümle | Tezde/makalede etki |
|---|---|---|
| Dil modelinin Macro F1'i, en iyi klasik yöntemin GA üst sınırının üstünde | "Dil modeli katmanı, karşılaştırılabilir eğitim bütçesinde de klasik yöntemleri geçmektedir." | RQ2 yanıtı güçlenir; 81 örnek kısıtı şerhi kalkar |
| GA'lar örtüşüyor | "İki yaklaşım bu korpusta ayırt edilememektedir." | RQ2 yanıtı "karşılaştırılabilir"e zayıflar |
| Bir klasik yöntem dil modelini geçiyor | "Yeterli etiketli veri bulunduğunda klasik yöntem bu görevde dil modelini geçmektedir." | **RQ2'nin tezdeki yanıtı revize edilir** |

Son satır bu ön kaydın asıl sınavıdır: sonuç beklentimizin tersine çıkarsa
cümle yine kurulacaktır.

### 8.1 Kurulmayacak cümleler

Sonuç ne olursa olsun aşağıdaki cümleler kurulmayacaktır:

1. "Model insan seviyesindedir" — bu deneyde insan tavanı ölçülmemektedir.
2. Mühürlü 105 olaylık test bölmesinden **sınıf bazlı** iddia (§7.4, güç yetersiz).
3. "Temel çizgi zor mesajlarda kötüdür" biçiminde nedensel iddia (§7.5).
4. Korpusun gerçek işletme trafiğini temsil ettiği iması (§1.1, §9).
5. Ön çalışmanın %97,5'i ile Deney 5 doğruluğunun aynı sayı olduğu iması —
   iki korpusun dağılımı farklıdır, sayılar ayrı raporlanır.

---

## 9. Geçerlilik tehditleri

1. **Korpus sentetiktir.** Gerçek işletme kayıtlarını temsil etmez. Makalede
   açıkça belirtilecektir (danışman şartı).
2. **Üretimde yapay zekâ desteği kullanılmıştır.** Tohum mesajlar insan
   yazımıdır, varyantlar model desteğiyle üretilmiştir. Etiketlerin bağımsız
   doğrulaması (§6.1) bu tehdidi kısmen karşılar, tamamen ortadan kaldırmaz.
3. **Taksonomi sistemle birlikte tasarlanmıştır.** Yedi sınıf, yanıt üretim
   katmanının yapısından türemiştir; bağımsız bir kaynaktan alınmamıştır.
4. **Tek model sürümü.** `claude-haiku-5-5` ve donmuş istem v1.
5. **Tohum mesajlar tek kişinin kalemindendir.** Varyasyon eksenleri (§3.4)
   bunu kısmen dengeler; üslup çeşitliliği gerçek trafiğin altındadır.
6. **Zorluk kolay/orta ayrımı yargıya dayanır.** §6.2 ile denetlenir, ortadan
   kaldırılmaz.
7. **O5 ölçütünün kelime listesi kalibre edilmemiştir.** Tohum yazımı
   sırasında ölçüldü: O5 listesindeki 17 terimden **dokuzu** (`yoksa`,
   `degil`, `olmazsa`, `olmasin`, `gerekmiyor`, `istemem`, `istemedim`,
   `almayacagim`, `yenilemeyecegim`) ön çalışma korpusunda **hiç geçmiyor**,
   yani listeye sezgiyle konmuş ve hiç doğrulanmamıştır. İki terim zayıf
   ayırt edicidir (`gelemeyecegim` %33 zor, `yerine` %0). Ayrıca
   `gelemiyorum`, `gelemeyecegim` ve `gelmeyecegim` temel çizgi desen
   listesinde de bulunduğundan O5 bu mesajları ikinci kez saymaktadır.

   O5, ön çalışmanın 281 olayında yalnızca 11 kez tetiklendiği için bu zayıflık
   kalibrasyon sırasında görünmemiştir. Daha uzun ve daha doğal yazılmış
   mesajlarda `degil`, `yoksa`, `sadece` gibi sıradan Türkçe yapılara denk
   gelerek fazla tetiklenmektedir: tohum kümesinde 6 mesaj bu nedenle
   `standart` yerine `zor` bandına düşmüştür.

   **Liste düzeltilmemiştir.** Cetvel §4.5'te dondurulmuştur ve veriye bakıp
   ikinci kez değiştirmek, ön kaydın engellemek için var olduğu davranıştır.
   Ölçütün tanım gereği bağlayıcı olmasının sonucu kabul edilmiş, zayıflık
   burada beyan edilmiştir. Makale metnine aynen alınacaktır.

---

## 10. Sapma politikası

Bu belgeden her sapma, `docs/deney5-sonuclari.md` içinde "Ön kayıttan
sapmalar" başlığı altında numaralandırılarak, gerekçesiyle ve sapmanın
sonuca etkisiyle birlikte kaydedilecektir. Deney 3'te yedi sapma bu biçimde
kaydedilmiştir.

Sapma kaydı olmadan değiştirilemeyecek değerler: sınıf hedefleri (§3.1),
zorluk eşiği (§4.1), yakın-tekrar eşiği (§5.3), bölme oranı ve tohumu (§7.1),
hiperparametreler (§7.2), karar tablosu (§8).

---

## 11. Yürütme adımları

| # | Adım | Çıktı | Durum |
|---|---|---|---|
| 1 | Zorluk cetveli ve kalibrasyonu | `scripts/zorluk_puanla.py` | ✅ tamam |
| 2 | Bu ön kaydın commit'i | — | ✅ tamam |
| 3 | Tohum mesajların yazımı (140) | `tests/deney5/tohum.tsv` | ✅ tamam |
| 4 | Üretim isteminin kaydı | `tests/deney5/uretim-istemi.md` | ✅ tamam |
| 5 | Genişletme (700) | `tests/deney5/korpus-700.tsv` | ✅ tamam |
| 6 | Ayıklama ve kota denetimi (11/11 denetim) | `tests/deney5/korpus-700.tsv` | ✅ tamam |
| 7 | Etiket doğrulaması (105 olay, 2 değerlendirici) | `tests/deney5/dogrulama/` | 🟡 form hazır, yanıt bekliyor |
| 8 | Zorluk doğrulaması (60 olay, 1 değerlendirici) | `tests/deney5/dogrulama/` | 🟡 form hazır, yanıt bekliyor |
| 9 | Katmanlı bölme (grup bazlı, §7.1.1) | `tests/deney5/bolme.json` | ✅ tamam |
| 10 | Klasik yöntem koşuları | `tests/deney5/ml-sonuclar.json` | ✅ tamam |
| 11 | Dil modeli koşusu | `tests/deney5/model-tahminler.tsv` | ⬜ |
| 12 | Metrik hesabı | `tests/deney5/sonuclar.json` | ⬜ |
| 13 | Şekiller | `analysis/sekil-8..10.*` | ⬜ |
| 14 | Sonuç belgesi ve sapma kaydı | `docs/deney5-sonuclari.md` | ⬜ |

Adım 7 ve 8, değerlendirici yanıtı beklerken 9–11'in başlamasını engellemez;
ancak §6.3 eşiği karşılanmazsa sonuçlar yayımlanmaz.
