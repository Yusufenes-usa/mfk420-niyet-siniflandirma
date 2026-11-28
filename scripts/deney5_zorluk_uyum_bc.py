#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — zorluk uyumu, iki bagimsiz derecelendirici (B ve C).

BU BETIK YANITLAR GELDIKTEN SONRA YAZILMISTIR (29 Kasim 2026).
  On kayitli betik scripts/deney5_kappa.py (commit 0d61881) yanitlardan
  ONCE yazilmistir ve DEGISTIRILMEMISTIR. O betik on kayit §6.2'nin
  tasarimini uygular: arastirmaci (A, 455 olay) ile BIR bagimsiz
  derecelendirici (Z1) arasinda Cohen kappa.

  Gelen veri bu tasarimdan farklidir: 60 olaylik zorluk formunu IKI
  bagimsiz derecelendirici (B ve C) doldurmus, arastirmacinin 455 olaylik
  formu henuz doldurulmamistir. Bu nedenle on kayitli A-Z1 karsilastirmasi
  KOSULAMAZ. Bu betik yalnizca kosulabilecek olani hesaplar: B-C uyumu.

  YONTEM DEGISMEZ. Ayristirici, Cohen kappa, bootstrap GA (10 000 tekrar,
  tohum 42) ve Landis & Koch bandi on kayitli betikten AYNEN ice aktarilir.
  Degisen tek sey karsilastirilan ciftir. Bu bir sapmadir ve
  docs/deney5-sonuclari.md §9'da kayitlidir.

ON KAYIT §6.3 ESIGI
  "Zorluk Cohen kappa >= 0,60" esigi A-Z1 cifti icin tanimlanmistir. B-C
  sonucu bu esikle KARSILASTIRILIR ama BAGLAYICI KARAR bu sonuctan
  verilmez; baglayici karar A geldiginde on kayitli betikle verilir.

BETIMSEL EK — ON KAYITTA YOK
  Yanit suresi 1 sn altindaki olaylar cikarildiginda kappa'nin ne oldugu
  (duyarlilik). On kayitta bir dislama kurali olmadigi icin HICBIR OLAY
  DISLANMAZ; bu hesap yalnizca sonucun bu olaylara bagli olup olmadigini
  gosterir.

GIRDI   tests/deney5/dogrulama/zorluk-B.txt, zorluk-C.txt,
        tests/deney5/dogrulama/ornklem-60-zorluk.tsv
CIKTI   tests/deney5/dogrulama/zorluk-uyum-bc.json
"""

import collections
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deney5_kappa import yanit_oku, cohen, bootstrap, bant  # noqa: E402  (on kayitli, degismedi)

D = Path("tests/deney5/dogrulama")
ETIKET = ["kolay", "orta"]
HIZLI_MS = 1000


def ornek_oku():
    with open(D / "ornklem-60-zorluk.tsv", encoding="utf-8") as f:
        bas = f.readline().rstrip("\n").split("\t")
        return [dict(zip(bas, s.rstrip("\n").split("\t"))) for s in f if s.strip()]


def main():
    ornek = ornek_oku()
    kimlik = [r["olay_id"] for r in ornek]
    R = {}
    for ad in ("B", "C"):
        v, n = yanit_oku(D / ("zorluk-%s.txt" % ad))
        if v is None:
            sys.exit("zorluk-%s.txt yok" % ad)
        R[ad] = v

    # ---------------- 1) dogrulama
    print("=" * 74)
    print("1) GIRDI DOGRULAMASI")
    print("=" * 74)
    hata = []
    for ad, v in R.items():
        y = v["yanit"]
        fazla = sorted(set(y) - set(kimlik))
        eksik = sorted(set(kimlik) - set(y))
        disi = sorted({x for x in y.values() if x not in ETIKET})
        print("   %s: %d yanit | eksik %d | fazla %d | gecersiz deger %s | surum %s | %s sn"
              % (ad, len(y), len(eksik), len(fazla), disi or "yok",
                 v["ustbilgi"].get("surum"), v["ustbilgi"].get("toplam_saniye")))
        if eksik or fazla or disi or len(y) != len(kimlik):
            hata.append(ad)
    if hata:
        sys.exit("girdi hatali: %s" % hata)
    # sira formdaki sirayla ayni mi
    for ad in ("B", "C"):
        metin = (D / ("zorluk-%s.txt" % ad)).read_text(encoding="utf-8")
        sira = [s.split("|")[1] for s in metin.splitlines() if s[:1].isdigit()]
        print("   %s: form sirasi ornekleme sirasiyla %s" % (ad, "AYNI" if sira == kimlik else "FARKLI"))
    print("   bant (mekanik):", dict(collections.Counter(r["bant"] for r in ornek)))

    b = [R["B"]["yanit"][i] for i in kimlik]
    c = [R["C"]["yanit"][i] for i in kimlik]

    # ---------------- 2) uyum
    k = cohen(b, c, ETIKET)
    k["ga"] = bootstrap(lambda p, q: cohen(p, q, ETIKET)["kappa"], b, c)
    kafes = collections.Counter(zip(b, c))
    print()
    print("=" * 74)
    print("2) B-C UYUMU — %d olay" % k["n"])
    print("=" * 74)
    print("   Cohen kappa = %.3f  [%.3f - %.3f]   %s" % (k["kappa"], k["ga"][0], k["ga"][1], k["bant"]))
    print("   ham uyum    = %%%.1f  (%d/%d)   beklenen (sans) = %%%.1f"
          % (100 * k["ham"], k["uyusan"], k["n"], 100 * k["beklenen"]))
    print()
    print("   %-10s %8s %8s %8s" % ("B \\ C", "kolay", "orta", "toplam"))
    for e in ETIKET:
        print("   %-10s %8d %8d %8d" % (e, kafes[(e, "kolay")], kafes[(e, "orta")],
                                       kafes[(e, "kolay")] + kafes[(e, "orta")]))
    print("   %-10s %8d %8d %8d" % ("toplam", kafes[("kolay", "kolay")] + kafes[("orta", "kolay")],
                                   kafes[("kolay", "orta")] + kafes[("orta", "orta")], k["n"]))
    marj = {ad: dict(collections.Counter(x)) for ad, x in (("B", b), ("C", c))}
    print()
    print("   marjinaller: B %s | C %s" % (marj["B"], marj["C"]))

    # ---------------- 3) on kayit esigi
    print()
    print("=" * 74)
    print("3) ON KAYIT §6.3 ESIGI (kappa >= 0,60) — B-C icin BAGLAYICI DEGIL")
    print("=" * 74)
    print("   nokta tahmini %s esigin %s; GA alt siniri %.3f, ust siniri %.3f"
          % ("%.3f" % k["kappa"], "USTUNDE" if k["kappa"] >= 0.60 else "ALTINDA",
             k["ga"][0], k["ga"][1]))

    # ---------------- 4) uyusmayan olaylar
    print()
    print("=" * 74)
    print("4) UYUSMAYAN OLAYLAR")
    print("=" * 74)
    ayri = []
    for r, x, y in zip(ornek, b, c):
        if x != y:
            ayri.append({"olay_id": r["olay_id"], "sinif": r["sinif"], "metin": r["metin"],
                         "B": x, "C": y})
            print("   %-11s %-15s B=%-5s C=%-5s  %s" % (r["olay_id"], r["sinif"], x, y, r["metin"]))
    yon = collections.Counter((a["B"], a["C"]) for a in ayri)
    print("   yon: B kolay/C orta = %d | B orta/C kolay = %d"
          % (yon[("kolay", "orta")], yon[("orta", "kolay")]))
    sinif_ayri = collections.Counter(a["sinif"] for a in ayri)
    sinif_top = collections.Counter(r["sinif"] for r in ornek)
    print("   sinif bazli uyusmazlik:",
          ", ".join("%s %d/%d" % (s, sinif_ayri[s], sinif_top[s]) for s in sorted(sinif_top)))

    # ---------------- 5) yanit suresi (betimsel)
    print()
    print("=" * 74)
    print("5) YANIT SURESI — betimsel, on kayitta dislama kurali YOK")
    print("=" * 74)
    sure = {}
    for ad in ("B", "C"):
        s = [R[ad]["sure"][i] for i in kimlik]
        hiz = [i for i in kimlik if R[ad]["sure"][i] < HIZLI_MS]
        sure[ad] = {"medyan_ms": statistics.median(s), "min_ms": min(s), "max_ms": max(s),
                    "toplam_sn": int(R[ad]["ustbilgi"].get("toplam_saniye", 0)),
                    "alti_1sn": len(hiz), "alti_1sn_olaylar": hiz}
        print("   %s: medyan %d ms, en kisa %d ms, en uzun %d ms, 1 sn alti %d olay %s"
              % (ad, sure[ad]["medyan_ms"], min(s), max(s), len(hiz), hiz))
    hizli = set(sure["B"]["alti_1sn_olaylar"]) | set(sure["C"]["alti_1sn_olaylar"])
    kal = [j for j, i in enumerate(kimlik) if i not in hizli]
    bk, ck = [b[j] for j in kal], [c[j] for j in kal]
    kd = cohen(bk, ck, ETIKET)
    print("   DUYARLILIK: herhangi birinde 1 sn alti %d olay cikarilinca n=%d, kappa=%.3f, ham %%%.1f"
          % (len(hizli), kd["n"], kd["kappa"], 100 * kd["ham"]))
    print("   (sonuc hesabi BUNU KULLANMAZ; tum 60 olay sayilir)")

    cikti = {
        "uretici": "scripts/deney5_zorluk_uyum_bc.py",
        "not": "Yanitlar geldikten sonra yazildi. On kayitli A-Z1 karsilastirmasi kosulamadi "
               "(arastirmaci 455 formu yok). B-C uyumu on kayitli fonksiyonlarla hesaplandi. "
               "§6.3 esigi bu cift icin baglayici degil.",
        "n": k["n"],
        "cohen_bc": {"kappa": k["kappa"], "ga": k["ga"], "ham": k["ham"], "uyusan": k["uyusan"],
                     "beklenen": k["beklenen"], "bant": k["bant"]},
        "kafes": {"%s|%s" % kk: v for kk, v in kafes.items()},
        "marjinal": marj,
        "esik_060": {"nokta_ustunde": k["kappa"] >= 0.60, "baglayici": False},
        "uyusmayan": ayri,
        "sinif_bazli_uyusmazlik": {s: [sinif_ayri[s], sinif_top[s]] for s in sorted(sinif_top)},
        "yanit_suresi": sure,
        "duyarlilik_1sn": {"cikarilan": sorted(hizli), "n": kd["n"], "kappa": kd["kappa"],
                           "ham": kd["ham"], "betimsel": True},
        "ustbilgi": {ad: R[ad]["ustbilgi"] for ad in ("B", "C")},
    }
    (D / "zorluk-uyum-bc.json").write_text(json.dumps(cikti, ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    print()
    print("yazildi: %s" % (D / "zorluk-uyum-bc.json"))


if __name__ == "__main__":
    main()
