#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — 700 olaylik korpus denetleyicisi.

AMAC
  tests/deney5/uretim-istemi.md §5'teki on bir zorunlu denetimi uygular.
  Betik, URETIMDEN ONCE yazilmistir (on kayit disiplini: arac veriden once).

ON BIR DENETIM
   1. Sinif basina olay sayisi        tam 100
   2. Toplam                          tam 700
   3. Sinif ici yakin tekrar          0 cift (karakter 3-gram kosinus >= 0,85)
   4. Birebir kopya                   yok
   5. Sozcuk cesitliligi              hicbir kok sinifin > %50'sinde
   6. Korpus ortalama uzunluk         <= 6,5 sozcuk
   7. Sinif basina <= 3 sozcuklu olay >= 10
   8. Her sinifta uc zorluk bandi     her bandda >= 1
   9. Sinif arasi karistirilabilirlik her sinif cifti icin >= 1 cift
  10. Emoji                           yok
  11. Onceki kumelerle kesisim        0 metin

GIRDI BICIMI (TSV, baslikli)
  olay_id <TAB> sinif <TAB> kaynak <TAB> tohum_id <TAB> metin
    kaynak : "tohum" veya "varyant"
    tohum_id: varyantin turetildigi tohumun olay_id'si (tohumda kendisi)

CIKIS KODU
  0  on bir denetimin tamami gecti
  1  en az bir denetim basarisiz

KULLANIM
  python3 scripts/deney5_korpus_denetle.py
  python3 scripts/deney5_korpus_denetle.py --girdi tests/deney5/korpus-700.tsv
  python3 scripts/deney5_korpus_denetle.py --ayrinti

Bagimlilik yoktur; yalnizca standart kutuphane.
"""

import argparse
import collections
import itertools
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla  # noqa: E402
from anahtar_kelime_temel import sade  # noqa: E402

# --- on kayittan okunan esikler; burada yeniden tanimlanmaz, kopyalanir ---
SINIF_BASINA = 100
TOPLAM = 700
TEKRAR_ESIGI = 0.85          # on kayit §5.3
BASKIN_KOK_ORANI = 0.50
ORT_UZUNLUK_UST = 6.5        # on kayit §3.3.1
KISA_SOZCUK = 3
KISA_OLAY_ALT = 10
KARISTIRILABILIR_ESIK = 0.60  # uretim-istemi §3.3

SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]


def ngram(metin, n=3):
    s = " " + sade(metin) + " "
    return collections.Counter(s[i:i + n] for i in range(len(s) - n + 1))


def kosinus(a, b):
    ortak = set(a) & set(b)
    if not ortak:
        return 0.0
    pay = sum(a[k] * b[k] for k in ortak)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return pay / (na * nb) if na and nb else 0.0


def emoji_var(metin):
    for ch in metin:
        if unicodedata.category(ch) == "So":
            return True
        if 0x1F000 <= ord(ch) <= 0x1FAFF or 0x2600 <= ord(ch) <= 0x27BF:
            return True
    return False


def sozcuk_sayisi(metin):
    return len([s for s in re.split(r"\s+", metin.strip()) if s])


def oku(yol):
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


def onceki_kumeler(yol="/home/claude/korpus/korpus.json"):
    """Gelistirme (81) ve dondurulmus (200) kumelerin metinleri."""
    try:
        D = json.load(open(yol, encoding="utf-8"))
    except OSError:
        return None
    return {sade(r["metin"]) for r in D}


def main():
    ap = argparse.ArgumentParser(description="Deney 5 korpus denetleyicisi")
    ap.add_argument("--girdi", default="tests/deney5/korpus-700.tsv")
    ap.add_argument("--ayrinti", action="store_true")
    a = ap.parse_args()

    K = oku(a.girdi)
    basarisiz = []

    def bildir(no, ad, gecti, ayrinti=""):
        isaret = "GECTI " if gecti else "HATA  "
        print("%s  %2d. %-38s %s" % (isaret, no, ad, ayrinti))
        if not gecti:
            basarisiz.append(no)

    print("=" * 74)
    print("DENEY 5 KORPUS DENETIMI — %s" % a.girdi)
    print("=" * 74)
    print()

    # 1-2 sayilar
    sayac = collections.Counter(r["sinif"] for r in K)
    eksik = {s: sayac.get(s, 0) for s in SINIFLAR if sayac.get(s, 0) != SINIF_BASINA}
    bildir(1, "Sinif basina olay sayisi (100)", not eksik,
           "" if not eksik else "sapan: %s" % eksik)
    bildir(2, "Toplam olay (700)", len(K) == TOPLAM, "%d olay" % len(K))

    # 3 sinif ici yakin tekrar
    vek = [(r, ngram(r["metin"])) for r in K]
    cak = []
    for s in SINIFLAR:
        alt = [(r, v) for r, v in vek if r["sinif"] == s]
        for (r1, v1), (r2, v2) in itertools.combinations(alt, 2):
            c = kosinus(v1, v2)
            if c >= TEKRAR_ESIGI:
                cak.append((c, r1, r2))
    cak.sort(reverse=True, key=lambda x: x[0])
    bildir(3, "Sinif ici yakin tekrar (0 cift)", not cak,
           "" if not cak else "%d cift" % len(cak))
    if cak and a.ayrinti:
        for c, r1, r2 in cak[:15]:
            print("          %.3f %s / %s" % (c, r1["olay_id"], r2["olay_id"]))
            print("                %s" % r1["metin"][:58])
            print("                %s" % r2["metin"][:58])

    # 4 birebir kopya
    ms = collections.Counter(r["metin"].strip() for r in K)
    kopya = [m for m, n in ms.items() if n > 1]
    bildir(4, "Birebir kopya metin (yok)", not kopya,
           "" if not kopya else "%d metin" % len(kopya))
    if kopya and a.ayrinti:
        for m in kopya[:10]:
            print("          %s" % m[:62])

    # 5 sozcuk cesitliligi
    baskin = {}
    for s in SINIFLAR:
        alt = [r for r in K if r["sinif"] == s]
        if not alt:
            continue
        kok = collections.Counter()
        for r in alt:
            for k in {w[:5] for w in re.findall(r"[a-z]+", sade(r["metin"])) if len(w) >= 4}:
                kok[k] += 1
        asan = [(k, n) for k, n in kok.most_common(8) if n / len(alt) > BASKIN_KOK_ORANI]
        if asan:
            baskin[s] = asan
    bildir(5, "Sozcuk cesitliligi (kok <= yarisi)", not baskin,
           "" if not baskin else "sapan sinif: %d" % len(baskin))
    for s, asan in baskin.items():
        print("          %-16s %s" % (s, ", ".join("%s %d" % (k, n) for k, n in asan)))

    # 6 ortalama uzunluk
    uz = [sozcuk_sayisi(r["metin"]) for r in K]
    ort = sum(uz) / len(uz) if uz else 0
    bildir(6, "Ortalama uzunluk (<= 6,5 sozcuk)", ort <= ORT_UZUNLUK_UST,
           "%.2f sozcuk" % ort)

    # 7 kisa olaylar
    kisa_eksik = {}
    for s in SINIFLAR:
        alt = [r for r in K if r["sinif"] == s]
        n = sum(1 for r in alt if sozcuk_sayisi(r["metin"]) <= KISA_SOZCUK)
        if n < KISA_OLAY_ALT:
            kisa_eksik[s] = n
    bildir(7, "Sinif basina <= 3 sozcuk (>= 10)", not kisa_eksik,
           "" if not kisa_eksik else "sapan: %s" % kisa_eksik)

    # 8 uc zorluk bandi
    bant_eksik = {}
    for s in SINIFLAR:
        alt = [r for r in K if r["sinif"] == s]
        z = sum(1 for r in alt if puanla(r["metin"])[1] == "zor")
        if z < 1 or (len(alt) - z) < 1:
            bant_eksik[s] = (len(alt) - z, z)
    bildir(8, "Her sinifta standart ve zor (>= 1)", not bant_eksik,
           "" if not bant_eksik else "sapan: %s" % bant_eksik)

    # 9 sinif arasi karistirilabilirlik
    cift_yok = []
    for s1, s2 in itertools.combinations(SINIFLAR, 2):
        a1 = [(r, v) for r, v in vek if r["sinif"] == s1]
        a2 = [(r, v) for r, v in vek if r["sinif"] == s2]
        bulundu = False
        for _r1, v1 in a1:
            for _r2, v2 in a2:
                if kosinus(v1, v2) >= KARISTIRILABILIR_ESIK:
                    bulundu = True
                    break
            if bulundu:
                break
        if not bulundu:
            cift_yok.append("%s/%s" % (s1[:10], s2[:10]))
    bildir(9, "Sinif arasi karistirilabilir cift", not cift_yok,
           "" if not cift_yok else "%d sinif cifti bos" % len(cift_yok))
    if cift_yok and a.ayrinti:
        print("          %s" % ", ".join(cift_yok))

    # 10 emoji
    emo = [r for r in K if emoji_var(r["metin"])]
    bildir(10, "Emoji (yok)", not emo, "" if not emo else "%d olay" % len(emo))

    # 11 onceki kumelerle kesisim
    onceki = onceki_kumeler()
    if onceki is None:
        bildir(11, "Onceki kumelerle kesisim", False, "korpus.json okunamadi")
    else:
        kesisen = [r for r in K if sade(r["metin"]) in onceki]
        bildir(11, "Onceki kumelerle kesisim (0)", not kesisen,
               "" if not kesisen else "%d metin" % len(kesisen))
        if kesisen and a.ayrinti:
            for r in kesisen[:10]:
                print("          %s  %s" % (r["olay_id"], r["metin"][:56]))

    # --- ozet tablolar ---
    print()
    print("DAGILIM")
    print("   %-16s %6s %9s %7s %8s %7s" % ("sinif", "n", "standart", "zor", "ort.uz.", "<=3sz"))
    for s in SINIFLAR:
        alt = [r for r in K if r["sinif"] == s]
        if not alt:
            continue
        z = sum(1 for r in alt if puanla(r["metin"])[1] == "zor")
        u = [sozcuk_sayisi(r["metin"]) for r in alt]
        ks = sum(1 for x in u if x <= KISA_SOZCUK)
        print("   %-16s %6d %9d %7d %8.2f %7d"
              % (s, len(alt), len(alt) - z, z, sum(u) / len(u), ks))
    if K:
        zt = sum(1 for r in K if puanla(r["metin"])[1] == "zor")
        kt = sum(1 for x in uz if x <= KISA_SOZCUK)
        print("   %-16s %6d %9d %7d %8.2f %7d"
              % ("TOPLAM", len(K), len(K) - zt, zt, ort, kt))

    kaynak = collections.Counter(r.get("kaynak", "?") for r in K)
    print()
    print("KAYNAK: %s" % dict(kaynak))

    print()
    print("=" * 74)
    if basarisiz:
        print("SONUC: %d/11 denetim basarisiz -> %s" % (len(basarisiz), basarisiz))
    else:
        print("SONUC: 11/11 denetim gecti. Adim 6'ya (bolme) gecilebilir.")
    print("=" * 74)
    return 1 if basarisiz else 0


if __name__ == "__main__":
    sys.exit(main())
