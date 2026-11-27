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
--
-- ONEMLI — OLCUM PARTI BAZLIDIR, MESAJ BAZLI DEGIL
--   WF-03'teki "Ozetle" dugumu her KOSU icin TEK bir ozet satiri uretir
--   (adet, toplam jeton, toplam maliyet). "Olcum" dugumu alt akisa
--   olay_id GONDERMEZ. Dolayisiyla public.workflow_runs'taki WF-03
--   satirlarinda olay_id NULL'dur ve mesaj basina sure/jeton/maliyet
--   ELDE EDILEMEZ. Elde edilebilen: parti toplamlari ve bunlardan
--   turetilen mesaj basina ortalamalar.
select id,
       baslangic,
       bitis,
       durum,
       sure_ms,
       model,
       girdi_token,
       cikti_token,
       maliyet_usd,
       hata_mesaji
from public.workflow_runs
where is_akisi_kodu = 'WF-03'
order by baslangic desc
limit 25;
-- Deney 5 partileri jeton buyuklugunden taninir: biri ~50 mesajlik,
-- biri ~650 mesajlik olmali.

-- B4. Deney 5 partilerinin toplami
-- Asagidaki zaman araligini B3'un ciktisina bakarak daraltin.
select count(*)                         as parti,
       sum(girdi_token)                  as girdi_token,
       sum(cikti_token)                  as cikti_token,
       round(sum(maliyet_usd), 4)        as toplam_usd,
       round(sum(maliyet_usd) / 700, 6)  as mesaj_basina_usd,
       sum(sure_ms)                      as toplam_sure_ms,
       round(sum(sure_ms) / 700.0)       as mesaj_basina_ms,
       string_agg(distinct durum, ', ')  as durumlar,
       string_agg(distinct model, ', ')  as modeller
from public.workflow_runs
where is_akisi_kodu = 'WF-03'
  and baslangic >= '2026-11-27 00:00:00+00';   -- <- gerekirse daraltin

-- ---------------------------------------------------------------------
-- C) DISA AKTARMA — ciktiyi TSV olarak kopyalayip gonderin
-- ---------------------------------------------------------------------
-- Supabase SQL Editor'de sonucu "Download CSV" ile indirebilir veya
-- tabloyu secip kopyalayabilirsiniz. Sutun sirasi onemlidir, degistirmeyin.
-- Mesaj basina olcum alani YOKTUR (yukaridaki B3 aciklamasina bakiniz),
-- bu nedenle bu sorgu yalnizca siniflandirma sonucunu disa aktarir.
select m.olay_id,
       m.niyet                 as model_tahmini,
       m.niyet_guveni          as model_guveni,
       m.insan_incelemesi,
       m.siniflama_denemesi
from public.messages m
where m.olay_id like 'D5T-%' or m.olay_id like 'D5K-%'
order by m.olay_id;
-- beklenen: 700 satir
--
-- DIKKAT: metin sutunu BILEREK disarida birakilmistir. Metinler zaten
-- depodaki tests/deney5/korpus-700.tsv dosyasinda duruyor; ciktiyi
-- kucuk tutmak ve kopyalarken satir kaymasi riskini azaltmak icin
-- yalnizca olay_id ile eslenir.
