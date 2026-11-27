#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — katmanli ve GRUP BAZLI egitim/dogrulama/test bolmesi.

AMAC
  On kayit §7.1: katmanli (sinif x zorluk) %70 / %15 / %15, tohum 42.

GRUP BAZLI BOLMENIN GEREKCESI — on kayitta belirtilmemis, burada eklenmistir
  Korpus 140 grup x 5 ogeden olusur: her grup bir tohum ve ondan turetilmis
  dort varyant. Varyantlar tohumun yakin yeniden ifadesidir.

  Rastgele oge bazli bolmede ayni tohumun bir varyanti egitime, bir baskasi
  teste duserdi. O durumda siniflandirici, test ogesinin yakin bir
  yeniden ifadesini egitimde gormus olur; olculen basarim genellemeyi degil
  ezberlemeyi yansitir. Bu bir SIZINTIDIR ve karsilastirmayi gecersiz kilar.

  Bu nedenle bolme birimi oge degil GRUPTUR: bir tohumun bes ogesi her zaman
  ayni bolmeye gider. Sayilar tam oturur:
      140 grup -> 98 / 21 / 21 grup  =  490 / 105 / 105 oge
      sinif basina 20 tohum -> 14 / 3 / 3 tohum = 70 / 15 / 15 oge

  Bu bir SAPMA degil, on kaydin belirtmedigi bir noktanin siki yonde
  doldurulmasidir ve hicbir model kosusundan ONCE yapilmistir. Gerekce
  docs/deney5-sonuclari.md icinde aynen kaydedilecektir.

KATMANLAMA
  Her sinif icin tohumlar kendi hedef zorluguna gore uc gruba ayrilir
  (7 kolay / 7 orta / 6 zor) ve her gruptan ayri ayri cekilir:
      kolay 7 -> 5 egitim / 1 dogrulama / 1 test
      orta  7 -> 5 egitim / 1 dogrulama / 1 test
      zor   6 -> 4 egitim / 1 dogrulama / 1 test
  Toplam: 14 / 3 / 3. Boylece hem sinif hem zorluk iki yonde dengelenir.

TOHUM
  random.Random(42). Ayni girdiyle her zaman ayni bolme uretilir.

KULLANIM
  python3 scripts/deney5_bol.py
  python3 scripts/deney5_bol.py --dogrula    # mevcut bolmeyi denetler

Bagimlilik yoktur; yalnizca standart kutuphane.
"""

import argparse
import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla  # noqa: E402

TOHUM = 42
KORPUS = "tests/deney5/korpus-700.tsv"
TOHUM_DOSYA = "tests/deney5/tohum.tsv"
CIKTI = "tests/deney5/bolme.json"

SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]

# zorluk bandi -> (egitim, dogrulama, test) tohum sayisi
PAY = {"kolay": (5, 1, 1), "orta": (5, 1, 1), "zor": (4, 1, 1)}


def tsv_oku(yol):
    kayit = []
    with open(yol, encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if not ham.strip():
                continue
            alan = ham.split("\t")
            alan += [""] * (len(basliklar) - len(alan))
            kayit.append(dict(zip(basliklar, alan)))
    return kayit


def bol():
    korpus = tsv_oku(KORPUS)
    tohumlar = {r["olay_id"]: r for r in tsv_oku(TOHUM_DOSYA)}

    # grup -> ogeler
    grup = collections.defaultdict(list)
    for r in korpus:
        grup[r["tohum_id"]].append(r)

    hatali = {g: len(v) for g, v in grup.items() if len(v) != 5}
    if hatali:
        sys.exit("her grup 5 oge olmali, sapan: %s" % hatali)

    rng = random.Random(TOHUM)
    atama = {}
    grup_atama = {}

    for s in SINIFLAR:
        s_gruplari = [g for g in grup if grup[g][0]["sinif"] == s]
        if len(s_gruplari) != 20:
            sys.exit("%s sinifinda 20 tohum olmali, %d bulundu" % (s, len(s_gruplari)))
        for bant in ("kolay", "orta", "zor"):
            adaylar = sorted(g for g in s_gruplari
                             if tohumlar[g]["hedef_zorluk"] == bant)
            e, d, t = PAY[bant]
            if len(adaylar) != e + d + t:
                sys.exit("%s/%s: %d tohum, beklenen %d"
                         % (s, bant, len(adaylar), e + d + t))
            rng.shuffle(adaylar)
            for g in adaylar[:e]:
                grup_atama[g] = "egitim"
            for g in adaylar[e:e + d]:
                grup_atama[g] = "dogrulama"
            for g in adaylar[e + d:]:
                grup_atama[g] = "test"

    for g, bolme in grup_atama.items():
        for r in grup[g]:
            atama[r["olay_id"]] = bolme

    return korpus, grup, grup_atama, atama


def ozet(korpus, grup, grup_atama, atama):
    print("=" * 70)
    print("DENEY 5 BOLME — grup bazli, katmanli, tohum %d" % TOHUM)
    print("=" * 70)
    print()

    bolmeler = ["egitim", "dogrulama", "test"]
    print("OGE SAYILARI")
    print("   %-16s %8s %11s %7s %7s" % ("sinif", "egitim", "dogrulama", "test", "toplam"))
    for s in SINIFLAR:
        alt = [r for r in korpus if r["sinif"] == s]
        sayi = collections.Counter(atama[r["olay_id"]] for r in alt)
        print("   %-16s %8d %11d %7d %7d"
              % (s, sayi["egitim"], sayi["dogrulama"], sayi["test"], len(alt)))
    g = collections.Counter(atama.values())
    print("   %-16s %8d %11d %7d %7d"
          % ("TOPLAM", g["egitim"], g["dogrulama"], g["test"], len(korpus)))
    print()

    print("GRUP (TOHUM) SAYILARI")
    gs = collections.Counter(grup_atama.values())
    print("   egitim %d / dogrulama %d / test %d  (toplam %d)"
          % (gs["egitim"], gs["dogrulama"], gs["test"], len(grup_atama)))
    print()

    print("MEKANIK BANT DAGILIMI")
    print("   %-12s %8s %8s %8s" % ("bolme", "standart", "zor", "zor %"))
    for b in bolmeler:
        alt = [r for r in korpus if atama[r["olay_id"]] == b]
        z = sum(1 for r in alt if puanla(r["metin"])[1] == "zor")
        print("   %-12s %8d %8d %7.1f%%" % (b, len(alt) - z, z, 100.0 * z / len(alt)))
    print()

    print("KAYNAK DAGILIMI (tohum / varyant)")
    for b in bolmeler:
        alt = [r for r in korpus if atama[r["olay_id"]] == b]
        k = collections.Counter(r["kaynak"] for r in alt)
        print("   %-12s tohum %3d / varyant %3d" % (b, k["tohum"], k["varyant"]))
    print()

    # sizinti denetimi
    sapan = []
    for gid, ogeler in grup.items():
        bolmeleri = {atama[r["olay_id"]] for r in ogeler}
        if len(bolmeleri) != 1:
            sapan.append((gid, bolmeleri))
    print("SIZINTI DENETIMI — bir grup birden fazla bolmede olmamali")
    if sapan:
        print("   HATA: %d grup bolunmus -> %s" % (len(sapan), sapan[:5]))
    else:
        print("   GECTI: 140 grubun hepsi tek bolmede")
    print()
    print("=" * 70)
    return not sapan


def main():
    ap = argparse.ArgumentParser(description="Deney 5 bolme")
    ap.add_argument("--dogrula", action="store_true",
                    help="dosyaya yazmaz, mevcut bolmeyi yeniden uretip karsilastirir")
    a = ap.parse_args()

    korpus, grup, grup_atama, atama = bol()
    tamam = ozet(korpus, grup, grup_atama, atama)
    if not tamam:
        return 1

    if a.dogrula:
        try:
            eski = json.load(open(CIKTI, encoding="utf-8"))
        except OSError:
            print("mevcut bolme dosyasi yok: %s" % CIKTI)
            return 1
        ayni = eski.get("atama") == atama
        print("YENIDEN URETILEBILIRLIK: %s" % ("ayni bolme uretildi" if ayni else "FARKLI"))
        return 0 if ayni else 1

    icerik = {
        "tohum": TOHUM,
        "yontem": "grup bazli (grup = tohum_id), sinif x hedef_zorluk katmanli",
        "paylar": {"egitim": 0.70, "dogrulama": 0.15, "test": 0.15},
        "grup_sayisi": {"egitim": 98, "dogrulama": 21, "test": 21},
        "grup_atama": grup_atama,
        "atama": atama,
    }
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(icerik, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("yazildi: %s" % CIKTI)
    return 0


if __name__ == "__main__":
    sys.exit(main())
