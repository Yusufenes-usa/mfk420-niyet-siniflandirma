#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — O6 ölçütüne bağımlılık, betimsel sağlamlık analizi (29 Kasım 2026).
ÖN KAYIT DIŞIDIR; hiçbir hipotez kararında kullanılmaz.

NEDEN
  O6 (ön kayıt §4.1) "3+ sözcüklü mesajda ş ğ ı ü ö ç harflerinden hiçbiri
  yok" diye tanımlıdır. ASCII indirgemesinin VEKİL göstergesidir: doğru
  yazılmış ama özel harf gerektirmeyen mesajlarda da tetiklenir
  ("Randevu almak istiyorum."). Soru: "model zor bantta düşmüyor" bulgusu
  zor bandına O6 yüzünden giren mesajlara mı bağlı?

YÖNTEM
  zor bandından, puanı O6 çıkarıldığında eşiğin (2) altına düşen öğeler
  çıkarılır; kalan zor öğelerde model ve temel çizgi doğruluğu hesaplanır.
  Ön kayıtlı cetvel ve eşik DEĞİŞTİRİLMEZ; bu yalnızca bir duyarlılık bakışıdır.

GİRDİ   tests/deney5/korpus-700.tsv, tests/deney5/model-tahminler.tsv
ÇIKTI   tests/deney5/o6-duyarlilik.json
"""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla, ESIK_ZOR  # noqa: E402
from anahtar_kelime_temel import sinifla  # noqa: E402

D5 = Path("tests/deney5")


def main():
    K = list(csv.DictReader(open(D5 / "korpus-700.tsv", encoding="utf-8"), delimiter="\t"))
    M = {r["olay_id"]: r for r in csv.DictReader(open(D5 / "model-tahminler.tsv", encoding="utf-8"), delimiter="\t")}
    o6_tetik, std, zor, zor_o6siz, bagli, bagli_duzgun = 0, [], [], [], [], []
    for r in K:
        top, bant, det = puanla(r["metin"])
        o6_tetik += det["O6"][0]
        if bant == "standart":
            std.append(r)
            continue
        zor.append(r)
        if top - det["O6"][0] >= ESIK_ZOR:
            zor_o6siz.append(r)
        else:
            bagli.append(r)
            if det["O1"][0] == 0:
                bagli_duzgun.append(r["olay_id"])

    def model(rows):
        rows = [r for r in rows if M[r["olay_id"]]["dogru_mu"] in ("evet", "hayir")]
        return [sum(M[r["olay_id"]]["dogru_mu"] == "evet" for r in rows), len(rows)]

    def temel(rows):
        return [sum(sinifla(r["metin"])[0] == r["sinif"] for r in rows), len(rows)]

    sonuc = {
        "uretici": "scripts/deney5_o6_duyarlilik.py",
        "not": "On kayit disi, betimsel. Cetvel ve esik degistirilmedi.",
        "o6_tetiklenen": [o6_tetik, len(K)],
        "zor": len(zor),
        "o6ya_bagli_zor": len(bagli),
        "o6ya_bagli_bicimce_duzgun": bagli_duzgun,
        "model": {"standart": model(std), "zor_tumu": model(zor), "zor_o6siz": model(zor_o6siz)},
        "temel": {"standart": temel(std), "zor_tumu": temel(zor), "zor_o6siz": temel(zor_o6siz)},
    }
    for kim in ("model", "temel"):
        for ad, (d, n) in sonuc[kim].items():
            print("%-6s %-10s %3d/%3d = %%%.1f" % (kim, ad, d, n, 100 * d / n))
    print("O6 tetiklenen %d/%d; zor %d; O6'ya bagli %d (bicimce duzgun %d)"
          % (o6_tetik, len(K), len(zor), len(bagli), len(bagli_duzgun)))
    (D5 / "o6-duyarlilik.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yazildi:", D5 / "o6-duyarlilik.json")


if __name__ == "__main__":
    main()
