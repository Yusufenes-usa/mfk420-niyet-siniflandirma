#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — zorluk bantlari icin guven araliklari (betimsel, 29 Kasim 2026).

NEDEN
  Sonuc raporu §6.3, modelin zor bantta standart banda gore +2,0 puan
  yuksek oldugunu ve "farkin guven araliginin icinde" kaldigini yaziyordu.
  O aralik hicbir dosyada hesaplanmamisti. Bu betik o cumlenin dayanagini
  uretir. On kayitli bir sinama DEGILDIR; H4 on kayitta nokta karsilastirmasi
  olarak tanimliydi. Sonuc yalnizca betimsel okunur.

YONTEM
  Olaylar uzerinden yeniden ornekleme, 10 000 tekrar, tohum 42 (on kayitli
  bootstrap ayarlariyla ayni). Her tekrarda iki bant ayri ayri yeniden
  orneklenir (bantlar bagimsiz alt kumeler kabul edilir). Model: 699
  siniflanan olay (teknik hatali D5K-413-4 haric). Temel cizgi: 700 olayin
  tamami — sonuc raporu §6.3 ve sonuclar.json/zorluk_temel_cizgi ile ayni
  tanim (zor n = 245). Temel cizginin teknik hatasi olmaz.

GIRDI   tests/deney5/model-tahminler.tsv, tests/deney5/korpus-700.tsv
CIKTI   tests/deney5/zorluk-ga.json
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anahtar_kelime_temel import sinifla  # noqa: E402

D5 = Path("tests/deney5")
TEKRAR = 10000
TOHUM = 42


def oku():
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        satir = list(csv.DictReader(f, delimiter="\t"))
    return [r for r in satir if r["dogru_mu"] in ("evet", "hayir")]


def ga(dizi_a, dizi_b, rng):
    a = np.array(dizi_a, dtype=float)
    b = np.array(dizi_b, dtype=float)
    oa = rng.integers(0, len(a), size=(TEKRAR, len(a)))
    ob = rng.integers(0, len(b), size=(TEKRAR, len(b)))
    ma, mb = a[oa].mean(axis=1), b[ob].mean(axis=1)
    fark = ma - mb
    q = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    return {"zor": {"n": len(a), "dogru": int(a.sum()), "dogruluk": float(a.mean()), "ga": q(ma)},
            "standart": {"n": len(b), "dogru": int(b.sum()), "dogruluk": float(b.mean()), "ga": q(mb)},
            "fark_zor_eksi_standart": {"deger": float(a.mean() - b.mean()), "ga": q(fark)}}


def main():
    satir = oku()
    rng = np.random.default_rng(TOHUM)
    model_zor = [r["dogru_mu"] == "evet" for r in satir if r["bant"] == "zor"]
    model_std = [r["dogru_mu"] == "evet" for r in satir if r["bant"] == "standart"]
    sonuc = {"uretici": "scripts/deney5_zorluk_ga.py",
             "not": "Betimsel. On kayitli sinama degil. Olaylar uzerinden bootstrap, "
                    "10 000 tekrar, tohum 42; bantlar ayri yeniden orneklenir.",
             "model": ga(model_zor, model_std, rng)}
    rng = np.random.default_rng(TOHUM)
    tum = []
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        tum = list(csv.DictReader(f, delimiter="\t"))
    assert len(tum) == 700
    tc_zor = [sinifla(r["metin"])[0] == r["sinif"] for r in tum if r["bant"] == "zor"]
    tc_std = [sinifla(r["metin"])[0] == r["sinif"] for r in tum if r["bant"] == "standart"]
    sonuc["temel_cizgi_700"] = ga(tc_zor, tc_std, rng)
    with open(D5 / "zorluk-ga.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    for ad in ("model", "temel_cizgi_700"):
        s = sonuc[ad]
        print("%-22s zor %d/%d %%%.1f [%.1f-%.1f]  standart %d/%d %%%.1f [%.1f-%.1f]  fark %+.1f [%+.1f; %+.1f]" % (
            ad, s["zor"]["dogru"], s["zor"]["n"], 100 * s["zor"]["dogruluk"],
            100 * s["zor"]["ga"][0], 100 * s["zor"]["ga"][1],
            s["standart"]["dogru"], s["standart"]["n"], 100 * s["standart"]["dogruluk"],
            100 * s["standart"]["ga"][0], 100 * s["standart"]["ga"][1],
            100 * s["fark_zor_eksi_standart"]["deger"],
            100 * s["fark_zor_eksi_standart"]["ga"][0], 100 * s["fark_zor_eksi_standart"]["ga"][1]))
    print("yazildi:", D5 / "zorluk-ga.json")


if __name__ == "__main__":
    main()
