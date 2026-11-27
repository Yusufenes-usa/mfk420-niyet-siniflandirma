#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mesaj zorluk seviyesi mekanik puanlayicisi (Deney 5 on kayit eki).

AMAC
  "kolay / orta / zor" etiketlerinin kisisel yoruma dayanmasini onlemek.
  Danisman geri donutu (27 Kasim 2026): "kolay, orta ve zor etiketlerinin
  hangi olcutlere gore verildiginin onceden belirlenmesi. Boylece zorluk
  degerlendirmesi kisisel yoruma dayali kalmaz."

  Bu betik her mesaja bes olcutten puan verir ve puani zorluk bandina
  cevirir. Hicbir olcut yargi gerektirmez; hepsi metinden mekanik olarak
  hesaplanir. Ayni metin her zaman ayni puani alir.

OLCUTLER (her biri 1 puan)
  O1  Bicim sapmasi    : mesaj kucuk harfle basliyor VEYA sonunda
                         noktalama (. ? !) yok.
  O2  Kisalik          : 3 sozcuk veya daha kisa.
  O3  Desen bosluğu    : temel cizgi kural listesindeki hicbir desen
                         eslesmiyor (anahtar_kelime_temel.KURALLAR).
  O4  Cok istek        : iki veya daha fazla soru/istek gostergesi var.
  O5  Olumsuzlama/kosul: olumsuzlama veya kosul ifadesi var.

PUAN -> MEKANIK BANT
  0-1 puan -> standart
  2+  puan -> zor

IKI KATMANLI TASARIMIN GEREKCESI
  Esik taramasi (on calisma, 281 olay) su sonucu verdi:

      elle etiket     ortalama puan
      kolay           0,39
      orta            0,55
      zor             2,05

  Cetvel "zor" bandini net ayirir, ancak "kolay" ile "orta" arasinda
  AYIRT EDICI DEGILDIR; iki bandin puan dagilimi ortusur. Sebebi
  yapisaldir: zorluk yuzeysel ozelliklerden (yazim sapmasi, kisalik,
  anahtar kelime boslugu) dogar ve olculebilir; kolay/orta ayrimi ise
  niyetin CIKARIM gerektirip gerektirmemesiyle ilgilidir ve metnin
  yuzeyinde iz birakmaz.

  Bu nedenle zorluk iki katmanda belirlenir:

    1. MEKANIK KATMAN (bu betik, yargi icermez)
         puan >= 2  ->  zor.  Bu karar tartismaya kapalidir.
    2. ANLAMSAL KATMAN (yazili olcut, arastirmaci uygular)
         puan < 2 olan mesajlar icin:
           kolay : niyet, mesajdaki sozcuklerden dogrudan okunur;
                   sinifi belirlemek icin varsayim gerekmez.
           orta  : niyet cikarim gerektirir; mesaj bir durum veya kosul
                   anlatir ve istek bundan turetilir, VEYA mesaj birden
                   fazla sinifa yakin durur.
         Bu katman icin 60 olaylik katmanli ornek bagimsiz bir
         degerlendiriciye yeniden derecelendirtilir ve Cohen kappa
         raporlanir (Deney 3 ile ayni disiplin).

  Boylece "zor" tamamen nesnel, "kolay/orta" ayrimi ise yazili olcute
  dayali ve uyum katsayisiyla denetlenmis olur.

ESIK KALIBRASYONU
  zor esigi (>= 2), on calismanin elle verilmis etiketleriyle en yuksek
  ayirt ediciligi veren deger olarak bir kez secilmis ve DONDURULMUSTUR.
  Yeni 700 olaylik Deney 5 korpusunda degistirilmeyecektir.
  Kalibrasyon kaydi: --rapor ciktisi, docs/deney5-on-kayit.md EK-A.

OLCUT O3 HAKKINDA UYARI
  O3 (desen boslugu) temel cizgi kural listesine dayanir. Desen
  eslesmeyen bir mesaji temel cizgi zaten 'diger' olarak siniflar;
  dolayisiyla O3, temel cizginin hatasiyla YAPISAL OLARAK iliskilidir.
  Sonuc: "temel cizgi zor mesajlarda daha kotu" bulgusu kismen tanim
  geregidir ve betimsel olarak sunulmalidir. Dil modeli bu desenleri
  kullanmadigi icin modelin zorluk kirilimi bu sorundan etkilenmez.
  Bu uyari tez ve makale metnine aynen alinacaktir.

KULLANIM
  # Tek mesaj
  python3 scripts/zorluk_puanla.py --metin "kac tl"

  # TSV dosyasi (olay_id <TAB> metin [<TAB> ... <TAB> zorluk])
  python3 scripts/zorluk_puanla.py --girdi tests/deney5/korpus.tsv \
      --cikti tests/deney5/korpus-zorluk.tsv

  # Mevcut korpusla uyum raporu (kalibrasyon kaniti)
  python3 scripts/zorluk_puanla.py --rapor /home/claude/korpus/korpus.json

Bagimlilik yoktur; yalnizca standart kutuphane.
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# anahtar_kelime_temel ayni dizinde; desen listesini oradan aliyoruz ki
# iki yerde ayri ayri bakim gerekmesin.
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from anahtar_kelime_temel import sade, sinifla
except ImportError as e:  # pragma: no cover
    sys.exit("anahtar_kelime_temel.py bulunamadi: %s" % e)


# ---------------------------------------------------------------- olcutler

SON_NOKTALAMA = (".", "?", "!", "…")

# O6: Turkce'ye ozgu harfler
TURKCE_OZEL = set("şğıüöçŞĞİÜÖÇ")

# O4: soru / istek gostergeleri. Sade (ASCII'ye indirgenmis) metin uzerinde
# aranir ve GECIS SAYISI toplanir (ayri desen sayisi degil), cunku iki ayni
# soru eki iki ayri talep demektir: "... var mi, ... var mi?"
#
# DIKKAT: r"\bvar\b" bilerek listede DEGILDIR. Turkcede "var mi" tek bir soru
# yapisidir; hem "var" hem "mi" sayilirsa her siradan soru iki talep gorunur.
# On calismada olculdu: korpustaki 23 "var mi" mesajinin 22'si bu yuzden O4
# tetikliyordu, oysa elle etiketleri 6 kolay / 13 orta / 3 zor idi.
ISTEK_GOSTERGE = [
    r"\bmi\b", r"\bmisin\b", r"\bmiyim\b", r"\bmiyiz\b", r"\bmisiniz\b",
    r"\bmusunuz\b", r"\bmuyum\b", r"\bmuyuz\b", r"\bmusun\b",
    r"\bnedir\b", r"\bne kadar\b", r"\bnasil\b", r"\bkac\b", r"\bhangi\b",
    r"\bne zaman\b",
]

# O4: "bide / bir de / ayrica / hem de" tek basina ikinci istek sayilir,
# cunku Turkcede ek bir talebi isaretler.
IKINCI_ISTEK_BELIRTECI = [r"\bbide\b", r"\bbir de\b", r"\bayrica\b", r"\bhem de\b"]

# O5: olumsuzlama ve kosul
OLUMSUZ_KOSUL = [
    r"\bistemiyorum\b", r"\bistemem\b", r"\bistemedim\b",
    r"\balmayacagim\b", r"\buzatmayacagim\b", r"\byenilemeyecegim\b",
    r"\bgelemiyorum\b", r"\bgelemeyecegim\b",
    r"\bolmasin\b", r"\bolmazsa\b", r"\byoksa\b", r"\bgerekmiyor\b",
    r"\bvazgec", r"\byerine\b", r"\bdegil\b", r"\bkalsin\b", r"\bsadece\b",
]


def _sozcukler(metin):
    return [s for s in re.split(r"\s+", metin.strip()) if s]


def _ilk_harf_kucuk(metin):
    for ch in metin:
        if ch.isalpha():
            return ch.islower()
    return False


def o1_bicim_sapmasi(metin):
    """Kucuk harfle basliyor veya sonda noktalama yok."""
    d = metin.strip()
    if not d:
        return 0, []
    neden = []
    if _ilk_harf_kucuk(d):
        neden.append("kucuk harfle basliyor")
    if not d.endswith(SON_NOKTALAMA):
        neden.append("sonda noktalama yok")
    return (1 if neden else 0), neden


def o2_kisalik(metin):
    n = len(_sozcukler(metin))
    return (1, ["%d sozcuk" % n]) if n <= 3 else (0, [])


def o3_desen_boslugu(metin):
    """Temel cizgi desen listesinde hicbir eslesme yok.

    anahtar_kelime_temel.sinifla() eslesme bulamazsa ('diger', None)
    dondurur. Kendi eslestirmemizi yazmak yerine onu cagiriyoruz; boylece
    olcut, Deney 2'de olculen temel cizgiyle birebir ayni desen listesine
    dayanir ve iki yerde bakim gerekmez.
    """
    _sinif, desen = sinifla(metin)
    return (0, []) if desen else (1, ["desen eslesmesi yok"])


def o4_cok_istek(metin):
    s = sade(metin)
    for d in IKINCI_ISTEK_BELIRTECI:
        if re.search(d, s):
            return 1, ["ek talep belirteci"]
    # Gecis sayisi: ayni soru eki iki kez geciyorsa iki talep sayilir.
    adet = sum(len(re.findall(d, s)) for d in ISTEK_GOSTERGE)
    if adet >= 2:
        return 1, ["%d istek gostergesi" % adet]
    if s.count("?") >= 2:
        return 1, ["iki soru isareti"]
    return 0, []


def o5_olumsuz_kosul(metin):
    s = sade(metin)
    for d in OLUMSUZ_KOSUL:
        if re.search(d, s):
            return 1, ["olumsuzlama/kosul"]
    return 0, []


def o6_ascii_indirgeme(metin):
    """Turkce'ye ozgu harf hic kullanilmamis.

    Uc sozcuk veya daha uzun dogal bir Turkce cumlede s, g, i, u, o, c
    harflerinden en az biri neredeyse her zaman bulunur. Hicbiri yoksa metin
    ASCII'ye indirgenmis (klavye/acele kaynakli) demektir.

    On calismada olculdu: bu olcutu tetikleyen 48 olayin 40'i elle 'zor'
    etiketlidir (%83). O1 yalnizca buyuk/kucuk harf ve noktalamaya baktigi
    icin yazim sapmasinin bu bicimi cetvelde hic olculmuyordu.
    """
    sozcuk = re.findall(r"[^\W\d_]+", metin, flags=re.UNICODE)
    if len(sozcuk) < 3:
        return 0, []
    if set(metin) & TURKCE_OZEL:
        return 0, []
    return 1, ["Turkce ozel harf yok"]


OLCUTLER = [
    ("O1", "bicim sapmasi", o1_bicim_sapmasi),
    ("O2", "kisalik", o2_kisalik),
    ("O3", "desen boslugu", o3_desen_boslugu),
    ("O4", "cok istek", o4_cok_istek),
    ("O5", "olumsuzlama/kosul", o5_olumsuz_kosul),
    ("O6", "ASCII indirgeme", o6_ascii_indirgeme),
]

# DONDURULMUS esik. Degistirilmeyecek.
ESIK_ZOR = 2


def banda_cevir(puan):
    """Mekanik bant. 'kolay' ile 'orta' ayrimi bu betigin isi degildir;
    yukaridaki iki katmanli tasarim gerekcesine bakiniz."""
    return "zor" if puan >= ESIK_ZOR else "standart"


def puanla(metin):
    """Donen deger: (puan, bant, {kod: (puan, [neden])})."""
    ayrinti = {}
    toplam = 0
    for kod, _ad, islev in OLCUTLER:
        p, neden = islev(metin)
        ayrinti[kod] = (p, neden)
        toplam += p
    return toplam, banda_cevir(toplam), ayrinti


# ------------------------------------------------------------------ raporlama

def rapor(yol):
    """On calismanin elle verilmis etiketleriyle gecerlilik raporu.

    Mekanik katman yalnizca 'zor' / 'standart' ayrimi yaptigi icin rapor da
    bu ikili ayrim uzerinden kurulur: elle 'zor' denen mesajlari cetvel ne
    kadar yakaliyor, elle 'kolay'/'orta' denenleri ne kadar dogru biciminde
    standart birakiyor.
    """
    kayit = json.load(open(yol, encoding="utf-8"))
    dg = dy = yg = yy = 0  # dogru/yanlis x zor/standart
    puanlar = {"kolay": [], "orta": [], "zor": []}

    for r in kayit:
        elle = r.get("zorluk", "")
        if elle not in puanlar:
            continue
        puan, bant, _a = puanla(r["metin"])
        puanlar[elle].append(puan)
        elle_zor = (elle == "zor")
        cetvel_zor = (bant == "zor")
        if elle_zor and cetvel_zor:
            dg += 1
        elif elle_zor and not cetvel_zor:
            dy += 1
        elif not elle_zor and cetvel_zor:
            yg += 1
        else:
            yy += 1

    n = dg + dy + yg + yy
    print("ZORLUK CETVELI — ON CALISMA GECERLILIK RAPORU")
    print("kaynak: %s   degerlendirilen: %d olay\n" % (yol, n))

    print("1) PUAN ORTALAMALARI (ayirt edicilik kaniti)")
    print("   %-8s %6s %8s" % ("etiket", "n", "ort. puan"))
    for e in ("kolay", "orta", "zor"):
        p = puanlar[e]
        print("   %-8s %6d %8.2f" % (e, len(p), sum(p) / len(p) if p else 0.0))
    print("   -> 'zor' ayrisiyor; 'kolay' ile 'orta' ayrismiyor.")
    print("      Bu nedenle mekanik katman yalnizca zor/standart ayrimi yapar.\n")

    print("2) IKILI AYRIM (elle 'zor' = pozitif sinif)")
    print("   %-22s %6s %6s" % ("", "zor", "standart"))
    print("   %-22s %6d %6d" % ("elle zor", dg, dy))
    print("   %-22s %6d %6d" % ("elle kolay/orta", yg, yy))
    kesinlik = dg / (dg + yg) if (dg + yg) else 0.0
    duyarlilik = dg / (dg + dy) if (dg + dy) else 0.0
    f1 = (2 * kesinlik * duyarlilik / (kesinlik + duyarlilik)) if (kesinlik + duyarlilik) else 0.0
    print()
    print("   kesinlik (precision) : %%%.1f" % (100 * kesinlik))
    print("   duyarlilik (recall)  : %%%.1f" % (100 * duyarlilik))
    print("   F1                   : %.3f" % f1)
    print("   genel isabet         : %d/%d = %%%.1f" % (dg + yy, n, 100.0 * (dg + yy) / n))
    print()

    print("3) OLCUT TETIKLENME SIKLIGI")
    for kod, ad, _i in OLCUTLER:
        t = sum(1 for r in kayit if puanla(r["metin"])[2][kod][0])
        print("   %s  %-20s %3d/%d  %%%.1f" % (kod, ad, t, len(kayit), 100.0 * t / len(kayit)))


def dosya_isle(girdi, cikti):
    satirlar = []
    with open(girdi, encoding="utf-8") as f:
        for ham in f:
            ham = ham.rstrip("\n")
            if not ham.strip():
                continue
            alan = ham.split("\t")
            if len(alan) < 2:
                sys.exit("en az iki sutun gerekli (olay_id, metin): %r" % ham[:60])
            puan, bant, ayrinti = puanla(alan[1])
            tetik = ";".join(k for k, _a, _i in OLCUTLER if ayrinti[k][0])
            satirlar.append(alan[:2] + [str(puan), bant, tetik])

    baslik = "olay_id\tmetin\tzorluk_puani\tzorluk\ttetiklenen_olcutler\n"
    govde = "".join("\t".join(s) + "\n" for s in satirlar)
    if cikti:
        with open(cikti, "w", encoding="utf-8") as f:
            f.write(baslik)
            f.write(govde)
        print("%d satir yazildi: %s" % (len(satirlar), cikti))
    else:
        sys.stdout.write(baslik)
        sys.stdout.write(govde)


def main():
    ap = argparse.ArgumentParser(description="Mesaj zorluk seviyesi mekanik puanlayicisi")
    ap.add_argument("--metin", help="tek mesaji puanla")
    ap.add_argument("--girdi", help="TSV dosyasi (olay_id <TAB> metin ...)")
    ap.add_argument("--cikti", help="TSV cikti yolu")
    ap.add_argument("--rapor", help="korpus.json ile uyum tablosu")
    a = ap.parse_args()

    if a.metin:
        puan, bant, ayrinti = puanla(a.metin)
        print("metin : %s" % a.metin)
        print("puan  : %d  ->  %s" % (puan, bant))
        for kod, ad, _i in OLCUTLER:
            p, neden = ayrinti[kod]
            isaret = "X" if p else "."
            ek = ("  (%s)" % ", ".join(neden)) if neden else ""
            print("  [%s] %s %-20s%s" % (isaret, kod, ad, ek))
    elif a.rapor:
        rapor(a.rapor)
    elif a.girdi:
        dosya_isle(a.girdi, a.cikti)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
