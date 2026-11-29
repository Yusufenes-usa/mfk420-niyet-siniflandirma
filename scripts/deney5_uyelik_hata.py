#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — uyelik_sorgu hatalarinin dokumu (betimsel, 29 Kasim 2026).

NEDEN
  uyelik_sorgu modelin tek belirgin zayifligidir (F1 0,691, 699 olay).
  Tezde hatalarin yuzey bozuklugundan degil sinif tanimindan geldigi
  savunulacak. Bu betik o savin dayandigi sayilari dosyaya yazar:
  hatalarin hedef sinifi, esik ustu/alti dagilimi ve tohum gruplarina
  gore toplanmasi. Konu etiketi (paket turu, dondurma ...) betikte
  uretilmez; o bir okumadir ve metinde ornekle verilir.

GIRDI   tests/deney5/model-tahminler.tsv
CIKTI   tests/deney5/uyelik-hata.json
"""

import csv
import json
from collections import Counter
from pathlib import Path

D5 = Path("tests/deney5")
ESIK = 0.70


def main():
    with open(D5 / "model-tahminler.tsv", encoding="utf-8") as f:
        satir = [r for r in csv.DictReader(f, delimiter="\t")
                 if r["sinif"] == "uyelik_sorgu" and r["dogru_mu"] in ("evet", "hayir")]
    hata = [r for r in satir if r["dogru_mu"] == "hayir"]
    grup = Counter(r["tohum_id"] for r in hata)
    sonuc = {
        "uretici": "scripts/deney5_uyelik_hata.py",
        "not": "Betimsel, on kayit disi.",
        "olay": len(satir), "hata": len(hata),
        "hedef": dict(Counter(r["model_tahmini"] for r in hata).most_common()),
        "esik_alti": sum(1 for r in hata if float(r["model_guveni"]) < ESIK),
        "esik_ustu_hedef": dict(Counter(r["model_tahmini"] for r in hata
                                        if float(r["model_guveni"]) >= ESIK).most_common()),
        "bant": dict(Counter(r["bant"] for r in hata)),
        "hatali_tohum_grubu": len(grup),
        "toplam_tohum_grubu": len({r["tohum_id"] for r in satir}),
        "en_az_4_hatali_grup": sum(1 for v in grup.values() if v >= 4),
        "en_az_4_hatali_gruptaki_hata": sum(v for v in grup.values() if v >= 4),
        "grup_basina_hata": dict(grup.most_common()),
        "hatalar": [{"olay_id": r["olay_id"], "tahmin": r["model_tahmini"],
                     "guven": float(r["model_guveni"]), "metin": r["metin"]} for r in hata],
    }
    with open(D5 / "uyelik-hata.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    print({k: v for k, v in sonuc.items() if k not in ("hatalar", "grup_basina_hata")})


if __name__ == "__main__":
    main()
