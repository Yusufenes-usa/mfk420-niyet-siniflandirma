#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — etiket denetimi orneklemi (105 olay) uzerinde referans, iki
degerlendirici ve dil modelinin karsilastirmasi (betimsel, on kayit disi,
29 Kasim 2026).

NEDEN
  On kayitli etiket uyumu (deney5_kappa.py) referansin tekrarlanabilirligini
  olcer. Tezin Bolum 5.8'indeki Sekil 5.6'ya karsilik, ayni sorunun model
  tarafi da sorulur: modelin "hatalari" ile insanlarin referanstan
  ayrildigi olaylar ortusuyor mu? Ozellikle uyelik_sorgu (modelin tek
  belirgin zayifligi) icin.

GIRDI   tests/deney5/dogrulama/yanitlar-B.txt, yanitlar-C.txt,
        tests/deney5/korpus-700.tsv, tests/deney5/model-tahminler.tsv
CIKTI   tests/deney5/dogrulama/etiket-model.json
"""

import csv
import json
from collections import Counter
from pathlib import Path

D5 = Path("tests/deney5")
DG = D5 / "dogrulama"


def yanit(k):
    out = {}
    for satir in open(DG / ("yanitlar-%s.txt" % k), encoding="utf-8"):
        p = satir.strip().split("|")
        if len(p) == 4 and p[0].isdigit():
            out[p[1]] = p[2]
    return out


def main():
    ref = {r["olay_id"]: r for r in csv.DictReader(open(D5 / "korpus-700.tsv", encoding="utf-8"), delimiter="\t")}
    mod = {r["olay_id"]: r for r in csv.DictReader(open(D5 / "model-tahminler.tsv", encoding="utf-8"), delimiter="\t")}
    B, C = yanit("B"), yanit("C")
    ids = sorted(B)
    assert len(ids) == 105 and set(ids) == set(C)
    ham = lambda a, b: sum(1 for i in ids if a(i) == b(i))
    R = lambda i: ref[i]["sinif"]
    M = lambda i: mod[i]["model_tahmini"]
    teknik = [i for i in ids if mod[i]["dogru_mu"] == "teknik_hata"]
    sonuc = {
        "uretici": "scripts/deney5_etiket_model.py",
        "not": "Betimsel, on kayit disi. 105 olay.",
        "teknik_hata_orneklemde": teknik,
        "ham_uyum": {
            "referans_B": ham(R, B.get), "referans_C": ham(R, C.get), "B_C": ham(B.get, C.get),
            "model_referans": ham(M, R), "model_B": ham(M, B.get), "model_C": ham(M, C.get),
        },
        "ikisi_birlikte_referanstan_ayrilan": [
            {"olay_id": i, "metin": ref[i]["metin"], "referans": R(i), "B": B[i], "C": C[i], "model": M(i)}
            for i in ids if B[i] == C[i] != R(i)],
    }
    # model referanstan ayrildiginda en az bir insan modelle ayni mi?
    mh = [i for i in ids if M(i) != R(i) and i not in teknik]
    sonuc["model_hatalari"] = {
        "adet": len(mh),
        "en_az_bir_degerlendirici_modelle_ayni": sum(1 for i in mh if M(i) in (B[i], C[i])),
        "iki_degerlendirici_de_modelle_ayni": sum(1 for i in mh if M(i) == B[i] == C[i]),
        "liste": [{"olay_id": i, "metin": ref[i]["metin"], "referans": R(i), "model": M(i), "B": B[i], "C": C[i]} for i in mh],
    }
    u = [i for i in ids if R(i) == "uyelik_sorgu"]
    sonuc["uyelik_sorgu"] = {
        "olay": len(u),
        "referansla_ayni": {"B": sum(1 for i in u if B[i] == "uyelik_sorgu"),
                            "C": sum(1 for i in u if C[i] == "uyelik_sorgu"),
                            "model": sum(1 for i in u if M(i) == "uyelik_sorgu")},
        "C_secimleri": dict(Counter(C[i] for i in u)),
        "model_secimleri": dict(Counter(M(i) for i in u)),
    }
    with open(DG / "etiket-model.json", "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in sonuc.items() if k not in ("model_hatalari",)}, ensure_ascii=False, indent=1))
    print("model hatalari:", {k: v for k, v in sonuc["model_hatalari"].items() if k != "liste"})


if __name__ == "__main__":
    main()
