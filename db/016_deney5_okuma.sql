-- =====================================================================
-- 016_deney5_okuma.sql
-- Deney 5 model sonuclarinin okunmasi.
--
-- Uc ayri sorgu vardir. Sirayla kullanilir:
--   A) ILERLEME     — kosu sirasinda, kac mesaj siniflandi
--   B) SAGLIK       — kosu bitince, beklenmeyen bir sey var mi
--   C) DISA AKTARMA — analiz icin TSV ciktisi, bana gonderilecek
--
-- Calistirma yeri: Supabase Studio -> SQL Editor
-- Hicbiri veri DEGISTIRMEZ; yalnizca okur.
-- =====================================================================


-- ---------------------------------------------------------------------
-- A) ILERLEME — kosu sirasinda birkac dakikada bir calistirilabilir
-- ---------------------------------------------------------------------
select count(*)                                    as toplam,
       count(niyet)                                as siniflandi,
       count(*) filter (where niyet is null)        as kalan,
       round(100.0 * count(niyet) / count(*), 1)    as yuzde
from public.messages
where olay_id like 'D5T-%' or olay_id like 'D5K-%';
-- beklenen bitis durumu: toplam 700, siniflandi 700, kalan 0


-- ---------------------------------------------------------------------
-- B) SAGLIK — kosu bitince bir kez
-- ---------------------------------------------------------------------
-- B1. Sinif dagilimi ve esik alti sayisi
select coalesce(niyet, '(siniflanmadi)')            as model_tahmini,
       count(*)                                     as adet,
       count(*) filter (where insan_incelemesi)      as insan_incelemesi,
       round(avg(niyet_guveni), 3)                   as ort_guven,
       min(niyet_guveni)                             as en_dusuk,
       max(niyet_guveni)                             as en_yuksek
from public.messages
where olay_id like 'D5T-%' or olay_id like 'D5K-%'
group by 1
order by 2 desc;

-- B2. Beklenmeyen durumlar — hepsi 0 donmeli
select
  count(*) filter (where niyet is null)                        as siniflanmayan,
  count(*) filter (where niyet is not null
                     and niyet_guveni is null)                 as guveni_bos,
  count(*) filter (where siniflama_denemesi > 1)               as birden_fazla_deneme,
  count(*) filter (where yon <> 'gelen')                       as yon_hatali,
  count(*) filter (where niyet_guveni < 0.70
                     and not insan_incelemesi)                 as esik_alti_ama_incelenmemis,
  count(*) filter (where niyet_guveni >= 0.70
                     and insan_incelemesi
                     and niyet <> 'randevu_iptal')             as esik_ustu_ama_incelenmis
from public.messages
where olay_id like 'D5T-%' or olay_id like 'D5K-%';
-- not: randevu_iptal esik ustunde de insan incelemesine duser (tasarim
--      geregi), o yuzden son sutunda disarida birakilmistir.

-- B3. Olcum satirlari ve maliyet
-- DIKKAT: canli olcum public.workflow_runs tablosuna yazilir.
-- public.olcum_hafta7_wf03 Hafta 7'den kalma dondurulmus bir anlik
-- goruntudur ve yeni kosulari ICERMEZ.
select count(*)                        as kosu_satiri,
       count(distinct olay_id)          as ayri_olay,
       sum(girdi_token)                 as girdi_token,
       sum(cikti_token)                 as cikti_token,
       round(sum(maliyet_usd), 4)       as toplam_usd,
       round(avg(sure_ms))              as ort_sure_ms,
       max(sure_ms)                     as en_uzun_ms,
       count(*) filter (where durum <> 'basarili') as basarisiz_kosu
from public.workflow_runs
where is_akisi_kodu = 'WF-03'
  and (olay_id like 'D5T-%' or olay_id like 'D5K-%');

-- B4. Birden fazla deneme gerektiren olaylar (teknik hata izi)
select olay_id, count(*) as deneme, max(deneme_sayisi) as son_deneme,
       string_agg(distinct durum, ', ') as durumlar,
       max(hata_mesaji) as ornek_hata
from public.workflow_runs
where is_akisi_kodu = 'WF-03'
  and (olay_id like 'D5T-%' or olay_id like 'D5K-%')
group by olay_id
having count(*) > 1 or max(deneme_sayisi) > 1
order by deneme desc, olay_id;


-- ---------------------------------------------------------------------
-- C) DISA AKTARMA — ciktiyi TSV olarak kopyalayip gonderin
-- ---------------------------------------------------------------------
-- Supabase SQL Editor'de sonucu "Download CSV" ile indirebilir veya
-- tabloyu secip kopyalayabilirsiniz. Sutun sirasi onemlidir, degistirmeyin.
-- Her mesaj icin EN SON kosu satiri alinir (bir mesaj birden fazla kez
-- denenmis olabilir). Kaynak tablo public.workflow_runs'dir.
select m.olay_id,
       m.niyet                 as model_tahmini,
       m.niyet_guveni          as model_guveni,
       m.insan_incelemesi,
       w.sure_ms,
       w.girdi_token,
       w.cikti_token,
       w.maliyet_usd,
       w.model
from public.messages m
left join lateral (
  select w2.*
  from public.workflow_runs w2
  where w2.olay_id = m.olay_id
    and w2.is_akisi_kodu = 'WF-03'
  order by w2.baslangic desc
  limit 1
) w on true
where m.olay_id like 'D5T-%' or m.olay_id like 'D5K-%'
order by m.olay_id;
-- beklenen: 700 satir
--
-- DIKKAT: metin sutunu BILEREK disarida birakilmistir. Metinler zaten
-- depodaki tests/deney5/korpus-700.tsv dosyasinda duruyor; ciktiyi
-- kucuk tutmak ve kopyalarken satir kaymasi riskini azaltmak icin
-- yalnizca olay_id ile eslenir.
