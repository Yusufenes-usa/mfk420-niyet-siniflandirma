#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — bagimsiz dogrulama ornekleminin cekilmesi (Adim 7 ve 8).

AMAC
  On kayit §6.1: etiket uyumu icin katmanli 105 olay, iki bagimsiz
  degerlendirici. §6.2: zorluk uyumu icin 60 olay, bir degerlendirici.

GRUP BASINA BIR OGE — on kayit §6.1'in netlestirilmesi
  §6.1 "katmanli 105 olaylik ornek (sinif basina 15)" diyordu ama cekim
  biriminden soz etmiyordu. Korpus 140 grup x 5 ogeden olusur ve bir grubun
  ogeleri birbirinin yakin yeniden ifadesidir.

  Rastgele oge cekiminde ayni tohumun birkac varyanti ornekleme girerdi.
  Degerlendirici ayni mesajin bes halini gorur; uyum YAPAY olarak yukselir
  (ayni karari tekrar vermek kolaydir) ve emek bosa harcanir.

  Bu nedenle cekim birimi gruptur: sinif basina 20 grubun 15'i secilir ve
  her gruptan YALNIZCA BIR oge alinir. Boylece 105 oge 105 ayri tohumdan
  gelir. Muhurlu test ve dogrulama gruplarinin tamami ornekleme girer
  (sinif basina 3 + 3), kalan 9 grup egitim bolmesinin 14 grubundan cekilir.

AYRIK ORNEKLEMLER — on kayit §6.2'nin netlestirilmesi
  Zorluk ornegi (60 olay), etiket orneginden AYRIK gruplardan cekilir.
  Boylece ayni kisi istenirse iki gorevi de yapabilir; ayni mesaji iki ayri
  gorevde gormenin yarattigi hazirlama (priming) etkisi ortadan kalkar.

CIKTI
  tests/deney5/dogrulama/ornklem-105.tsv   (ICERIDE KALIR: dogru etiket var)
  tests/deney5/dogrulama/ornklem-60-zorluk.tsv (ICERIDE KALIR)
  tests/deney5/dogrulama/etiketleme-formu.html  (degerlendiriciye gider)
  tests/deney5/dogrulama/zorluk-formu.html      (degerlendiriciye gider)

DIKKAT
  TSV dosyalari dogru etiketi ve zorlugu TASIR; degerlendiriciye
  GONDERILMEZ. Degerlendiriciye yalnizca HTML form gider.
"""

import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla  # noqa: E402

TOHUM = 42
SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]
GRUP_BASINA_SINIF = 15          # 20 grubun 15'i
ZORLUK_ORNEK = 60
CIKTI_DIZIN = Path("tests/deney5/dogrulama")


def tsv_oku(yol):
    kayit = []
    with open(yol, encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                alan = ham.split("\t")
                alan += [""] * (len(basliklar) - len(alan))
                kayit.append(dict(zip(basliklar, alan)))
    return kayit


def main():
    korpus = tsv_oku("tests/deney5/korpus-700.tsv")
    bolme = json.load(open("tests/deney5/bolme.json", encoding="utf-8"))
    atama, grup_atama = bolme["atama"], bolme["grup_atama"]
    for r in korpus:
        r["bolme"] = atama[r["olay_id"]]
        r["bant"] = puanla(r["metin"])[1]

    grup = collections.defaultdict(list)
    for r in korpus:
        grup[r["tohum_id"]].append(r)

    rng = random.Random(TOHUM)

    # ---------------- Adim 7: etiket uyumu, 105 olay, grup basina bir oge ---
    secili_grup = {}
    for s in SINIFLAR:
        s_grup = sorted(g for g in grup if grup[g][0]["sinif"] == s)
        test_dog = [g for g in s_grup if grup_atama[g] in ("test", "dogrulama")]
        egitim = sorted(g for g in s_grup if grup_atama[g] == "egitim")
        rng.shuffle(egitim)
        alinan = test_dog + egitim[:GRUP_BASINA_SINIF - len(test_dog)]
        if len(alinan) != GRUP_BASINA_SINIF:
            sys.exit("%s: %d grup secildi, %d beklenirdi"
                     % (s, len(alinan), GRUP_BASINA_SINIF))
        for g in alinan:
            secili_grup[g] = s

    # her gruptan bir oge; bant dagilimi korpusa yakin tutulur
    etiket_ornek = []
    for g in sorted(secili_grup):
        ogeler = sorted(grup[g], key=lambda r: r["olay_id"])
        zor = [r for r in ogeler if r["bant"] == "zor"]
        std = [r for r in ogeler if r["bant"] == "standart"]
        # korpus payi ~%35 zor; her uc gruptan birinde zor cek
        havuz = zor if (zor and rng.random() < 0.35) else (std or zor)
        etiket_ornek.append(rng.choice(havuz))
    rng.shuffle(etiket_ornek)

    # ---------------- Adim 8: zorluk uyumu, 60 olay, AYRIK gruplar ----------
    kalan_grup = sorted(g for g in grup if g not in secili_grup)   # 35 grup
    zorluk_havuz = []
    for g in kalan_grup:
        for r in grup[g]:
            if r["bant"] == "standart":
                zorluk_havuz.append(r)
    rng.shuffle(zorluk_havuz)
    # her gruptan en fazla iki oge, 35 grup x 2 = 70 >= 60
    sayac = collections.Counter()
    zorluk_ornek = []
    for r in zorluk_havuz:
        if sayac[r["tohum_id"]] >= 2:
            continue
        zorluk_ornek.append(r)
        sayac[r["tohum_id"]] += 1
        if len(zorluk_ornek) == ZORLUK_ORNEK:
            break
    if len(zorluk_ornek) != ZORLUK_ORNEK:
        sys.exit("zorluk ornegi %d oge, %d beklenirdi" % (len(zorluk_ornek), ZORLUK_ORNEK))
    rng.shuffle(zorluk_ornek)

    CIKTI_DIZIN.mkdir(parents=True, exist_ok=True)

    with open(CIKTI_DIZIN / "ornklem-105.tsv", "w", encoding="utf-8") as f:
        f.write("sira\tolay_id\tmetin\tsinif_A\tbant\tbolme\ttohum_id\n")
        for i, r in enumerate(etiket_ornek, start=1):
            f.write("%d\t%s\t%s\t%s\t%s\t%s\t%s\n"
                    % (i, r["olay_id"], r["metin"], r["sinif"], r["bant"],
                       r["bolme"], r["tohum_id"]))

    with open(CIKTI_DIZIN / "ornklem-60-zorluk.tsv", "w", encoding="utf-8") as f:
        f.write("sira\tolay_id\tmetin\tsinif\tbant\ttohum_id\n")
        for i, r in enumerate(zorluk_ornek, start=1):
            f.write("%d\t%s\t%s\t%s\t%s\t%s\n"
                    % (i, r["olay_id"], r["metin"], r["sinif"], r["bant"], r["tohum_id"]))

    # ---------------------------------------------------------------- ozet
    print("=" * 70)
    print("DENEY 5 DOGRULAMA ORNEKLEMLERI — tohum %d" % TOHUM)
    print("=" * 70)
    print()
    print("ADIM 7 — ETIKET UYUMU: %d olay, %d ayri tohumdan"
          % (len(etiket_ornek), len({r["tohum_id"] for r in etiket_ornek})))
    print("   %-16s %6s %7s %6s %6s %6s" % ("sinif", "olay", "standart", "zor", "test", "dogr."))
    for s in SINIFLAR:
        alt = [r for r in etiket_ornek if r["sinif"] == s]
        z = sum(1 for r in alt if r["bant"] == "zor")
        t = sum(1 for r in alt if r["bolme"] == "test")
        d = sum(1 for r in alt if r["bolme"] == "dogrulama")
        print("   %-16s %6d %7d %6d %6d %6d" % (s, len(alt), len(alt) - z, z, t, d))
    z = sum(1 for r in etiket_ornek if r["bant"] == "zor")
    print("   %-16s %6d %7d %6d  (zor payi %%%.1f, korpus %%35,0)"
          % ("TOPLAM", len(etiket_ornek), len(etiket_ornek) - z, z,
             100.0 * z / len(etiket_ornek)))
    print()
    print("ADIM 8 — ZORLUK UYUMU: %d olay, %d ayri tohumdan, hepsi 'standart'"
          % (len(zorluk_ornek), len({r["tohum_id"] for r in zorluk_ornek})))
    sz = collections.Counter(r["sinif"] for r in zorluk_ornek)
    print("   sinif dagilimi: %s" % dict(sorted(sz.items())))
    print()
    kesisim = {r["tohum_id"] for r in etiket_ornek} & {r["tohum_id"] for r in zorluk_ornek}
    print("AYRIKLIK DENETIMI: iki ornekleme ortak tohum sayisi = %d %s"
          % (len(kesisim), "(GECTI)" if not kesisim else "(HATA)"))
    print()
    print("yazildi: %s/ornklem-105.tsv" % CIKTI_DIZIN)
    print("yazildi: %s/ornklem-60-zorluk.tsv" % CIKTI_DIZIN)
    print()
    print("DIKKAT: bu TSV dosyalari dogru etiketi tasir, degerlendiriciye")
    print("GONDERILMEZ. Degerlendiriciye yalnizca HTML form gider.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
