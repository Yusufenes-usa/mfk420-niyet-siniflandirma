#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — metrik hesabi (Adim 12).

AMAC
  On kayit §7.3'te sayilan metriklerin tamamini hesaplar ve tek bir JSON'a
  yazar. Danismanin acikca istedikleri: her sinif icin Precision, Recall,
  F1; Macro F1; Confusion Matrix. Bunlara ek olarak on kayitta yazili
  bootstrap guven araliklari, esik taramasi ve kalibrasyon.

  BU BETIK SECIM YAPMAZ. Neyin hesaplanacagi on kayitta yazili; betik
  uygular. Veri okuma ve birlestirme ayri betikte (deney5_model_oku.py)
  yapilmistir; bu ayrim bilerek korunmustur.

KARSILASTIRMA TABANI — adil olmasi icin
  Klasik yontemler egitim+dogrulama (595 oge) uzerinde grup bazli 5 katli
  CV ile olculdu. Dil modeli egitilmedigi icin ayni 595 ogede dogrudan
  degerlendirilir; boylece iki aile AYNI OGELER uzerinde karsilastirilir.
  Ayrica muhurlu test bolmesi (105 oge) ve korpusun tamami (700) ayri
  raporlanir.

TEKNIK HATA
  D5K-413-4 uc denemede de Dogrula dugumunden gecemedi ve insan
  incelemesine isaretlendi. Siniflandirma metrikleri bu olay HARIC
  hesaplanir; ayrica teknik hata orani ve "teknik hatayi yanlis sayarak"
  ikinci bir dogruluk degeri raporlanir.

ZORLUK KIRILIMI
  Mekanik bant (standart / zor) her zaman hesaplanir. Uclu bant
  (kolay / orta / zor) ancak arastirmacinin atamasi
  tests/deney5/dogrulama/yanitlar-A.txt olarak geldiginde eklenir.

CIKTI
  tests/deney5/sonuclar.json

KULLANIM
  python3 scripts/deney5_metrik.py
"""

import collections
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

TOHUM = 42
TEKRAR = 10000
ESIK = 0.70
ESIKLER = [0.50, 0.60, 0.70, 0.80, 0.90]
SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]
D5 = Path("tests/deney5")


# ----------------------------------------------------------------- metrik
def metrikler(gercek, tahmin):
    n = len(gercek)
    dogru = sum(1 for g, t in zip(gercek, tahmin) if g == t)
    sinif, f1ler = {}, []
    for s in SINIFLAR:
        tp = sum(1 for g, t in zip(gercek, tahmin) if g == s and t == s)
        fp = sum(1 for g, t in zip(gercek, tahmin) if g != s and t == s)
        fn = sum(1 for g, t in zip(gercek, tahmin) if g == s and t != s)
        kes = tp / (tp + fp) if (tp + fp) else 0.0
        duy = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * kes * duy / (kes + duy) if (kes + duy) else 0.0
        sinif[s] = {"kesinlik": kes, "duyarlilik": duy, "f1": f1,
                    "destek": tp + fn, "tp": tp, "fp": fp, "fn": fn}
        f1ler.append(f1)
    makro = sum(f1ler) / len(f1ler)
    agirlik = sum(sinif[s]["f1"] * sinif[s]["destek"] for s in SINIFLAR) / n if n else 0.0
    matris = [[sum(1 for g, t in zip(gercek, tahmin) if g == a and t == b)
               for b in SINIFLAR] for a in SINIFLAR]
    return {"n": n, "dogru": dogru, "dogruluk": dogru / n if n else 0.0,
            "makro_f1": makro, "agirlikli_f1": agirlik,
            "sinif": sinif, "matris": matris}


def bootstrap_ga(gercek, tahmin, tekrar=TEKRAR, tohum=TOHUM):
    rng = np.random.default_rng(tohum)
    g, t = np.array(gercek), np.array(tahmin)
    n = len(g)
    dog = np.empty(tekrar)
    mak = np.empty(tekrar)
    for i in range(tekrar):
        idx = rng.integers(0, n, n)
        gg, tt = g[idx], t[idx]
        dog[i] = float((gg == tt).mean())
        f1ler = []
        for s in SINIFLAR:
            tp = int(((gg == s) & (tt == s)).sum())
            fp = int(((gg != s) & (tt == s)).sum())
            fn = int(((gg == s) & (tt != s)).sum())
            kes = tp / (tp + fp) if (tp + fp) else 0.0
            duy = tp / (tp + fn) if (tp + fn) else 0.0
            f1ler.append(2 * kes * duy / (kes + duy) if (kes + duy) else 0.0)
        mak[i] = float(np.mean(f1ler))
    p = lambda a: [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]
    return {"dogruluk_ga": p(dog), "makro_f1_ga": p(mak)}


def esik_taramasi(kayit):
    satir = []
    n = len(kayit)
    for e in ESIKLER:
        oto = [r for r in kayit if r["guven"] >= e]
        d = sum(1 for r in oto if r["dogru"])
        satir.append({
            "esik": e, "otomatik": len(oto),
            "kapsam": len(oto) / n if n else 0.0,
            "otomatik_dogruluk": d / len(oto) if oto else 0.0,
            "personele": n - len(oto),
            "kacak_hata": len(oto) - d,
        })
    return satir


def kalibrasyon(kayit, kova=10):
    guven = np.array([r["guven"] for r in kayit])
    dogru = np.array([1.0 if r["dogru"] else 0.0 for r in kayit])
    brier = float(np.mean((guven - dogru) ** 2))
    kenar = np.linspace(0.0, 1.0, kova + 1)
    ece, kovalar = 0.0, []
    for i in range(kova):
        alt, ust = kenar[i], kenar[i + 1]
        m = (guven > alt) & (guven <= ust) if i else (guven >= alt) & (guven <= ust)
        if not m.any():
            continue
        og, od = float(guven[m].mean()), float(dogru[m].mean())
        ece += (m.sum() / len(guven)) * abs(og - od)
        kovalar.append({"alt": float(alt), "ust": float(ust), "n": int(m.sum()),
                        "ort_guven": og, "ort_dogruluk": od, "fark": og - od})
    # nokta-cift serisel korelasyon = Pearson(guven, dogru)
    r = float(np.corrcoef(guven, dogru)[0, 1])
    return {"ece": ece, "brier": brier, "ort_guven": float(guven.mean()),
            "ort_dogruluk": float(dogru.mean()),
            "fark_guven_eksi_dogruluk": float(guven.mean() - dogru.mean()),
            "korelasyon_r": r, "kovalar": kovalar}


# ------------------------------------------------------------------- veri
def yukle():
    kayit = []
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        bas = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                kayit.append(dict(zip(bas, ham.split("\t"))))
    for r in kayit:
        r["teknik_hata"] = r["dogru_mu"] == "teknik_hata"
        r["dogru"] = r["dogru_mu"] == "evet"
        r["guven"] = float(r["model_guveni"]) if r["model_guveni"] else None
    return kayit


def korpus_satirlari():
    """Deney 5 korpusunu okur (olay_id, sinif, kaynak, tohum_id, metin)."""
    import csv
    with open(D5 / "korpus-700.tsv", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def arastirmaci_zorlugu():
    """yanitlar-A.txt varsa kolay/orta atamasini dondurur."""
    yol = D5 / "dogrulama" / "yanitlar-A.txt"
    if not yol.exists():
        return None
    atama = {}
    for satir in yol.read_text(encoding="utf-8").split("\n"):
        p = satir.strip().split("|")
        if len(p) >= 3 and p[0].isdigit():
            atama[p[1].strip()] = p[2].strip()
    return atama or None


def main():
    kayit = yukle()
    th = [r for r in kayit if r["teknik_hata"]]
    sin = [r for r in kayit if not r["teknik_hata"]]

    print("=" * 78)
    print("DENEY 5 — METRIKLER  (bootstrap %d, tohum %d)" % (TEKRAR, TOHUM))
    print("=" * 78)
    print()
    print("Korpus %d olay | siniflanan %d | teknik hata %d (%%%.2f)"
          % (len(kayit), len(sin), len(th), 100.0 * len(th) / len(kayit)))
    print()

    sonuc = {"tohum": TOHUM, "bootstrap": TEKRAR, "siniflar": SINIFLAR,
             "korpus": len(kayit), "siniflanan": len(sin),
             "teknik_hata": {"adet": len(th), "oran": len(th) / len(kayit),
                             "olaylar": [r["olay_id"] for r in th]}}

    # --- uc degerlendirme tabani ---
    tabanlar = {
        "tamami_700": sin,
        "egitim_dogrulama_595": [r for r in sin if r["bolme"] in ("egitim", "dogrulama")],
        "muhurlu_test_105": [r for r in sin if r["bolme"] == "test"],
    }
    sonuc["model"] = {}
    print("DIL MODELI — uc degerlendirme tabani")
    print("   %-26s %6s %10s %10s %22s" % ("taban", "n", "dogruluk", "Macro F1", "Macro F1 %95 GA"))
    for ad, alt in tabanlar.items():
        g = [r["sinif"] for r in alt]
        t = [r["model_tahmini"] for r in alt]
        m = metrikler(g, t)
        ga = bootstrap_ga(g, t)
        m["ga"] = ga
        sonuc["model"][ad] = m
        print("   %-26s %6d %9.1f%% %10.3f   [%.3f - %.3f]"
              % (ad, m["n"], 100 * m["dogruluk"], m["makro_f1"],
                 ga["makro_f1_ga"][0], ga["makro_f1_ga"][1]))
    print()
    print("   teknik hatayi yanlis sayarak (700 uzerinden): %%%.1f"
          % (100.0 * sonuc["model"]["tamami_700"]["dogru"] / len(kayit)))
    print()

    # --- sinif bazli (tamami) ---
    m = sonuc["model"]["tamami_700"]
    print("SINIF BAZLI — korpusun tamami (%d olay)" % m["n"])
    print("   %-16s %6s %10s %11s %8s" % ("sinif", "destek", "kesinlik", "duyarlilik", "F1"))
    for s in SINIFLAR:
        c = m["sinif"][s]
        print("   %-16s %6d %9.1f%% %10.1f%% %8.3f"
              % (s, c["destek"], 100 * c["kesinlik"], 100 * c["duyarlilik"], c["f1"]))
    print("   %-16s %6d %9s %10s %8.3f" % ("MAKRO", m["n"], "", "", m["makro_f1"]))
    print()

    # --- karisiklik matrisi ---
    print("KARISIKLIK MATRISI (satir = gercek, sutun = tahmin)")
    print("   %-16s" % "" + "".join("%9s" % s[:8] for s in SINIFLAR))
    for i, s in enumerate(SINIFLAR):
        print("   %-16s" % s[:15] + "".join("%9d" % m["matris"][i][j]
                                            for j in range(len(SINIFLAR))))
    print()

    # --- esik taramasi (EKSEN 2) ---
    tarama = esik_taramasi(sin)
    sonuc["esik_taramasi"] = tarama
    print("ESIK TARAMASI — Eksen 2")
    print("   %5s %10s %9s %15s %11s %7s"
          % ("esik", "otomatik", "kapsam", "oto.dogruluk", "personele", "kacak"))
    for t in tarama:
        print("   %5.2f %10d %8.1f%% %14.1f%% %11d %7d"
              % (t["esik"], t["otomatik"], 100 * t["kapsam"],
                 100 * t["otomatik_dogruluk"], t["personele"], t["kacak_hata"]))
    print()

    # --- kalibrasyon ---
    kal = kalibrasyon(sin)
    sonuc["kalibrasyon"] = kal
    print("KALIBRASYON")
    print("   ECE %.4f   Brier %.4f   r = %.3f" % (kal["ece"], kal["brier"], kal["korelasyon_r"]))
    print("   ortalama guven %.3f  vs  dogruluk %.3f   fark %+.3f  (%s)"
          % (kal["ort_guven"], kal["ort_dogruluk"], kal["fark_guven_eksi_dogruluk"],
             "asiri guvenli" if kal["fark_guven_eksi_dogruluk"] > 0 else "az guvenli"))
    print()

    # --- zorluk kirilimi ---
    mek = {}
    for b in ("standart", "zor"):
        alt = [r for r in sin if r["bant"] == b]
        d = sum(1 for r in alt if r["dogru"])
        mek[b] = {"n": len(alt), "dogru": d, "dogruluk": d / len(alt) if alt else 0.0}
    sonuc["zorluk_mekanik"] = mek
    print("ZORLUK KIRILIMI — mekanik bant")
    for b, v in mek.items():
        print("   %-10s %d/%d = %%%.1f" % (b, v["dogru"], v["n"], 100 * v["dogruluk"]))

    # H4 temel cizgi ayagi. ON KAYIT §7.5: O3 olcutu temel cizginin kendi
    # desen listesine dayanir, bu yuzden temel cizginin zor bandinda
    # kotulesmesi KISMEN TANIM GEREGIDIR. Betimsel verilir, nedensel iddia
    # kurulmaz. Kural tabanli siniflayici belirlenimcidir; burada korpustan
    # yeniden hesaplanir, dolayisiyla ayri bir tahmin dosyasi gerekmez.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from anahtar_kelime_temel import sinifla
    from zorluk_puanla import puanla
    tc = {b: {"n": 0, "dogru": 0} for b in ("standart", "zor")}
    for r in korpus_satirlari():
        b = "zor" if puanla(r["metin"])[1] == "zor" else "standart"
        tc[b]["n"] += 1
        tc[b]["dogru"] += sinifla(r["metin"])[0] == r["sinif"]
    for b, v in tc.items():
        v["dogruluk"] = v["dogru"] / v["n"] if v["n"] else 0.0
    sonuc["zorluk_temel_cizgi"] = tc
    print("ZORLUK KIRILIMI — kural tabanli temel cizgi (ön kayıt §7.5: betimsel)")
    for b, v in tc.items():
        print("   %-10s %d/%d = %%%.1f" % (b, v["dogru"], v["n"], 100 * v["dogruluk"]))

    az = arastirmaci_zorlugu()
    if az:
        uc = {}
        for b in ("kolay", "orta", "zor"):
            if b == "zor":
                alt = [r for r in sin if r["bant"] == "zor"]
            else:
                alt = [r for r in sin if r["bant"] == "standart" and az.get(r["olay_id"]) == b]
            d = sum(1 for r in alt if r["dogru"])
            uc[b] = {"n": len(alt), "dogru": d, "dogruluk": d / len(alt) if alt else 0.0}
        sonuc["zorluk_uclu"] = uc
        print("   --- uclu bant (arastirmaci atamasi ile) ---")
        for b, v in uc.items():
            print("   %-10s %d/%d = %%%.1f" % (b, v["dogru"], v["n"], 100 * v["dogruluk"]))
    else:
        print("   (uclu bant icin dogrulama/yanitlar-A.txt bekleniyor)")
    print()

    # --- klasik yontemlerle karsilastirma ---
    try:
        ml = json.load(open(D5 / "ml-sonuclar.json", encoding="utf-8"))["on_kayitli"]
    except OSError:
        ml = None
    if ml:
        gd = sonuc["model"]["egitim_dogrulama_595"]
        satir = [("Claude Haiku 5.5 (istem v1)", gd["dogruluk"], gd["makro_f1"],
                  gd["ga"]["makro_f1_ga"])]
        for ad, s in ml.items():
            satir.append((ad, s["cv"]["dogruluk"], s["cv"]["makro_f1"], s["cv_ga"]["makro_f1_ga"]))
        satir.sort(key=lambda x: x[2])
        sonuc["karsilastirma_595"] = [
            {"yontem": a, "dogruluk": d, "makro_f1": f, "makro_f1_ga": g} for a, d, f, g in satir]
        print("YONTEM KARSILASTIRMASI — ayni 595 oge")
        print("   %-30s %10s %10s %22s" % ("yontem", "dogruluk", "Macro F1", "Macro F1 %95 GA"))
        for a, d, f, g in satir:
            print("   %-30s %9.1f%% %10.3f   [%.3f - %.3f]" % (a, 100 * d, f, g[0], g[1]))
        print()

    # --- Deney 2 ile karsilastirma ---
    # DUZELTME (29 Kas 2026): Onceki surumde Deney 5 tarafindaki temel cizgi
    # degeri elle 0.513 yazilmisti. O deger 595 ogelik egitim+dogrulama
    # bolmesine aittir (305/595); dil modeli ise 699 ogede olculur. Bu da iki
    # farkli kumeyi karsilastirmak demekti. Deney 2'deki karsilastirma ayni
    # 200 olay uzerindeydi; burada da AYNI 699 olay uzerinden (teknik hatali
    # D5K-413-4 haric) korpustan yeniden hesaplanir. Kural tabanli siniflayici
    # belirlenimcidir. Deney 2 degerleri tests/temel-cizgi/tahminler-
    # dondurulmus.tsv ile dogrulandi: model 195/200, temel cizgi 148/200.
    sinif_ids = {r["olay_id"] for r in sin}
    tc_esli = [r for r in korpus_satirlari() if r["olay_id"] in sinif_ids]
    tc_esli_dogru = sum(1 for r in tc_esli if sinifla(r["metin"])[0] == r["sinif"])
    tc_700 = korpus_satirlari()
    tc_700_dogru = sum(1 for r in tc_700 if sinifla(r["metin"])[0] == r["sinif"])
    sonuc["deney2_karsilastirma"] = {
        "deney2_dondurulmus_200": {"dogruluk": 0.975, "makro_f1": 0.975,
                                   "temel_cizgi_dogruluk": 0.740,
                                   "n": 200, "model_dogru": 195, "temel_cizgi_dogru": 148},
        "deney5_tamami_700": {"dogruluk": sonuc["model"]["tamami_700"]["dogruluk"],
                              "makro_f1": sonuc["model"]["tamami_700"]["makro_f1"],
                              "n": len(tc_esli),
                              "model_dogru": sonuc["model"]["tamami_700"]["dogru"],
                              "temel_cizgi_dogru": tc_esli_dogru,
                              "temel_cizgi_dogruluk": tc_esli_dogru / len(tc_esli),
                              "temel_cizgi_700": {"n": len(tc_700), "dogru": tc_700_dogru,
                                                  "dogruluk": tc_700_dogru / len(tc_700)},
                              "not": "Temel cizgi, dil modeliyle AYNI 699 olayda (esli)."},
    }
    d2 = sonuc["deney2_karsilastirma"]
    print("DENEY 2 (dondurulmus 200) vs DENEY 5 (700)")
    print("   %-24s %12s %12s" % ("", "Deney 2", "Deney 5"))
    print("   %-24s %11.1f%% %11.1f%%" % ("dil modeli dogruluk",
          100 * d2["deney2_dondurulmus_200"]["dogruluk"],
          100 * d2["deney5_tamami_700"]["dogruluk"]))
    print("   %-24s %11.1f%% %11.1f%%" % ("kural temel cizgisi",
          100 * d2["deney2_dondurulmus_200"]["temel_cizgi_dogruluk"],
          100 * d2["deney5_tamami_700"]["temel_cizgi_dogruluk"]))
    print()

    # --- olcum ozeti ---
    try:
        sonuc["olcum"] = json.load(open(D5 / "olcum-ozet.json", encoding="utf-8"))
    except OSError:
        pass

    with open(D5 / "sonuclar.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    print("yazildi: %s" % (D5 / "sonuclar.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
