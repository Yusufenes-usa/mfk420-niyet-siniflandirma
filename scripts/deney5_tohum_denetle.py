#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 tohum mesaj denetleyicisi.

AMAC
  tests/deney5/tohum.tsv dosyasina elle yazilan 140 tohum mesaji, on kayitta
  (docs/deney5-on-kayit.md) tanimlanan sartlara karsi denetler. Yazarken
  tekrar tekrar calistirilmak uzere tasarlanmistir: eksik satirlari, hedef
  zorlugu tutmayan satirlari ve sinif ici yakin tekrarlari listeler.

DENETIMLER
  1. Bos satir             : metin sutunu doldurulmamis
  2. Hedef zorluk uyumu    : "zor" hedefli satir mekanik puani >= 2 almis mi
                             ("kolay"/"orta" hedefli satir < 2 kalmis mi)
  3. Sinif ici yakin tekrar: karakter 3-gram kosinus >= 0,85 (on kayit §5.3)
  4. Eksen kapsami         : her sinifta 20 satirin tamami dolu mu
  5. Kopya metin           : birebir ayni metin iki satirda

CIKIS KODU
  0  tum denetimler gecti
  1  en az bir sorun var

KULLANIM
  python3 scripts/deney5_tohum_denetle.py
  python3 scripts/deney5_tohum_denetle.py --girdi tests/deney5/tohum.tsv
  python3 scripts/deney5_tohum_denetle.py --ayrinti   # her satirin puani

Bagimlilik yoktur; yalnizca standart kutuphane.
"""

import argparse
import collections
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla, OLCUTLER, ESIK_ZOR  # noqa: E402
from anahtar_kelime_temel import sade  # noqa: E402

TEKRAR_ESIGI = 0.85      # on kayit §5.3
SATIR_BASINA_SINIF = 20
BASKIN_KOK_ORANI = 0.50  # bir kok, sinifin yarisindan fazlasinda gecmemeli

SINIF_SIRASI = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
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


def oku(yol):
    satirlar = []
    with open(yol, encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if not ham.strip():
                continue
            alan = ham.split("\t")
            alan += [""] * (len(basliklar) - len(alan))
            satirlar.append(dict(zip(basliklar, alan)))
    return satirlar


def main():
    ap = argparse.ArgumentParser(description="Deney 5 tohum mesaj denetleyicisi")
    ap.add_argument("--girdi", default="tests/deney5/tohum.tsv")
    ap.add_argument("--ayrinti", action="store_true", help="her satirin puanini yaz")
    a = ap.parse_args()

    satirlar = oku(a.girdi)
    sorun = 0

    # ---------------------------------------------------------- 1. doluluk
    bos = [r for r in satirlar if not r["metin"].strip()]
    dolu = [r for r in satirlar if r["metin"].strip()]

    print("=" * 66)
    print("DENEY 5 TOHUM DENETIMI — %s" % a.girdi)
    print("=" * 66)
    print()
    print("DOLULUK: %d/%d satir yazilmis" % (len(dolu), len(satirlar)))
    if bos:
        sorun += 1
        sinif_bos = collections.Counter(r["sinif"] for r in bos)
        for s, n in sorted(sinif_bos.items()):
            print("   eksik  %-16s %2d satir" % (s, n))
        if len(bos) <= 12:
            print("   eksik olay_id: %s" % ", ".join(r["olay_id"] for r in bos))
    else:
        print("   tamam, %d satirin hepsi dolu" % len(satirlar))
    print()

    if not dolu:
        print("Henuz metin yazilmamis. Dosyayi doldurup tekrar calistirin.")
        return 1

    # ----------------------------------------------- 2. hedef zorluk uyumu
    print("HEDEF ZORLUK UYUMU (mekanik katman, esik puan >= %d -> zor)" % ESIK_ZOR)
    tutmayan = []
    for r in dolu:
        puan, bant, _ayrinti = puanla(r["metin"])
        hedef_zor = (r["hedef_zorluk"] == "zor")
        olan_zor = (bant == "zor")
        if hedef_zor != olan_zor:
            tutmayan.append((r, puan, bant))
    if tutmayan:
        sorun += 1
        print("   %d satir hedefini tutmuyor:" % len(tutmayan))
        for r, puan, bant in tutmayan:
            yon = "puan dusuk, zor olmali" if r["hedef_zorluk"] == "zor" else "puan yuksek, zor olmamali"
            print("   %-9s hedef=%-5s puan=%d (%s)  %s" % (r["olay_id"], r["hedef_zorluk"], puan, yon, bant))
            print("             %s" % r["metin"][:70])
            _p, _b, ayr = puanla(r["metin"])
            tetik = [k for k, _ad, _i in OLCUTLER if ayr[k][0]]
            print("             tetiklenen: %s" % (", ".join(tetik) if tetik else "yok"))
    else:
        print("   tamam, yazilan satirlarin hepsi hedefini tutuyor")
    print()

    # --------------------------------------------- 3. sinif ici yakin tekrar
    print("SINIF ICI YAKIN TEKRAR (karakter 3-gram kosinus >= %.2f)" % TEKRAR_ESIGI)
    vek = [(r, ngram(r["metin"])) for r in dolu]
    cakisma = []
    for (r1, v1), (r2, v2) in itertools.combinations(vek, 2):
        if r1["sinif"] != r2["sinif"]:
            continue
        c = kosinus(v1, v2)
        if c >= TEKRAR_ESIGI:
            cakisma.append((c, r1, r2))
    cakisma.sort(reverse=True, key=lambda x: x[0])
    if cakisma:
        sorun += 1
        print("   %d cift esigi asiyor:" % len(cakisma))
        for c, r1, r2 in cakisma:
            print("   %.3f  %s / %s  (%s)" % (c, r1["olay_id"], r2["olay_id"], r1["sinif"]))
            print("          %s" % r1["metin"][:60])
            print("          %s" % r2["metin"][:60])
    else:
        print("   tamam, sinif ici yakin tekrar yok")
    print()

    # ---------------------------------------------------- 4. birebir kopya
    sayac = collections.Counter(r["metin"].strip() for r in dolu)
    kopya = [m for m, n in sayac.items() if n > 1]
    if kopya:
        sorun += 1
        print("BIREBIR KOPYA: %d metin birden fazla satirda" % len(kopya))
        for m in kopya:
            idler = [r["olay_id"] for r in dolu if r["metin"].strip() == m]
            print("   %s  ->  %s" % (", ".join(idler), m[:60]))
        print()

    # ------------------------------------------------- 5. sozcuk cesitliligi
    #
    # On calismada olculen olcut: mevcut korpusta randevu_talebi sinifinin 54
    # mesajinda "randevu" kelimesi yalnizca %22'sinde gecmektedir. Bir sinifin
    # mesajlarinin yarisindan fazlasi ayni kokü tasiyorsa korpus tek bir kalibin
    # suslemesine donusmus demektir; siniflandirma gorevi kelime aramaya
    # indirgenir ve olcum bilgi tasimaz.
    print("SOZCUK CESITLILIGI (bir kok sinifin %d%%'inden fazlasinda gecmemeli)"
          % int(BASKIN_KOK_ORANI * 100))
    baskin_var = False
    for s in SINIF_SIRASI:
        alt = [r for r in dolu if r["sinif"] == s]
        if len(alt) < 5:
            continue
        kok = collections.Counter()
        for r in alt:
            gorulen = {w[:5] for w in __import__("re").findall(r"[a-z]+", sade(r["metin"])) if len(w) >= 4}
            for k in gorulen:
                kok[k] += 1
        asan = [(k, n) for k, n in kok.most_common(6) if n / len(alt) > BASKIN_KOK_ORANI]
        if asan:
            baskin_var = True
            print("   %-16s n=%-3d baskin kok: %s" % (s, len(alt),
                  ", ".join("%s %d/%d (%%%.0f)" % (k, n, len(alt), 100.0 * n / len(alt))
                            for k, n in asan)))
        else:
            ilk = kok.most_common(1)
            bilgi = ("en sik: %s %d/%d" % (ilk[0][0], ilk[0][1], len(alt))) if ilk else ""
            print("   %-16s n=%-3d tamam   %s" % (s, len(alt), bilgi))
    if baskin_var:
        sorun += 1
        print()
        print("   Baskin kok, mesajlarin tek bir kalibin varyasyonu oldugunu gosterir.")
        print("   Cozum: musteri_durumu sutunundaki duruma odaklanip o durumu")
        print("   anlatan farkli bir fiil/isim secin; sinif adindaki kelimeyi")
        print("   kullanmak zorunda degilsiniz.")
    print()

    # -------------------------------------------------------- 6. dagilimlar
    print("DAGILIM (yazilan satirlar)")
    print("   %-16s %6s %6s %6s %6s" % ("sinif", "kolay", "orta", "zor", "toplam"))
    for s in SINIF_SIRASI:
        alt = [r for r in dolu if r["sinif"] == s]
        c = collections.Counter(r["hedef_zorluk"] for r in alt)
        print("   %-16s %6d %6d %6d %6d"
              % (s, c.get("kolay", 0), c.get("orta", 0), c.get("zor", 0), len(alt)))
    print()

    if a.ayrinti:
        print("SATIR SATIR PUANLAR")
        for r in dolu:
            puan, bant, ayr = puanla(r["metin"])
            tetik = "".join(("X" if ayr[k][0] else ".") for k, _ad, _i in OLCUTLER)
            print("   %-9s %-16s hedef=%-5s puan=%d [%s] %s"
                  % (r["olay_id"], r["sinif"], r["hedef_zorluk"], puan, tetik, r["metin"][:48]))
        print()

    print("=" * 66)
    if sorun:
        print("SONUC: %d denetim basarisiz. Yukaridaki satirlari duzeltip tekrar calistirin." % sorun)
    else:
        print("SONUC: tum denetimler gecti. Adim 4'e (uretim istemi) gecilebilir.")
    print("=" * 66)
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main())
