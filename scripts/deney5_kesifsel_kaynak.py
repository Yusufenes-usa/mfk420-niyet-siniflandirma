#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — keşifsel analiz: araştırmacı yazımı tohumlar ile model türetimi
varyantlar arasında doğruluk farkı. ÖN KAYIT DIŞIDIR (29 Kasım 2026).

NEDEN
  Tez 6.4, döngüselliğin "üretken modelin yazmadığı mesajlardan oluşan" bir
  kümeyle ölçülebileceğini söyler. Deney 5 korpusunun 140 tohumu tez sahibi
  tarafından yazılmıştır; 560 varyant Claude Opus 5 ile türetilmiştir. Veri
  zaten vardır; bu betik onu yalnızca betimler.

NE DEĞİLDİR
  Bir döngüsellik SINAMASI değildir: varyantlar tohumlardan türetildiği için
  iki grup bağımsız değildir (aynı niyet, aynı içerik). Ayrıca iki grubun
  zorluk dağılımı farklıdır; bant bazlı kırılım bu yüzden ayrıca verilir.
  Hiçbir hipotez kararında kullanılmaz.

YÖNTEM
  Doğruluk farkı (varyant − tohum) için yüzdelik bootstrap %95 GA. Yeniden
  örnekleme birimi TOHUM GRUBUDUR (140 grup, her grup bir tohum + varyantları);
  bölme ve çapraz doğrulamada kullanılan birimle aynı. 10 000 tekrar, tohum 42.
  Teknik hata satırı (D5K-413-4) dışarıda bırakılır: 699 olay.

GİRDİ   tests/deney5/model-tahminler.tsv
ÇIKTI   tests/deney5/kesifsel-kaynak.json
"""

import collections
import csv
import json
from pathlib import Path

import numpy as np

TOHUM, TEKRAR = 42, 10000
D5 = Path("tests/deney5")


def main():
    R = list(csv.DictReader(open(D5 / "model-tahminler.tsv", encoding="utf-8"), delimiter="\t"))
    R = [r for r in R if r["dogru_mu"] in ("evet", "hayir")]
    gruplar = collections.defaultdict(list)
    for r in R:
        gruplar[r["tohum_id"]].append(r)
    anahtar = sorted(gruplar)

    def oran(satirlar, kaynak, bant=None):
        s = [r for r in satirlar if r["kaynak"] == kaynak and (bant is None or r["bant"] == bant)]
        return (sum(r["dogru_mu"] == "evet" for r in s), len(s))

    sonuc = {"uretici": "scripts/deney5_kesifsel_kaynak.py",
             "not": "On kayit disi, betimsel. Dongusellik sinamasi degildir; gruplar bagimsiz degildir.",
             "n": len(R), "grup": len(anahtar), "kirilim": {}}
    rng = np.random.default_rng(TOHUM)
    for bant in (None, "standart", "zor"):
        ad = bant or "tamami"
        dt, nt = oran(R, "tohum", bant)
        dv, nv = oran(R, "varyant", bant)
        fark = np.empty(TEKRAR)
        for i in range(TEKRAR):
            secim = rng.integers(0, len(anahtar), len(anahtar))
            ornek = [r for j in secim for r in gruplar[anahtar[j]]]
            a, b = oran(ornek, "tohum", bant), oran(ornek, "varyant", bant)
            fark[i] = (b[0] / b[1] if b[1] else np.nan) - (a[0] / a[1] if a[1] else np.nan)
        fark = fark[~np.isnan(fark)]
        ga = [float(np.percentile(fark, 2.5)), float(np.percentile(fark, 97.5))]
        sonuc["kirilim"][ad] = {"tohum": [dt, nt, dt / nt], "varyant": [dv, nv, dv / nv],
                                "fark_varyant_eksi_tohum": dv / nv - dt / nt, "fark_ga": ga}
        print("%-9s tohum %3d/%3d = %%%.1f | varyant %3d/%3d = %%%.1f | fark %+.1f puan, %%95 GA [%+.1f, %+.1f]"
              % (ad, dt, nt, 100 * dt / nt, dv, nv, 100 * dv / nv,
                 100 * (dv / nv - dt / nt), 100 * ga[0], 100 * ga[1]))
    (D5 / "kesifsel-kaynak.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yazildi:", D5 / "kesifsel-kaynak.json")


if __name__ == "__main__":
    main()
