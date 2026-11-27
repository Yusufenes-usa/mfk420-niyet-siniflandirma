#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — degerlendiriciler arasi uyum (Adim 7 ve 8).

AMAC
  On kayit §6.1 (etiket uyumu) ve §6.2 (zorluk uyumu) hesaplari.
  Danismanin sarti: "oluşturulan mesajlarin dogrulugunu ve sinif
  etiketlerini bagimsiz degerlendiricilerle kontrol etmen gerekir."

BU BETIK YANITLAR GELMEDEN ONCE YAZILMIS VE COMMIT EDILMISTIR.
  Deney 3'te de ayni disiplin uygulandi. Gerekce: sonucu gorup analizi
  ona gore secmeyi engellemek. Hesaplanacak her sey (hangi katsayi,
  hangi guven araligi, hangi esik) ON KAYITTA yazili; bu betik onu
  uygular, secim yapmaz.

HESAPLANANLAR
  A) ETIKET UYUMU — 105 olay, uc etiketleyici
     A = tez sahibinin referans etiketi (korpus-700.tsv)
     B, C = iki bagimsiz degerlendirici
     - Cohen kappa: A-B, A-C, B-C
     - Fleiss kappa: uclu
     - Bootstrap %95 GA (10.000 yeniden ornekleme, tohum 42)
     - Landis & Koch bandi
     - Sinif bazli uyusmazlik dokumu
     - Uc etiketleyicinin de ayristigi olaylar
  B) ZORLUK UYUMU — 60 olay, iki derecelendirici
     A = arastirmacinin kolay/orta atamasi
     Z1 = bagimsiz derecelendirici
     - Cohen kappa, ham uyum, bootstrap GA
  C) ESIK DENETIMI (on kayit §6.3)
     etiket Fleiss kappa >= 0,70   |  zorluk Cohen kappa >= 0,60

GIRDI DOSYALARI (tests/deney5/dogrulama/)
  yanitlar-B.txt    etiketleme formu ciktisi
  yanitlar-C.txt    etiketleme formu ciktisi
  yanitlar-A.txt    arastirmaci zorluk atamasi (455 olay)
  yanitlar-Z1.txt   bagimsiz zorluk derecelendirmesi (60 olay)

CIKTI
  tests/deney5/dogrulama/kappa-sonuclar.json

KULLANIM
  python3 scripts/deney5_kappa.py
  python3 scripts/deney5_kappa.py --yalnizca etiket
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

TOHUM = 42
TEKRAR = 10000
DOGRULAMA = Path("tests/deney5/dogrulama")
SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]

# Landis & Koch (1977) bantlari
BANTLAR = [(0.00, "zayif"), (0.21, "orta altı"), (0.41, "orta"),
           (0.61, "onemli"), (0.81, "neredeyse tam")]


def bant(k):
    ad = "zayif"
    for esik, a in BANTLAR:
        if k >= esik:
            ad = a
    return ad


def yanit_oku(yol):
    """Form ciktisini ayristirir. Donen: {olay_id: secim}, ustbilgi."""
    if not Path(yol).exists():
        return None, None
    metin = Path(yol).read_text(encoding="utf-8")
    ust = {}
    for alan in ("etiketleyici", "surum", "baslangic", "bitis", "toplam_saniye"):
        m = re.search(r"^%s:\s*(.+)$" % alan, metin, re.M)
        if m:
            ust[alan] = m.group(1).strip()
    yanit, sure = {}, {}
    for satir in metin.split("\n"):
        p = satir.strip().split("|")
        if len(p) >= 3 and p[0].isdigit():
            yanit[p[1].strip()] = p[2].strip()
            if len(p) >= 4 and p[3].strip().isdigit():
                sure[p[1].strip()] = int(p[3])
    return {"yanit": yanit, "sure": sure, "ustbilgi": ust}, len(yanit)


def cohen(a, b, etiketler):
    """Cohen kappa. a ve b ayni uzunlukta etiket listeleri."""
    n = len(a)
    uyusan = sum(1 for x, y in zip(a, b) if x == y)
    po = uyusan / n
    sa = collections.Counter(a)
    sb = collections.Counter(b)
    pe = sum((sa[e] / n) * (sb[e] / n) for e in etiketler)
    k = (po - pe) / (1 - pe) if pe < 1 else 1.0
    return {"kappa": k, "ham": po, "beklenen": pe, "uyusan": uyusan,
            "n": n, "bant": bant(k)}


def fleiss(matris, etiketler):
    """Fleiss kappa. matris[i][e] = i. olay icin e etiketini veren sayisi."""
    N = len(matris)
    n = sum(matris[0].values())
    P = []
    for satir in matris:
        toplam = sum(v * (v - 1) for v in satir.values())
        P.append(toplam / (n * (n - 1)))
    Pbar = sum(P) / N
    pj = {e: sum(s.get(e, 0) for s in matris) / (N * n) for e in etiketler}
    Pe = sum(v * v for v in pj.values())
    k = (Pbar - Pe) / (1 - Pe) if Pe < 1 else 1.0
    return {"kappa": k, "Pbar": Pbar, "Pe": Pe, "bant": bant(k), "N": N, "n": n}


def bootstrap(islev, *diziler, tekrar=TEKRAR, tohum=TOHUM):
    """Yuzdelik bootstrap %95 GA. islev, ornekleme uygulanip kappa dondurur."""
    rng = np.random.default_rng(tohum)
    n = len(diziler[0])
    deger = np.empty(tekrar)
    for i in range(tekrar):
        idx = rng.integers(0, n, n)
        deger[i] = islev(*[[d[j] for j in idx] for d in diziler])
    return [float(np.percentile(deger, 2.5)), float(np.percentile(deger, 97.5))]


# --------------------------------------------------------------- A) ETIKET
def etiket_uyumu(sonuc):
    B, nB = yanit_oku(DOGRULAMA / "yanitlar-B.txt")
    C, nC = yanit_oku(DOGRULAMA / "yanitlar-C.txt")
    if B is None or C is None:
        print("ETIKET UYUMU: yanitlar-B.txt ve/veya yanitlar-C.txt yok, atlandi.")
        print("   beklenen yol: %s" % DOGRULAMA)
        return

    ornek = []
    with open(DOGRULAMA / "ornklem-105.tsv", encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                ornek.append(dict(zip(basliklar, ham.split("\t"))))

    eksikB = [r["olay_id"] for r in ornek if r["olay_id"] not in B["yanit"]]
    eksikC = [r["olay_id"] for r in ornek if r["olay_id"] not in C["yanit"]]
    if eksikB or eksikC:
        print("UYARI: eksik yanit — B %d, C %d. Yalnizca ortak olaylar kullanilir."
              % (len(eksikB), len(eksikC)))
    ortak = [r for r in ornek if r["olay_id"] in B["yanit"] and r["olay_id"] in C["yanit"]]

    gecersiz = [(r["olay_id"], B["yanit"][r["olay_id"]]) for r in ortak
                if B["yanit"][r["olay_id"]] not in SINIFLAR]
    gecersiz += [(r["olay_id"], C["yanit"][r["olay_id"]]) for r in ortak
                 if C["yanit"][r["olay_id"]] not in SINIFLAR]
    if gecersiz:
        sys.exit("izinli sinif kumesi disinda yanit: %s" % gecersiz[:5])

    a = [r["sinif_A"] for r in ortak]
    b = [B["yanit"][r["olay_id"]] for r in ortak]
    c = [C["yanit"][r["olay_id"]] for r in ortak]

    print("=" * 74)
    print("A) ETIKET UYUMU — %d olay, uc etiketleyici" % len(ortak))
    print("=" * 74)
    print()

    ikili = {}
    for ad, x, y in (("A-B", a, b), ("A-C", a, c), ("B-C", b, c)):
        k = cohen(x, y, SINIFLAR)
        k["ga"] = bootstrap(lambda p, q: cohen(p, q, SINIFLAR)["kappa"], x, y)
        ikili[ad] = k
        print("   %-5s kappa = %.3f  [%.3f-%.3f]   ham uyum %%%.1f  (%d/%d)  %s"
              % (ad, k["kappa"], k["ga"][0], k["ga"][1], 100 * k["ham"],
                 k["uyusan"], k["n"], k["bant"]))

    matris = [collections.Counter([x, y, z]) for x, y, z in zip(a, b, c)]
    for m in matris:
        for e in SINIFLAR:
            m.setdefault(e, 0)
    f = fleiss(matris, SINIFLAR)

    def fleiss_ornek(ia, ib, ic):
        mm = [collections.Counter([x, y, z]) for x, y, z in zip(ia, ib, ic)]
        for m in mm:
            for e in SINIFLAR:
                m.setdefault(e, 0)
        return fleiss(mm, SINIFLAR)["kappa"]

    f["ga"] = bootstrap(fleiss_ornek, a, b, c)
    print()
    print("   Fleiss kappa = %.3f  [%.3f-%.3f]   %s"
          % (f["kappa"], f["ga"][0], f["ga"][1], f["bant"]))

    uc_ayni = sum(1 for x, y, z in zip(a, b, c) if x == y == z)
    ikisi = sum(1 for x, y, z in zip(a, b, c)
                if len({x, y, z}) == 2)
    uc_farkli = sum(1 for x, y, z in zip(a, b, c) if len({x, y, z}) == 3)
    print("   ucu ayni %d   ikisi ayni %d   ucu farkli %d"
          % (uc_ayni, ikisi, uc_farkli))
    print()

    print("   SINIF BAZLI UYUSMAZLIK (referans A'ya gore)")
    print("   %-16s %6s %9s %9s" % ("sinif", "olay", "B uyusan", "C uyusan"))
    sinif_dok = {}
    for s in SINIFLAR:
        idx = [i for i, x in enumerate(a) if x == s]
        if not idx:
            continue
        ub = sum(1 for i in idx if b[i] == s)
        uc = sum(1 for i in idx if c[i] == s)
        sinif_dok[s] = {"olay": len(idx), "B_uyusan": ub, "C_uyusan": uc}
        print("   %-16s %6d %9d %9d" % (s, len(idx), ub, uc))
    print()

    ayrisan = [{"olay_id": r["olay_id"], "metin": r["metin"], "A": x, "B": y, "C": z,
                "bant": r["bant"], "bolme": r["bolme"]}
               for r, x, y, z in zip(ortak, a, b, c) if len({x, y, z}) > 1]
    print("   UYUSMAZLIK LISTESI: %d olay" % len(ayrisan))
    for d in ayrisan[:12]:
        print("   %-12s A=%-15s B=%-15s C=%-15s" % (d["olay_id"], d["A"], d["B"], d["C"]))
        print("                %s" % d["metin"][:62])
    if len(ayrisan) > 12:
        print("   ... (%d tanesi daha, JSON ciktisinda)" % (len(ayrisan) - 12))
    print()

    sonuc["etiket"] = {"n": len(ortak), "ikili": ikili, "fleiss": f,
                       "ucu_ayni": uc_ayni, "ikisi_ayni": ikisi, "ucu_farkli": uc_farkli,
                       "sinif_dokumu": sinif_dok, "uyusmazliklar": ayrisan,
                       "sure_B": B["ustbilgi"].get("toplam_saniye"),
                       "sure_C": C["ustbilgi"].get("toplam_saniye")}


# --------------------------------------------------------------- B) ZORLUK
def zorluk_uyumu(sonuc):
    A, _ = yanit_oku(DOGRULAMA / "yanitlar-A.txt")
    Z, _ = yanit_oku(DOGRULAMA / "yanitlar-Z1.txt")
    if A is None or Z is None:
        print("ZORLUK UYUMU: yanitlar-A.txt ve/veya yanitlar-Z1.txt yok, atlandi.")
        return

    ornek = []
    with open(DOGRULAMA / "ornklem-60-zorluk.tsv", encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                ornek.append(dict(zip(basliklar, ham.split("\t"))))

    ortak = [r for r in ornek if r["olay_id"] in A["yanit"] and r["olay_id"] in Z["yanit"]]
    if len(ortak) < len(ornek):
        print("UYARI: %d/%d olay eslesti." % (len(ortak), len(ornek)))

    etiketler = ["kolay", "orta"]
    a = [A["yanit"][r["olay_id"]] for r in ortak]
    z = [Z["yanit"][r["olay_id"]] for r in ortak]
    kotu = [(r["olay_id"], x) for r, x in zip(ortak, a + z) if x not in etiketler]
    if kotu:
        sys.exit("kolay/orta disinda yanit: %s" % kotu[:5])

    k = cohen(a, z, etiketler)
    k["ga"] = bootstrap(lambda p, q: cohen(p, q, etiketler)["kappa"], a, z)

    print("=" * 74)
    print("B) ZORLUK UYUMU — %d olay, arastirmaci (A) vs bagimsiz (Z1)" % len(ortak))
    print("=" * 74)
    print()
    print("   Cohen kappa = %.3f  [%.3f-%.3f]   ham uyum %%%.1f  (%d/%d)  %s"
          % (k["kappa"], k["ga"][0], k["ga"][1], 100 * k["ham"], k["uyusan"], k["n"], k["bant"]))
    kafes = collections.Counter(zip(a, z))
    print()
    print("   %-12s %8s %8s" % ("A \\ Z1", "kolay", "orta"))
    for e in etiketler:
        print("   %-12s %8d %8d" % (e, kafes[(e, "kolay")], kafes[(e, "orta")]))
    print()
    sonuc["zorluk"] = {"n": len(ortak), "cohen": k,
                       "kafes": {"%s|%s" % kk: v for kk, v in kafes.items()},
                       "sure_Z1": Z["ustbilgi"].get("toplam_saniye")}


# --------------------------------------------------------------- C) ESIKLER
def esik_denetimi(sonuc):
    print("=" * 74)
    print("C) ESIK DENETIMI — on kayit §6.3 (sonuctan bagimsiz, baglayici)")
    print("=" * 74)
    print()
    gecti = True
    if "etiket" in sonuc:
        k = sonuc["etiket"]["fleiss"]["kappa"]
        ok = k >= 0.70
        gecti &= ok
        print("   %s etiket Fleiss kappa = %.3f  (esik >= 0,70)"
              % ("GECTI " if ok else "HATA  ", k))
        if not ok:
            print("          -> korpus ana deney icin kullanilmaz; sinif sinirlari")
            print("             (K1-K3) revize edilip yeniden olculur.")
    else:
        print("   atlandi: etiket yanitlari yok")
    if "zorluk" in sonuc:
        k = sonuc["zorluk"]["cohen"]["kappa"]
        ok = k >= 0.60
        gecti &= ok
        print("   %s zorluk Cohen kappa = %.3f  (esik >= 0,60)"
              % ("GECTI " if ok else "HATA  ", k))
        if not ok:
            print("          -> zorluk kirilimi yayimlanmaz; yalnizca mekanik")
            print("             standart/zor ayrimi raporlanir.")
    else:
        print("   atlandi: zorluk yanitlari yok")
    print()
    return gecti


def main():
    ap = argparse.ArgumentParser(description="Deney 5 uyum hesaplari")
    ap.add_argument("--yalnizca", choices=["etiket", "zorluk"])
    a = ap.parse_args()

    print()
    print("DENEY 5 — DEGERLENDIRICILER ARASI UYUM")
    print("bootstrap %d yeniden ornekleme, tohum %d" % (TEKRAR, TOHUM))
    print()

    sonuc = {"tekrar": TEKRAR, "tohum": TOHUM}
    if a.yalnizca != "zorluk":
        etiket_uyumu(sonuc)
    if a.yalnizca != "etiket":
        zorluk_uyumu(sonuc)
    esik_denetimi(sonuc)

    if len(sonuc) > 2:
        yol = DOGRULAMA / "kappa-sonuclar.json"
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=1)
        print("yazildi: %s" % yol)
    else:
        print("Hicbir yanit dosyasi bulunamadi; JSON yazilmadi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
