-- =====================================================================
-- 006_sert_vakalar.sql
-- Gelistirme kumesine 21 sert vaka eklenmesi.
--
-- Bu mesajlar tez sahibi tarafindan kendi ifadeleriyle yazilmistir;
-- uretken model tarafindan uretilmemistir. Amac, sentetik veri kumesinin
-- dongusellik elestirisine karsi bagimsiz bir dogrulama katmani saglamak
-- ve guven esigi mekanizmasinin olculebilmesi icin esik alti ornekler
-- uretmektir.
--
-- ETIKETLEME KURALLARI (tez metnine aynen alinacak):
--   K1  Cok niyetlilik: Bir mesajda birden fazla niyet varsa is akisi
--       tetikleyen (eylem gerektiren) niyet secilir. Ikisi de bilgi
--       sorgusuysa ilk gecen secilir.
--   K2  uyelik_sorgu: Uyelik durumu, suresi, dondurma, yenileme ve
--       uyelik/paket turleri. Hem kisisel hem genel sorular.
--   K3  program_bilgi: Yalnizca ders programi, ders icerikleri ve
--       salonun calisma saatleri. Tesis olanaklari (dus, otopark,
--       dolap), kayip esya, is basvurusu ve sikayetler diger'dir.
--
-- Calistirma yeri: Supabase Studio -> SQL Editor
-- Yeniden calistirilabilir: once ilgili satirlari siler.
-- =====================================================================

-- DIKKAT: 'GEL-06%' gibi bir desen GEL-060'i da kapsar ve mevcut kumeden
-- bir olayi siler. Bu yuzden desen degil acik araliq kullanilir.
delete from public.messages where olay_id between 'GEL-061' and 'GEL-081';
delete from public.events   where id      between 'GEL-061' and 'GEL-081';

-- ---------------------------------------------------------------------
-- Olaylar
-- ---------------------------------------------------------------------
insert into public.events (id, tur, veri, kume, beklenen) values

-- 1) Cok niyetli --------------------------------------------------------
('GEL-061','gelen_mesaj',
 jsonb_build_object('metin','fiyatlar nasıl bide yarın akşam 7ye ders yazabilir miz',
                    'zorluk','zor','kategori','cok_niyetli'),
 'gelistirme', jsonb_build_object('niyet','randevu_talebi')),

('GEL-062','gelen_mesaj',
 jsonb_build_object('metin','slm salon kaça kadar açık bide deneme dersi ücretsiz mi',
                    'zorluk','zor','kategori','cok_niyetli'),
 'gelistirme', jsonb_build_object('niyet','program_bilgi')),

('GEL-063','gelen_mesaj',
 jsonb_build_object('metin','pt paketleri ne kadar online üyelik de yapıyor musunuz',
                    'zorluk','zor','kategori','cok_niyetli'),
 'gelistirme', jsonb_build_object('niyet','fiyat_sorgu')),

-- 2) Yazim hatasi / kisaltma -------------------------------------------
('GEL-064','gelen_mesaj',
 jsonb_build_object('metin','mrb yarin bos yrr varmi 8de',
                    'zorluk','orta','kategori','yazim_hatasi'),
 'gelistirme', jsonb_build_object('niyet','randevu_talebi')),

('GEL-065','gelen_mesaj',
 jsonb_build_object('metin','üylelik dondrma nasıl oluoo',
                    'zorluk','orta','kategori','yazim_hatasi'),
 'gelistirme', jsonb_build_object('niyet','uyelik_sorgu')),

('GEL-066','gelen_mesaj',
 jsonb_build_object('metin','fiyat bilfisi alablrmym acaba tskler',
                    'zorluk','orta','kategori','yazim_hatasi'),
 'gelistirme', jsonb_build_object('niyet','fiyat_sorgu')),

-- 3) Dolayli talep ------------------------------------------------------
('GEL-067','gelen_mesaj',
 jsonb_build_object('metin','bugün akşam salonda çok sıra oluyor mu',
                    'zorluk','zor','kategori','dolayli_talep'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-068','gelen_mesaj',
 jsonb_build_object('metin','hocam sizde reformerdan sonra duş imkanı var mıydı',
                    'zorluk','zor','kategori','dolayli_talep'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-069','gelen_mesaj',
 jsonb_build_object('metin','grup dersleri dolu mu geçiyor genelde',
                    'zorluk','zor','kategori','dolayli_talep'),
 'gelistirme', jsonb_build_object('niyet','program_bilgi')),

-- 4) Olumsuzlama --------------------------------------------------------
('GEL-070','gelen_mesaj',
 jsonb_build_object('metin','PT istemiyorum sadece serbest ağırlık alanını kullanıcam fiyat ne olur',
                    'zorluk','zor','kategori','olumsuzlama'),
 'gelistirme', jsonb_build_object('niyet','fiyat_sorgu')),

('GEL-071','gelen_mesaj',
 jsonb_build_object('metin','üyeliğimi uzatmayacağım bu ay sonu bitince kalsın şimdilik',
                    'zorluk','zor','kategori','olumsuzlama'),
 'gelistirme', jsonb_build_object('niyet','uyelik_sorgu')),

('GEL-072','gelen_mesaj',
 jsonb_build_object('metin','diyetisyen desteği almak istemiyorum sadece stüdyo paketi var mı',
                    'zorluk','zor','kategori','olumsuzlama'),
 'gelistirme', jsonb_build_object('niyet','uyelik_sorgu')),

-- 5) Kapsam disi --------------------------------------------------------
('GEL-073','gelen_mesaj',
 jsonb_build_object('metin','salonda unuttuğum mat duruyor mu acaba yeşil renkli',
                    'zorluk','orta','kategori','kapsam_disi'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-074','gelen_mesaj',
 jsonb_build_object('metin','konum atar mısınız otoparkınız var mı yakınlarda',
                    'zorluk','orta','kategori','kapsam_disi'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-075','gelen_mesaj',
 jsonb_build_object('metin','part time antrenör alımınız devam ediyor mu cv atacaktım',
                    'zorluk','orta','kategori','kapsam_disi'),
 'gelistirme', jsonb_build_object('niyet','diger')),

-- 6) Sikayet / duygusal -------------------------------------------------
('GEL-076','gelen_mesaj',
 jsonb_build_object('metin','15 dakikadır kapıdayım kimse bakmıyor kilitli mi salon',
                    'zorluk','zor','kategori','sikayet'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-077','gelen_mesaj',
 jsonb_build_object('metin','hocam sürekli ders iptal ediliyor böyle devam edecekse devam etmeyelim',
                    'zorluk','zor','kategori','sikayet'),
 'gelistirme', jsonb_build_object('niyet','diger')),

('GEL-078','gelen_mesaj',
 jsonb_build_object('metin','soyunma odaları yine çok kirliydi bugün ilgilenir misiniz lütfen',
                    'zorluk','orta','kategori','sikayet'),
 'gelistirme', jsonb_build_object('niyet','diger')),

-- 7) Cok kisa / baglamsiz -----------------------------------------------
('GEL-079','gelen_mesaj',
 jsonb_build_object('metin','fiyat bilgisi',
                    'zorluk','kolay','kategori','cok_kisa'),
 'gelistirme', jsonb_build_object('niyet','fiyat_sorgu')),

('GEL-080','gelen_mesaj',
 jsonb_build_object('metin','yarın 8 deneme',
                    'zorluk','zor','kategori','cok_kisa'),
 'gelistirme', jsonb_build_object('niyet','randevu_talebi')),

('GEL-081','gelen_mesaj',
 jsonb_build_object('metin','reformer boş mu',
                    'zorluk','zor','kategori','cok_kisa'),
 'gelistirme', jsonb_build_object('niyet','randevu_talebi'));

-- ---------------------------------------------------------------------
-- Mesajlar
-- Her olaya karsilik gelen bir gelen mesaj satiri. niyet bos birakilir;
-- WF-03 bu satirlari secip siniflandirir.
-- ---------------------------------------------------------------------
insert into public.messages (olay_id, musteri_id, kanal, yon, metin, alinma_zamani)
select e.id, null, 'web', 'gelen', e.veri->>'metin', now()
from public.events e
where e.id like 'GEL-0%'
  and e.kume = 'gelistirme'
  and e.id > 'GEL-060';

-- ---------------------------------------------------------------------
-- Dogrulama
-- ---------------------------------------------------------------------
select e.veri->>'kategori' as kategori,
       count(*)            as adet,
       string_agg(distinct e.beklenen->>'niyet', ', ') as siniflar
from public.events e
where e.kume = 'gelistirme' and e.id > 'GEL-060'
group by 1
order by 1;

select e.beklenen->>'niyet' as sinif, count(*) as adet
from public.events e
where e.kume = 'gelistirme'
group by 1
order by 2 desc;
