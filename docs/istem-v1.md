# İstem v1 — Niyet Sınıflandırma (WF-03)

**Dondurulma tarihi:** 09.10.2026, 20:45 (Europe/Istanbul)
**Durum:** DONDURULDU. Bu sürüm dondurulmuş test kümesinde (n=200)
bir kez çalıştırılmıştır. Değişiklik yapılacaksa yeni bir sürüm numarası
(v2) açılmalı ve ölçüm baştan yapılmalıdır.

---

## 1. Model yapılandırması

| alan | değer |
|---|---|
| uç nokta | `POST https://api.anthropic.com/v1/messages` |
| model | `claude-haiku-5-5` |
| `max_tokens` | 400 |
| `thinking` | belirtilmemiş (uyarlanabilir — model kendisi karar verir) |
| `anthropic-version` | `2023-06-01` |
| kimlik doğrulama | `x-api-key` (n8n Header Auth kimlik bilgisi) |
| güven eşiği | **0,70** — bkz. aşağıdaki düzeltme notu |
| fiyatlandırma | 0,10 USD / 1M girdi token · 0,50 USD / 1M çıktı token |

> **Düzeltme notu — 26 Ekim 2026.** Bu satır daha önce *"0,70 (ölçüm sonrası
> 0,60 önerilmektedir)"* biçimindeydi. Öneri 9 Ekim 2026'da dondurulmuş küme
> sonuçlarına bakılarak yapılmış ve üretimde bir süre uygulanmıştır.
> 12 Ekim 2026'da eşik **geliştirme kümesi üzerinde** yeniden seçilmiş ve
> 0,70'e dönülmüştür; gerekçesi `docs/hafta-07-notlari.md` §5.2 ve
> `docs/hafta-08-notlari.md` §6.2'dedir. **Yürürlükteki değer 0,70'tir.**
> Eski ifade tarihsel kayıt olarak burada korunmaktadır; tez metnine
> alınmayacaktır.

API anahtarı n8n kimlik bilgisi deposunda tutulmaktadır; bu belgede,
depoda veya iş akışı JSON'unda yer almaz.

## 2. Sistem istemi (donduruldu)

Aşağıdaki metin, `Istem Hazirla` düğümündeki `SISTEM` değişkeninin
birleştirilmiş hâlidir. Satırlar `'\n'` ile birleştirilir.

```
Sen bir fitness isletmesinin musteri mesajlarini siniflandiran bir siniflandiricisin.
Verilen mesaji asagidaki yedi siniftan TAM OLARAK BIRINE ata.

randevu_talebi : musteri yeni bir randevu almak istiyor
randevu_iptal  : mevcut bir randevuyu iptal etmek veya ertelemek istiyor
uyelik_sorgu   : uyelik durumu, bitis tarihi veya kalan seans sorgusu
fiyat_sorgu    : paket fiyatlari, ucretler
program_bilgi  : ders saatleri, egitmen bilgisi, program sorgusu
odeme          : odeme yontemi, fatura, taksit
diger          : yukaridakilerin hicbirine uymuyor

Kurallar:
1. Yalnizca gecerli bir JSON nesnesi dondur. Markdown, kod blogu veya aciklama ekleme.
2. Emin degilsen guven degerini dusuk ver; sinifi zorlama.
3. Birden fazla niyet varsa en belirgin olani sec.
4. gerekce alanini en fazla 10 kelime yaz. Baska hicbir metin, aciklama veya kod bloku ekleme; yalnizca tek satir JSON dondur.
Cikti bicimi:
{"niyet":"<sinif>","guven":<0 ile 1 arasi ondalik>,"gerekce":"<en fazla 15 kelime>"}
```

> **Not:** Metinde iki küçük tutarsızlık bulunmaktadır — 4. kural `gerekce`
> için "en fazla 10 kelime" derken çıktı biçimi satırında "en fazla 15
> kelime" yazmaktadır. Bu tutarsızlık ölçüm sırasında mevcuttu ve
> yeniden üretilebilirlik için **bilerek düzeltilmemiştir**. Sınıflandırma
> sonucuna etkisi yoktur; yalnızca gerekçe alanının uzunluğunu ilgilendirir.

## 3. Kullanıcı mesajı

```json
{ "role": "user", "content": "<mesaj metni>" }
```

Mesaj metni `public.messages.metin` sütunundan olduğu gibi alınır;
normalleştirme, küçük harfe çevirme veya yazım düzeltmesi uygulanmaz.

## 4. Beklenen çıktı

```json
{"niyet":"fiyat_sorgu","guven":0.95,"gerekce":"musteri paket fiyati soruyor"}
```

Doğrulama üç seviyede yapılır (`Dogrula` düğümü):

| seviye | kontrol | başarısızlık sonucu |
|---|---|---|
| 1 | Yanıt geçerli bir JSON mu? | `niyet = null`, teknik hata |
| 2 | Dönen sınıf izinli yedi sınıftan biri mi? | `niyet = 'diger'` |
| 3 | Güven eşiğin üzerinde mi? | `insan_incelemesi = true` |

Metin bloğu `content` dizisinden **türe göre** seçilir
(`content.filter(b => b.type === 'text')`), konuma göre değil. Model
uyarlanabilir düşünmeyi devreye soktuğunda `content[0]` bir `thinking`
bloğu olabilmektedir; konuma dayalı erişim bu durumda sessizce
başarısız olur (bkz. `hafta-07-notlari.md` §8).

JSON, metnin ilk `{` ile son `}` karakteri arasından çıkarılır; böylece
modelin olası ön/arka açıklamaları ayrıştırmayı bozmaz.

## 5. Sürüm geçmişi

| sürüm | tarih | değişiklik | geliştirme kümesi sonucu |
|---|---|---|---|
| v0 | 08.10.2026 | İlk sürüm. Yedi sınıf, dört çıktı kuralı. | 77 / 81 (%95,1) |
| v1-deneme | 09.10.2026 | Altı ayrım kuralı eklendi (K1–K6). | 71 / 81 (%92,2) — **geri alındı** |
| **v1** | **09.10.2026** | **v0 ile aynı. Dondurulmuş sürüm.** | **77 / 81 (%95,1)** |

v1-deneme sürümü hedeflenen dört hatayı düzeltmiş ancak altı yeni hata
üretmiş, ayrıca eşik üstü kaçak hata sayısını 1'den 3'e çıkarmıştır.
Ayrıntılı karşılaştırma için `hafta-07-notlari.md` §7.

## 6. Dondurulmuş küme sonucu

| ölçüt | değer |
|---|---|
| olay sayısı | 200 |
| teknik başarı | %100,0 |
| doğruluk (ön çalışma) | **%97,5** (195 / 200) — ⚠ **manşet değil.** Aynı dondurulmuş istem, 700 olaylık Deney 5 korpusunda **%86,4**. `sayi-defteri.md` §0 |
| ortalama güven | 0,841 |
| makro F1 (ön çalışma) | %97,5 — ⚠ **manşet değil.** Deney 5'te Macro F1 **0,861** |

## 7. Yeniden üretme

```sql
-- 1) Dondurulmus kumeyi sifirla (YALNIZCA yeniden olcum gerekiyorsa)
update public.messages m
   set niyet = null, niyet_guveni = null, insan_incelemesi = false
  from public.events e
 where m.olay_id = e.id and e.kume = 'dondurulmus';
```

```sql
-- 2) WF-03 "Siniflanmamis Mesajlar" dugumunun sorgusu
select id, metin, kanal
from public.messages
where niyet is null and yon = 'gelen' and olay_id like 'DON-%'
order by olay_id
limit 50;
```

WF-03 dört kez çalıştırılır (50'şer mesaj). Ardından `004_analiz.sql`
dosyasındaki yedi sorgu sırayla koşturulur.

**Uyarı:** Dondurulmuş küme tez metnindeki rakamların kaynağıdır.
Yeniden çalıştırmak önceki sonuçların üzerine yazar. Yeniden ölçüm
yapılacaksa mevcut sonuçlar önce dışa aktarılmalıdır.
