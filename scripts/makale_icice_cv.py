#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Klasik yontemler icin ic ice capraz dogrulama (danisman geri bildirimi, madde 7).

NEDEN
  Ana karsilastirmada hiperparametreler ON KAYITTA sabitlenmisti
  (NB alpha=1,0; LogReg ve LinearSVC C=1,0). Bu, on kayit disiplini
  acisindan dogrudur: parametreler sonuclara bakilarak secilmemistir.
  Ancak "dil modeli klasik yontemleri geciyor" sonucunun, klasik
  yontemlerin ayarsiz birakilmasindan kaynaklanmadigini gostermek icin
  bir saglamlik analizi gerekir.

NE YAPAR
  Dis dongu : StratifiedGroupKFold(5), grup = tohum_id  -> kat disi tahmin
  Ic dongu  : StratifiedGroupKFold(3), grup = tohum_id  -> hiperparametre
  Hiperparametre yalnizca ic dongude secilir; dis katin test parcasi
  secime hic girmez. Grup yapisi iki dongude de korunur, yani ayni
  tohumun varyantlari asla ayrilmaz.

BU ANALIZ ON KAYIT DISIDIR VE BETIMSELDIR.
  Manset sonucu, karar tablosunu ve ana karsilastirmayi degistirmez.
  Ana metindeki Cizelge degerleri sabit hiperparametreli kosudan gelir;
  bu betigin ciktisi ek bir saglamlik satiri olarak raporlanir.

CIKTI
  tests/deney5/icice-cv-sonuclar.json

KULLANIM
  python3 scripts/makale_icice_cv.py
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

warnings.filterwarnings("ignore", category=ConvergenceWarning)

TOHUM = 42
DIS_KAT, IC_KAT = 5, 3
BOOTSTRAP = 10000


# ------------------------------------------------------------------ izgara
def izgaralar():
    """Her yontem icin boru hatti ve ic donguda taranacak izgara.

    Izgara bilerek dar tutulmustur: amac en iyi klasik yontemi bulmak degil,
    sabit hiperparametre tercihinin sonucu ne kadar etkiledigini olcmektir.
    """
    sozcuk = dict(analyzer="word", ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    karakter = dict(analyzer="char_wb", ngram_range=(2, 5), min_df=1, sublinear_tf=True)
    return [
        ("TF-IDF(sozcuk)+NB",
         Pipeline([("v", TfidfVectorizer(**sozcuk)), ("c", MultinomialNB())]),
         {"c__alpha": [0.01, 0.1, 0.3, 1.0, 3.0],
          "v__ngram_range": [(1, 1), (1, 2)], "v__min_df": [1, 2]}),
        ("TF-IDF(sozcuk)+LinearSVC",
         Pipeline([("v", TfidfVectorizer(**sozcuk)),
                   ("c", LinearSVC(max_iter=5000, random_state=TOHUM))]),
         {"c__C": [0.1, 0.5, 1.0, 5.0, 10.0],
          "v__ngram_range": [(1, 1), (1, 2)], "v__min_df": [1, 2]}),
        ("TF-IDF(sozcuk)+LogReg",
         Pipeline([("v", TfidfVectorizer(**sozcuk)),
                   ("c", LogisticRegression(max_iter=2000, random_state=TOHUM))]),
         {"c__C": [0.1, 1.0, 10.0, 50.0],
          "v__ngram_range": [(1, 1), (1, 2)], "v__min_df": [1, 2]}),
        ("TF-IDF(karakter)+LinearSVC",
         Pipeline([("v", TfidfVectorizer(**karakter)),
                   ("c", LinearSVC(max_iter=5000, random_state=TOHUM))]),
         {"c__C": [0.1, 0.5, 1.0, 5.0, 10.0],
          "v__ngram_range": [(2, 4), (2, 5), (3, 5)], "v__min_df": [1, 2]}),
        ("TF-IDF(karakter)+LogReg",
         Pipeline([("v", TfidfVectorizer(**karakter)),
                   ("c", LogisticRegression(max_iter=2000, random_state=TOHUM))]),
         {"c__C": [1.0, 10.0, 50.0, 100.0],
          "v__ngram_range": [(2, 4), (2, 5), (3, 5)], "v__min_df": [1, 2]}),
    ]


# --------------------------------------------------------------- metrikler
def makro_f1(gercek, tahmin, siniflar):
    toplam = 0.0
    for s in siniflar:
        dp = sum(1 for g, t in zip(gercek, tahmin) if g == s and t == s)
        yp = sum(1 for g, t in zip(gercek, tahmin) if g != s and t == s)
        yn = sum(1 for g, t in zip(gercek, tahmin) if g == s and t != s)
        p = dp / (dp + yp) if dp + yp else 0.0
        r = dp / (dp + yn) if dp + yn else 0.0
        toplam += 2 * p * r / (p + r) if p + r else 0.0
    return toplam / len(siniflar)


def bootstrap_ga(gercek, tahmin, siniflar, tekrar=BOOTSTRAP, tohum=TOHUM):
    """Ana betikle ayni duzen: numpy default_rng, 10 000 tekrar, tohum 42."""
    rng = np.random.default_rng(tohum)
    g, t = np.array(gercek), np.array(tahmin)
    n = len(g)
    dog = np.empty(tekrar)
    mak = np.empty(tekrar)
    for i in range(tekrar):
        idx = rng.integers(0, n, n)
        gg, tt = g[idx], t[idx]
        dog[i] = float((gg == tt).mean())
        mak[i] = makro_f1(list(gg), list(tt), siniflar)
    q = lambda a: [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]
    return q(dog), q(mak)


# -------------------------------------------------------------------- veri
def veri_yukle():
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
    return [r for r in kayit if r["bolme"] in ("egitim", "dogrulama")]


# -------------------------------------------------------------------- main
def main():
    gd = veri_yukle()
    X = np.array([r["metin"] for r in gd])
    y = np.array([r["sinif"] for r in gd])
    grup = np.array([r["tohum_id"] for r in gd])
    siniflar = sorted(set(y))
    print("egitim+dogrulama: %d oge, %d grup, %d sinif"
          % (len(X), len(set(grup)), len(siniflar)))

    sabit = {r["yontem"]: r for r in
             json.load(open("tests/deney5/sonuclar.json",
                            encoding="utf-8"))["karsilastirma_595"]}

    dis = StratifiedGroupKFold(n_splits=DIS_KAT, shuffle=True, random_state=TOHUM)
    ic = StratifiedGroupKFold(n_splits=IC_KAT, shuffle=True, random_state=TOHUM)

    sonuc = []
    for ad, boru, izgara in izgaralar():
        tahmin = np.empty(len(y), dtype=object)
        secilen = []
        for kat, (eg, te) in enumerate(dis.split(X, y, groups=grup), 1):
            arama = GridSearchCV(boru, izgara, scoring="f1_macro",
                                 cv=ic, n_jobs=-1, refit=True)
            arama.fit(X[eg], y[eg], groups=grup[eg])
            tahmin[te] = arama.predict(X[te])
            secilen.append({k: (list(v) if isinstance(v, tuple) else v)
                            for k, v in arama.best_params_.items()})
            print("  %-28s kat %d/%d  en iyi: %s" % (ad, kat, DIS_KAT, arama.best_params_))
        tahmin = list(tahmin)
        dogruluk = float(np.mean(np.array(tahmin) == y))
        mf1 = makro_f1(list(y), tahmin, siniflar)
        dga, mga = bootstrap_ga(list(y), tahmin, siniflar)
        s = sabit.get(ad, {})
        sonuc.append({
            "yontem": ad,
            "icice_dogruluk": dogruluk, "icice_dogruluk_ga": dga,
            "icice_makro_f1": mf1, "icice_makro_f1_ga": mga,
            "sabit_dogruluk": s.get("dogruluk"),
            "sabit_makro_f1": s.get("makro_f1"),
            "sabit_makro_f1_ga": s.get("makro_f1_ga"),
            "makro_f1_kazanci": (mf1 - s["makro_f1"]) if s else None,
            "katlarda_secilen": secilen,
        })
        print("  %-28s icice: dogruluk %.4f  makro F1 %.4f  (sabit %.4f)"
              % (ad, dogruluk, mf1, s.get("makro_f1", float("nan"))))

    llm = next(r for r in json.load(open("tests/deney5/sonuclar.json",
                                         encoding="utf-8"))["karsilastirma_595"]
               if "Claude" in r["yontem"])
    en_iyi = max(sonuc, key=lambda r: r["icice_makro_f1"])
    cikti = {
        "uretici": "scripts/makale_icice_cv.py",
        "not": ("On kayit disi saglamlik analizi. Danisman geri bildiriminin "
                "7. maddesi. Hiperparametreler yalnizca ic donguda secilir; "
                "grup yapisi iki donguda de korunur. Manset sonuc ve karar "
                "tablosu degismez."),
        "duzen": {"dis_kat": DIS_KAT, "ic_kat": IC_KAT, "grup": "tohum_id",
                  "olcut": "f1_macro", "bootstrap": BOOTSTRAP, "tohum": TOHUM,
                  "n": len(X), "grup_sayisi": len(set(grup))},
        "yontemler": sonuc,
        "en_iyi_klasik_icice": {
            "yontem": en_iyi["yontem"],
            "makro_f1": en_iyi["icice_makro_f1"],
            "makro_f1_ga": en_iyi["icice_makro_f1_ga"],
            "dogruluk": en_iyi["icice_dogruluk"],
        },
        "dil_modeli": {"yontem": llm["yontem"], "makro_f1": llm["makro_f1"],
                       "makro_f1_ga": llm["makro_f1_ga"],
                       "dogruluk": llm["dogruluk"]},
        "aralik_ortusuyor_mu": bool(
            en_iyi["icice_makro_f1_ga"][1] >= llm["makro_f1_ga"][0]),
    }
    yol = "tests/deney5/icice-cv-sonuclar.json"
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=2)
    print("\nyazildi: " + yol)
    print("en iyi klasik (ic ice): %s  makro F1 %.4f [%.4f; %.4f]"
          % (en_iyi["yontem"], en_iyi["icice_makro_f1"],
             *en_iyi["icice_makro_f1_ga"]))
    print("dil modeli            : makro F1 %.4f [%.4f; %.4f]"
          % (llm["makro_f1"], *llm["makro_f1_ga"]))
    print("araliklar ortusuyor mu: %s" % ("EVET" if cikti["aralik_ortusuyor_mu"] else "HAYIR"))


if __name__ == "__main__":
    main()
