#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — klasik makine ogrenmesi yontemleri ve kural tabanli temel cizgi.

AMAC
  On kayit §7.2'de SABITLENMIS yontemleri ve hiperparametreleri, §7.3'teki
  metriklerle olcmek. Amac RQ2: dil modeli katmani gercekten gerekli mi?

  Pilotta (on kayit disi) klasik yontemler yalnizca 81 ornekle egitilebildigi
  icin en iyisi %63,0'te kalmisti. Deney 5'te egitim butcesi 490 ornek
  (sinif basina 70); CV'de 595 ornek kullanilir. Karsilastirma artik adil.

GRUP BAZLI CAPRAZ DOGRULAMA — on kayit §7.4'un duzeltmesi
  §7.4 "StratifiedKFold(n_splits=5, shuffle=True, random_state=42)" diyordu.
  Ancak bu, §7.1.1'de tanimlanan sizintinin aynisini KATLAR ARASINDA uretir:
  ayni tohumun bir varyanti egitim katina, bir baskasi dogrulama katina
  duser ve model test edilen ogenin yakin yeniden ifadesini gormus olur.

  Bu nedenle StratifiedGroupKFold kullanilir; grup = tohum_id. Siki yonde
  duzeltmedir, model kosusundan once yapilmistir ve sonucu ancak ASAGI
  cekebilir (sizinti basarimi sisirirdi). Sapma olarak kaydedilir.

OLCUM DUZENI (on kayit §7.4)
  Sinif bazli metrikler : egitim+dogrulama (595 oge, 119 grup) uzerinde
                          5 katli grup bazli CV'nin kat-disi tahminlerinden.
                          Sinif basina ~85 oge -> kararli.
  Muhurlu test (105)    : 595 oge ile egitilip BIR KEZ olculur. Yalnizca
                          genel dogruluk ve Macro F1 raporlanir; sinif basina
                          15 oge sinif bazli iddia icin yetersizdir.

CIKTI
  tests/deney5/ml-sonuclar.json

KULLANIM
  python3 scripts/deney5_ml.py
  python3 scripts/deney5_ml.py --kesifsel   # ek olarak ASCII katlamali kosu
"""

import argparse
import collections
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anahtar_kelime_temel import sade, sinifla  # noqa: E402

warnings.filterwarnings("ignore", category=ConvergenceWarning)

TOHUM = 42
KAT = 5
BOOTSTRAP = 10000
SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]


# ------------------------------------------------------------- yontemler
def yontemler():
    """On kayit §7.2: hiperparametreler SIMDI sabit, test bolmesinde
    ayarlanmaz."""
    return [
        ("TF-IDF(sozcuk)+NB", Pipeline([
            ("v", TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                  min_df=1, sublinear_tf=True)),
            ("c", MultinomialNB(alpha=1.0))])),
        ("TF-IDF(sozcuk)+LinearSVC", Pipeline([
            ("v", TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                  min_df=1, sublinear_tf=True)),
            ("c", LinearSVC(C=1.0, max_iter=5000, random_state=TOHUM))])),
        ("TF-IDF(sozcuk)+LogReg", Pipeline([
            ("v", TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                  min_df=1, sublinear_tf=True)),
            ("c", LogisticRegression(C=1.0, max_iter=2000, random_state=TOHUM))])),
        ("TF-IDF(karakter)+LinearSVC", Pipeline([
            ("v", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                  min_df=1, sublinear_tf=True)),
            ("c", LinearSVC(C=1.0, max_iter=5000, random_state=TOHUM))])),
        ("TF-IDF(karakter)+LogReg", Pipeline([
            ("v", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                  min_df=1, sublinear_tf=True)),
            ("c", LogisticRegression(C=1.0, max_iter=2000, random_state=TOHUM))])),
    ]


# -------------------------------------------------------------- metrikler
def metrikler(gercek, tahmin):
    """Sinif bazli P/R/F1, Macro F1, agirlikli F1, dogruluk, karisiklik
    matrisi. Kendi hesabimiz; sklearn.metrics'e bagimli degil ki her sayinin
    nasil ciktigi belgede izlenebilsin."""
    n = len(gercek)
    dogru = sum(1 for g, t in zip(gercek, tahmin) if g == t)
    sinif = {}
    f1ler = []
    for s in SINIFLAR:
        tp = sum(1 for g, t in zip(gercek, tahmin) if g == s and t == s)
        fp = sum(1 for g, t in zip(gercek, tahmin) if g != s and t == s)
        fn = sum(1 for g, t in zip(gercek, tahmin) if g == s and t != s)
        destek = tp + fn
        kes = tp / (tp + fp) if (tp + fp) else 0.0
        duy = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * kes * duy / (kes + duy) if (kes + duy) else 0.0
        sinif[s] = {"kesinlik": kes, "duyarlilik": duy, "f1": f1, "destek": destek}
        f1ler.append(f1)
    makro = sum(f1ler) / len(f1ler)
    agirlik = sum(sinif[s]["f1"] * sinif[s]["destek"] for s in SINIFLAR) / n
    matris = [[sum(1 for g, t in zip(gercek, tahmin) if g == a and t == b)
               for b in SINIFLAR] for a in SINIFLAR]
    return {"dogruluk": dogru / n, "makro_f1": makro, "agirlikli_f1": agirlik,
            "n": n, "dogru": dogru, "sinif": sinif, "matris": matris}


def bootstrap_ga(gercek, tahmin, tekrar=BOOTSTRAP, tohum=TOHUM):
    """Dogruluk ve Macro F1 icin %95 yuzdelik bootstrap guven araligi."""
    rng = np.random.default_rng(tohum)
    n = len(gercek)
    g = np.array(gercek)
    t = np.array(tahmin)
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
    return {"dogruluk_ga": [float(np.percentile(dog, 2.5)), float(np.percentile(dog, 97.5))],
            "makro_f1_ga": [float(np.percentile(mak, 2.5)), float(np.percentile(mak, 97.5))]}


# ------------------------------------------------------------------ veri
def veri_yukle(ascii_katla=False):
    kayit = []
    with open("tests/deney5/korpus-700.tsv", encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                kayit.append(dict(zip(basliklar, ham.split("\t"))))
    bolme = json.load(open("tests/deney5/bolme.json", encoding="utf-8"))["atama"]
    for r in kayit:
        r["bolme"] = bolme[r["olay_id"]]
        r["girdi"] = sade(r["metin"]) if ascii_katla else r["metin"]
    return kayit


def kosu(kayit, etiket):
    gd = [r for r in kayit if r["bolme"] in ("egitim", "dogrulama")]
    te = [r for r in kayit if r["bolme"] == "test"]
    X = [r["girdi"] for r in gd]
    y = [r["sinif"] for r in gd]
    grup = [r["tohum_id"] for r in gd]
    Xt = [r["girdi"] for r in te]
    yt = [r["sinif"] for r in te]

    print("  egitim+dogrulama: %d oge, %d grup   muhurlu test: %d oge"
          % (len(gd), len(set(grup)), len(te)))

    sonuc = {}

    # --- kural tabanli temel cizgi: egitim yok, ayni kumelerde olculur ---
    cv_tahmin = [sinifla(r["metin"])[0] for r in gd]
    te_tahmin = [sinifla(r["metin"])[0] for r in te]
    sonuc["Kural tabanli temel cizgi"] = {
        "cv": metrikler(y, cv_tahmin), "cv_ga": bootstrap_ga(y, cv_tahmin),
        "test": metrikler(yt, te_tahmin), "test_ga": bootstrap_ga(yt, te_tahmin),
        "egitim_yok": True,
    }

    kf = StratifiedGroupKFold(n_splits=KAT, shuffle=True, random_state=TOHUM)
    katlar = list(kf.split(X, y, groups=grup))

    for ad, hat in yontemler():
        kat_disi = [None] * len(X)
        for eg_idx, dg_idx in katlar:
            h = hat
            from sklearn.base import clone
            h = clone(hat)
            h.fit([X[i] for i in eg_idx], [y[i] for i in eg_idx])
            for i, p in zip(dg_idx, h.predict([X[i] for i in dg_idx])):
                kat_disi[i] = p
        from sklearn.base import clone
        son = clone(hat)
        son.fit(X, y)
        tp = list(son.predict(Xt))
        sonuc[ad] = {
            "cv": metrikler(y, kat_disi), "cv_ga": bootstrap_ga(y, kat_disi),
            "test": metrikler(yt, tp), "test_ga": bootstrap_ga(yt, tp),
            "egitim_yok": False,
        }
        print("  %-30s CV dogruluk %.3f  Macro F1 %.3f  |  test %.3f / %.3f"
              % (ad, sonuc[ad]["cv"]["dogruluk"], sonuc[ad]["cv"]["makro_f1"],
                 sonuc[ad]["test"]["dogruluk"], sonuc[ad]["test"]["makro_f1"]))
    return sonuc


def tablo(sonuc, baslik):
    print()
    print(baslik)
    print("   %-30s %9s %9s %12s %9s %9s"
          % ("yontem", "CV dog.", "CV MacF1", "CV MacF1 GA", "test dog.", "test MacF1"))
    sirali = sorted(sonuc.items(), key=lambda kv: kv[1]["cv"]["makro_f1"])
    for ad, s in sirali:
        ga = s["cv_ga"]["makro_f1_ga"]
        print("   %-30s %8.1f%% %9.3f  [%.3f-%.3f] %8.1f%% %9.3f"
              % (ad, 100 * s["cv"]["dogruluk"], s["cv"]["makro_f1"],
                 ga[0], ga[1], 100 * s["test"]["dogruluk"], s["test"]["makro_f1"]))


def main():
    ap = argparse.ArgumentParser(description="Deney 5 klasik ML kosulari")
    ap.add_argument("--kesifsel", action="store_true",
                    help="ek olarak ASCII katlamali kosu (on kayit disi)")
    a = ap.parse_args()

    print("=" * 94)
    print("DENEY 5 — KLASIK YONTEMLER  (grup bazli %d katli CV, tohum %d, bootstrap %d)"
          % (KAT, TOHUM, BOOTSTRAP))
    print("=" * 94)
    print()
    print("ON KAYITLI KOSU (metin oldugu gibi, Turkce harfler korunur)")
    kayit = veri_yukle(ascii_katla=False)
    onkayit = kosu(kayit, "onkayit")
    tablo(onkayit, "ON KAYITLI SONUCLAR (Macro F1'e gore artan)")

    cikti = {
        "tohum": TOHUM, "kat": KAT, "bootstrap": BOOTSTRAP,
        "cv_yontemi": "StratifiedGroupKFold, grup = tohum_id (on kayit §7.4 duzeltmesi)",
        "siniflar": SINIFLAR,
        "on_kayitli": onkayit,
    }

    if a.kesifsel:
        print()
        print("KESIFSEL KOSU — ON KAYIT DISI (ASCII katlama: s->s, g->g, i->i ...)")
        print("Gerekce: Turkcede 'aylik' ve 'aylik' TF-IDF icin ayri belirtec olur.")
        kayit2 = veri_yukle(ascii_katla=True)
        kes = kosu(kayit2, "kesifsel")
        tablo(kes, "KESIFSEL SONUCLAR (on kayit disi, ayri raporlanir)")
        cikti["kesifsel_ascii_katlama"] = kes

    with open("tests/deney5/ml-sonuclar.json", "w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=1)
    print()
    print("yazildi: tests/deney5/ml-sonuclar.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
