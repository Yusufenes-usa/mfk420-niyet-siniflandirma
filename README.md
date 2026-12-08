# Türkçe müşteri mesajlarında niyet sınıflandırma — ölçeklendirilmiş korpus deneyi

Bu depo, İstanbul Gedik Üniversitesi Bilgisayar Mühendisliği bitirme projesinden
üretilen makalenin veri ve analiz dosyalarını içerir. Konusu, bir spor salonu
için kurulan n8n tabanlı CRM otomasyonundaki büyük dil modeli sınıflandırıcısının
yedi niyet sınıfında, kural tabanlı bir çözüm ve beş klasik makine öğrenmesi
yöntemiyle aynı korpus üzerinde karşılaştırılmasıdır.

Yazar: Yusuf Enes Öztürk · Danışman: Dr. Öğr. Üyesi Turgut Pura

**Veri sentetiktir ve gerçek kişi verisi içermez.** Tohum mesajları araştırmacı
yazmış, varyantlar bu tohumlardan dil modeli desteğiyle türetilmiştir.

## İçerik

| Yol | İçerik |
|---|---|
| `docs/deney5-on-kayit.md` | Ön kayıt: hipotezler (H1–H4), ölçütler, bağlayıcı karar tablosu, kurulmayacak cümleler |
| `docs/deney5-sonuclari.md` | Sonuç raporu, ön kayıttan sapmalar dâhil |
| `docs/istem-v1.md` | Sınıflandırıcının dondurulmuş istemi ve yedi sınıfın tanımı |
| `tests/deney5/tohum.tsv` | 140 tohum mesaj (araştırmacı yazımı) |
| `tests/deney5/korpus-700.tsv` | 700 olaylık korpus (140 tohum + 560 varyant) |
| `tests/deney5/uretim-istemi.md` | Varyant üretim protokolü |
| `tests/deney5/bolme.json` | Grup bazlı 70/15/15 bölme (490 / 105 / 105) |
| `tests/deney5/model-tahminler.tsv` | Dil modelinin 700 tahmini ve beyan ettiği güven |
| `tests/deney5/sonuclar.json`, `ml-sonuclar.json` | Bütün metrikler ve güven aralıkları |
| `tests/deney5/*.json` (diğer) | Betimsel analizler: eşli tablo, zorluk bantları, O6 duyarlılığı, tohum–varyant karşılaştırması, `uyelik_sorgu` hataları, eylem sınıfları karışması |
| `tests/deney5/guvenilirlik-diyagrami.json`, `risk-kapsam.json`, `teknik-hata-duyarlilik.json`, `icice-cv-sonuclar.json` | Danışman geri bildirimiyle eklenen dört ek analiz (ön kayıt dışı, betimsel): güvenilirlik diyagramı, risk–kapsam eğrisi, teknik hatalı olayın duyarlılığı, iç içe çapraz doğrulama |
| `tests/deney5/olcum-*.{csv,json}` | Parti düzeyinde süre, token ve maliyet kaydı |
| `tests/deney5/dogrulama/` | Bağımsız doğrulama örneklemleri, formlar ve ham yanıtlar |
| `tests/temel-cizgi/tahminler-dondurulmus.tsv` | Ön çalışmanın 200 olaylık kümesinde model ve kural tabanlı çözümün tahminleri |
| `db/003_test_kumesi.sql`, `db/006_sert_vakalar.sql` | Ön çalışmanın 281 olayı (geliştirme ve dondurulmuş küme) |
| `db/015_*.sql`, `db/016_*.sql` | Korpusun canlı sisteme beslenmesi ve tahminlerin okunması |
| `scripts/` | Zorluk cetveli, kural tabanlı çözüm, bölme, klasik yöntemler, metrikler, κ hesapları ve şekiller |
| `analysis/` | Makalenin şekilleri ve deney akış şeması |

**Değerlendirici adları.** Doğrulama dosyalarındaki `B` ve `C`, makalede D1 ve
D2 olarak anılır. Yanıtlar anonimdir; dosyalarda yalnızca harf ve zaman damgası
vardır.

## Ön kayıt zinciri

Ön kayıt belgesi veri üretilmeden önce işlenmiştir. Sürüm geçmişindeki sıra
(UTC):

| Adım | Commit | Tarih |
|---|---|---|
| Ön kayıt ve zorluk cetveli | `dac5897` | 27.11.2026 10:55 |
| Tohum dosyası iskeleti | `5378a96` | 27.11.2026 10:58 |
| 140 tohum mesajı yazıldı | `37d6f89` | 27.11.2026 14:33 |
| 700 olaylık korpus | `a67c90b` | 27.11.2026 14:54 |
| Grup bazlı bölme | `c8b1c9a` | 27.11.2026 15:00 |
| κ hesap betiği (yanıtlardan önce) | `aa6b925` | 27.11.2026 15:40 |
| Dil modeli tahminleri | `d308b14` | 27.11.2026 15:47 |
| Zorluk formu yanıtları | `a1413a6` | 28.11.2026 21:41 |
| Etiket formu yanıtları | `aebd6df` | 29.11.2026 05:57 |

İskelet commit'i (`5378a96`) 140 satırın `olay_id`, `sinif`, `hedef_zorluk` ve
eksen kolonlarını içerir; `metin` kolonu boştur. Tohum mesajlarının kendisi
`37d6f89` ile yazılmıştır. İkisi de korpus üretiminden (`a67c90b`) öncedir.

Bu depo, araştırmanın gizli tutulan ana deposundan yalnızca bu depodaki yollar
süzülerek türetilmiştir. Commit tarihleri ve sırası korunmuş, commit kimlikleri
yenilenmiştir.

## Yazarlık

Bütün commit'lerin yazarı Yusuf Enes Öztürk'tür. Analiz betikleri, belgeler ve
sürüm kayıtları Anthropic'in Claude modeliyle birlikte hazırlanmıştır; bu
katkı her commit mesajının sonundaki `Co-Authored-By: Claude` satırıyla
belirtilmiştir. Korpustaki 560 varyant Claude Opus 5 ile türetilmiş, 140 tohum
mesaj araştırmacı tarafından üretken model kullanılmadan yazılmıştır;
sınıflandırıcı `claude-haiku-5-5` modelidir.

## Yeniden üretim

Gereken: Python 3, `numpy`, `scikit-learn`. Bütün rastgele adımlarda tohum 42,
güven aralıklarında 10 000 tekrarlı yeniden örnekleme kullanılır.

```bash
python3 scripts/deney5_ml.py --kesifsel           # beş klasik yöntem + kural tabanlı çözüm
python3 scripts/deney5_metrik.py                  # dil modeli metrikleri, kalibrasyon, eşik taraması
python3 scripts/deney5_kappa.py --yalnizca etiket # etiket uyumu (ön kayıtlı betik)
python3 scripts/deney5_zorluk_uyum_bc.py          # kolay/orta uyumu
python3 scripts/deney5_esli_temel.py
python3 scripts/deney5_eylem_karisma.py
python3 scripts/deney5_zorluk_ga.py
python3 scripts/deney5_o6_duyarlilik.py
python3 scripts/deney5_kesifsel_kaynak.py
python3 scripts/deney5_uyelik_hata.py
python3 scripts/deney5_olcum_ozet.py
python3 scripts/makale_hakem_analizleri.py        # ek analizler: güvenilirlik diyagramı, risk–kapsam, teknik hata duyarlılığı
python3 scripts/makale_icice_cv.py                # ek analiz: iç içe grup bazlı çapraz doğrulama (dış 5 / iç 3 kat)
```

Bu komutlar 29 Kasım 2026'da Python 3.13, scikit-learn 1.9.1 ve numpy 2.5.3 ile
çalıştırılmış; `tests/deney5/` altındaki sonuç dosyalarını birebir aynı
üretmiştir. Son iki komut 8 Aralık 2026'da eklenmiştir ve aynı biçimde birebir
yeniden üretilmiştir; ikisi de ön kayıt dışıdır, manşet sonucu, eşiği, zorluk
cetvelini ve referans etiketleri değiştirmez.

## Yeniden üretilemeyen adımlar

- **Varyant üretimi** bir sohbet oturumunda yapılmıştır; bit düzeyinde yeniden
  üretilemez. Üretim protokolü `tests/deney5/uretim-istemi.md` içindedir.
- **Dil modeli koşusu** canlı API çağrısıdır; tahminler
  `tests/deney5/model-tahminler.tsv` dosyasında saklanır ve metrikler bu
  dosyadan hesaplanır.
- **Korpus denetiminin 11. kontrolü** ve zorluk cetvelinin kalibrasyon raporu,
  ön çalışmanın 281 olayını JSON olarak bekler. Bu olaylar
  `db/003_test_kumesi.sql` ve `db/006_sert_vakalar.sql` içindedir.

## Kapsam dışı

İş akışı tanımları bu depoda yoktur, çünkü işletmeye ait kimlik bilgileri
taşırlar. Sistem testleri (hata enjeksiyonu, eşzamanlılık) ve ön çalışmanın
etiketleyiciler arası uyum ölçümü de bu deponun kapsamı dışındadır; sonuçları
makalede raporlanmıştır.

## Lisans

- **Kod** (`scripts/`): MIT Lisansı, `LICENSE` dosyası.
- **Veri, belgeler ve şekiller** (`tests/`, `db/`, `docs/`, `analysis/`):
  [Creative Commons Atıf 4.0 Uluslararası (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.tr).
  Kullanırken makaleye ve bu depoya atıf yapınız.
