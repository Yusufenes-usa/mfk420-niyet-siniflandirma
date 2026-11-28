#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — iki eylem sinifi (randevu_talebi, randevu_iptal) arasindaki
karismalar (betimsel, on kayit disi, 29 Kasim 2026).

NEDEN
  Tez Bolum 5.2 ve 6.1 (on calisma): "Hicbir is akisi tetikleyen sinif
  baska bir is akisi tetikleyen sinifla karistirilmamistir." Ayni
  gozlemin 700 olaylik korpusta gecerli olup olmadigi raporlanmamisti.
  Tez Bolum 5.3, temel cizginin iptal -> talep hatasini en agir hata
  turu olarak anlatir (yanlis is akisini calistirir). Bu betik ayni hata
  turunun dil modelinde gorulup gorulmedigini ve kacinin 0,70 esigini
  asarak insan incelemesinden kactigini sayar.

  Esik kurali WF-03 ile aynidir: guven >= 0,70 otomatik islenir.

GIRDI   tests/deney5/model-tahminler.tsv
CIKTI   tests/deney5/eylem-karisma.json
"""

import csv
import json
from pathlib import Path

D5 = Path("tests/deney5")
ESIK = 0.70
EYLEM = ("randevu_talebi", "randevu_iptal")


def main():
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        satir = [r for r in csv.DictReader(f, delimiter="\t") if r["dogru_mu"] in ("evet", "hayir")]
    sonuc = {"uretici": "scripts/deney5_eylem_karisma.py",
             "not": "Betimsel, on kayit disi. Esik kurali: guven >= 0,70 otomatik.",
             "esik": ESIK}
    for g, t in ((EYLEM[1], EYLEM[0]), (EYLEM[0], EYLEM[1])):
        alt = [r for r in satir if r["sinif"] == g and r["model_tahmini"] == t]
        sonuc["%s->%s" % (g, t)] = {
            "adet": len(alt),
            "esik_ustu_kacak": sum(1 for r in alt if float(r["model_guveni"]) >= ESIK),
            "olaylar": [{"olay_id": r["olay_id"], "guven": float(r["model_guveni"]), "bant": r["bant"],
                         "metin": r["metin"]} for r in alt]}
    with open(D5 / "eylem-karisma.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    for k, v in sonuc.items():
        if "->" in k:
            print(k, v["adet"], "kacak", v["esik_ustu_kacak"])


if __name__ == "__main__":
    main()
