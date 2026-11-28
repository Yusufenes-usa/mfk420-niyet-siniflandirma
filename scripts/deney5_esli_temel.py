#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — dil modeli ile kural tabanli temel cizginin esli tablosu
(betimsel, on kayit disi, 29 Kasim 2026).

NEDEN
  Tezin on calisma bulgusu (Bolum 5.3): dondurulmus 200 olayda temel
  cizginin dogru, modelin yanlis bildigi olay yoktur ("tam kapsama").
  Tez Bolum 6.1 RQ2 yaniti bu cumleye dayanir. Ayni iliskinin 700 olaylik
  korpusta da gecerli olup olmadigi hicbir dosyada hesaplanmamisti. Bu
  betik yalnizca 2x2 tabloyu uretir; anlamlilik testi on kayitta olmadigi
  icin hesaplanmaz.

GIRDI   tests/deney5/model-tahminler.tsv (699 siniflanan olay)
CIKTI   tests/deney5/esli-temel-cizgi.json
"""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anahtar_kelime_temel import sinifla  # noqa: E402

D5 = Path("tests/deney5")


def main():
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        satir = [r for r in csv.DictReader(f, delimiter="\t") if r["dogru_mu"] in ("evet", "hayir")]
    tablo = {"ikisi_dogru": 0, "yalniz_model_dogru": 0, "yalniz_temel_dogru": 0, "ikisi_yanlis": 0}
    yalniz_temel = []
    for r in satir:
        m = r["dogru_mu"] == "evet"
        t = sinifla(r["metin"])[0] == r["sinif"]
        if m and t:
            tablo["ikisi_dogru"] += 1
        elif m:
            tablo["yalniz_model_dogru"] += 1
        elif t:
            tablo["yalniz_temel_dogru"] += 1
            yalniz_temel.append(r["olay_id"])
        else:
            tablo["ikisi_yanlis"] += 1
    from collections import Counter
    yt = [r for r in satir if r["olay_id"] in set(yalniz_temel)]
    sinif_dagilimi = dict(Counter(r["sinif"] for r in yt).most_common())
    cift = ["%s -> %s: %d" % (a, b, n) for (a, b), n in
            Counter((r["sinif"], r["model_tahmini"]) for r in yt).most_common()]
    esik_alti = sum(1 for r in yt if float(r["model_guveni"]) < 0.70)
    sonuc = {"uretici": "scripts/deney5_esli_temel.py",
             "yalniz_temel_dogru_sinif": sinif_dagilimi,
             "yalniz_temel_dogru_model_tahmini": cift,
             "yalniz_temel_dogru_esik_alti_0_70": esik_alti,
             "not": "Betimsel, on kayit disi. 699 siniflanan olay. Anlamlilik testi yok.",
             "n": len(satir), "tablo": tablo, "yalniz_temel_dogru_olaylar": yalniz_temel}
    with open(D5 / "esli-temel-cizgi.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    print(json.dumps(tablo), "n =", len(satir))


if __name__ == "__main__":
    main()
