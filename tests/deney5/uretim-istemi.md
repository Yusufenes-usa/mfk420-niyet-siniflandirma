# Deney 5 — Üretim İstemi ve Protokolü

**Durum:** Üretimden önce commit edilmiştir. Bu noktadan sonra değiştirilmez.
**Tarih:** 27 Kasım 2026
**Dayanak:** `docs/deney5-on-kayit.md` §3.3.1, §3.4, §5.2

> Danışman izni (27 Kasım 2026): *"Mesajları araştırmacı olarak sen
> oluşturabilirsin, ayrıca yapay zekadan alternatif ifadeler üretmek için
> yararlanabilirsin. Ancak oluşturulan mesajların doğruluğunu ve sınıf
> etiketlerini bağımsız değerlendiricilerle kontrol etmen gerekir."**

---

## 1. İnsan ve model katkısının ayrımı

| Katman | Kaynak | Adet | Pay |
|---|---|---|---|
| Tohum mesajlar | Tez sahibi, elle yazılmış | 140 | %20 |
| Varyantlar | Dil modeli, tohumlardan türetilmiş | 560 | %80 |
| **Toplam korpus** | | **700** | |

Her tohumdan 4 varyant üretilir: 140 × 5 = 700. Tohumlar korpusun içinde
kalır, atılmaz.

Etiketler **tohumdan devralınır**; model etiket üretmez. Bir varyant tohumunun
sınıfını değiştiriyorsa varyant reddedilir, yeniden üretilir.

## 2. Üretici model

**Claude Opus 5** (`claude-opus-5`), bu oturum içinde.

**Yeniden üretilebilirlik sınırı — beyan.** Üretim, sabit bir istemle API
üzerinden betikle değil, oturum içinde yapılmıştır. Dolayısıyla üretim süreci
bit düzeyinde yeniden üretilebilir **değildir**. Buna karşılık:

- Üretimi yöneten kısıtların tamamı bu belgede yazılıdır ve üretimden önce
  commit edilmiştir.
- Üretilen korpus (`korpus-700.tsv`) dondurulur ve commit edilir; çıktı
  denetlenebilir.
- Üretimden **sonraki** her adım betiklerle tamamen yeniden üretilebilirdir:
  yakın-tekrar temizliği, zorluk puanlaması, katmanlı bölme (tohum 42),
  model koşuları, metrik hesabı.

Bu sınırlılık makalede açıkça belirtilecektir. Elle derlenen korpuslarda da
durum aynıdır: süreç değil, ürün denetlenir.

## 3. Varyant üretim kuralları

### 3.1 Beş varyasyon ekseni (ön kayıt §3.4)

Her tohumun 4 varyantı aşağıdaki eksenlerde dağıtılır. Tek eksende üretim
yasaktır.

1. **Resmiyet** — resmi / günlük / kaba-kısa
2. **Uzunluk** — kısaltma veya genişletme (§3.2'deki hedefe tabi)
3. **Yazım sapması** — doğru yazım / noktalama eksikliği / ASCII indirgeme / harf düşürme
4. **Ek bağlam** — çıplak soru / gerekçe veya durum eklenmiş
5. **Kanal üslubu** — selamlama var/yok

### 3.2 Uzunluk hedefi — bağlayıcı

Ön çalışma korpusu 5,1 sözcük ortalamasındadır; tohumlar 9,5. Korpus
ortalaması **6,5 sözcüğü aşmayacaktır.**

Hesap: 700 × 6,5 = 4.550 sözcük bütçesi. Tohumlar 140 × 9,5 = 1.330 tüketir.
Kalan 560 varyant için ortalama **≤ 5,75 sözcük**.

Sonuç: varyantların çoğunluğu tohumundan **kısa** olacaktır. Her sınıfta
3 sözcük veya daha kısa **en az 10 olay** bulunacaktır.

### 3.3 Sınıf arası karıştırılabilirlik — bağlayıcı

Tohum kümesinde sınıf arası karakter 3-gram kosinüs benzerliği 0,60'ı aşan
hiçbir çift yoktur. Sınıfların sözcük düzeyinde tamamen ayrışması yöntemler
arasındaki farkı gizler.

Her sınıf çifti için **en az bir karıştırılabilir olay** üretilecektir: aynı
sözcükleri taşıyıp farklı sınıfa ait mesajlar. Örnek yapı: "ne kadar kaldı"
hem süre (`uyelik_sorgu`) hem tutar (`odeme`) sorusu olabilir.

Bu olaylar yakın-tekrar temizliğinde **silinmez** — temizlik yalnızca sınıf
içinde uygulanır (ön kayıt §5.3).

### 3.4 Yasaklar

1. **Emoji kullanılmaz.** Sistem emoji işlemiyor.
2. **Geliştirme kümesinden (81 olay) metin taşınmaz.** Temel çizgi desenleri
   o küme üzerinde yazıldığı için taşıma temel çizgiye avantaj verir ve
   karşılaştırmayı bozar.
3. **Dondurulmuş kümeden (200 olay) metin taşınmaz.** O küme ayrı bir
   değerlendirme kümesi olarak korunur; sızıntı iki kümeyi karşılaştırılamaz
   hale getirir.
4. **Gerçek kişi adı, telefon, adres, IBAN veya kart bilgisi yazılmaz.**
   Eğitmen adı gerekiyorsa uydurma ad kullanılır.
5. **Sınıf etiketi değiştirilmez.** Varyant tohumun sınıfında kalır.
6. **Sınıf içi yakın tekrar üretilmez.** Eşik 0,85; aşan çiftler ayıklamada
   silinir ve yerine yenisi üretilir.

## 4. Üretim isteminin metni

Aşağıdaki metin, her sınıf için ayrı ayrı uygulanır. `{SINIF}`, `{TOHUM}` ve
`{DURUM}` yerine ilgili değerler konur.

```
Aşağıdaki tohum mesaj, bir spor salonu CRM sisteminin müşteri mesajı
sınıflandırma korpusuna aittir.

Sınıf: {SINIF}
Müşteri durumu: {DURUM}
Tohum mesaj: {TOHUM}

Bu tohumdan 4 varyant üret. Kurallar:

1. Dördünün de doğru sınıfı {SINIF} olmak zorunda. Sınıfı değiştiren
   varyant üretme.
2. Aynı müşteri durumunu anlat, ama farklı sözcüklerle. Tohumdaki
   fiili ve ismi tekrar kullanmaktan kaçın.
3. Uzunluk: varyantların ortalaması 5-6 sözcük olsun. En az biri
   3 sözcük veya daha kısa olsun.
4. Varyantları şu eksenlerde dağıt: biri resmi ve kurallı yazımlı,
   biri günlük dilde, biri küçük harf ve noktalamasız, biri yazım
   hatalı veya Türkçe harfleri ASCII yazılmış.
5. Emoji kullanma. Gerçek kişi adı, telefon, adres, IBAN, kart
   bilgisi yazma.
6. Her varyant birbirinden ve tohumdan belirgin biçimde farklı olsun.

Yalnızca dört satır döndür, her satırda bir varyant, numara veya
açıklama ekleme.
```

## 5. Üretim sonrası zorunlu denetimler

Üretim tamamlandığında `scripts/deney5_korpus_denetle.py` çalıştırılır ve
aşağıdakilerin tamamı geçmek zorundadır. Geçmeyen hücre için varyant yeniden
üretilir.

| # | Denetim | Eşik |
|---|---|---|
| 1 | Sınıf başına olay sayısı | tam 100 |
| 2 | Toplam | tam 700 |
| 3 | Sınıf içi yakın tekrar | 0 çift (kosinüs ≥ 0,85) |
| 4 | Birebir kopya | yok |
| 5 | Sözcük çeşitliliği | hiçbir kök sınıfın > %50'sinde |
| 6 | Korpus ortalama uzunluk | ≤ 6,5 sözcük |
| 7 | Sınıf başına ≤ 3 sözcüklük olay | ≥ 10 |
| 8 | Her sınıfta üç zorluk bandı | her bandda ≥ 1, kota §3.3 toleransında |
| 9 | Sınıf arası karıştırılabilir çift | her sınıf çifti için ≥ 1 |
| 10 | Emoji | yok |
| 11 | Geliştirme/dondurulmuş kümeyle kesişim | 0 metin |

Denetim çıktısı `docs/deney5-sonuclari.md` içine aynen alınır.
