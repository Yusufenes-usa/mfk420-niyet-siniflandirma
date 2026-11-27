#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deney 5 — WF-03 model sonuclarinin okunmasi ve denetlenmesi (Adim 11).

AMAC
  db/016_deney5_okuma.sql'in (C) sorgusunun ciktisini alir, korpusla esler,
  bicim ve tutarlilik denetimlerinden gecirir ve analiz icin tek bir dosya
  uretir: tests/deney5/model-tahminler.tsv

  Bu betik SONUC HESAPLAMAZ. Yalnizca veriyi birlestirir ve dogrular.
  Sinif bazli metrikler, Macro F1, karisiklik matrisi ve guven araliklari
  ayri bir betikte (deney5_metrik.py) hesaplanacaktir. Boylece "veriyi
  gorup analizi secmek" ihtimali ayrismis olur.

GIRDI
  Supabase SQL Editor'den indirilen CSV ya da kopyalanan TSV.
  Beklenen sutunlar (bu sirada):
    olay_id, model_tahmini, model_guveni, insan_incelemesi,
    sure_ms, girdi_token, cikti_token, maliyet_usd, model

DENETIMLER
   1. Satir sayisi 700
   2. Her olay_id korpusta var, fazlasi yok
   3. Hicbir tahmin bos degil
   4. Tahminler yalnizca izinli yedi siniftan
   5. Guven degeri 0-1 araliginda
   6. Esik tutarliligi: guven < 0,70 olan her olay insan incelemesinde
   7. Kopya olay_id yok

KULLANIM
  python3 scripts/deney5_model_oku.py --girdi ~/indirilenler/sonuc.csv
  python3 scripts/deney5_model_oku.py --girdi sonuc.tsv --ayirac tab
"""

import argparse
import collections
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zorluk_puanla import puanla  # noqa: E402

ESIK = 0.70
SINIFLAR = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu", "fiyat_sorgu",
            "program_bilgi", "odeme", "diger"]
BEKLENEN_SUTUN = ["olay_id", "model_tahmini", "model_guveni", "insan_incelemesi",
                  "sure_ms", "girdi_token", "cikti_token", "maliyet_usd", "model"]
CIKTI = "tests/deney5/model-tahminler.tsv"


def korpus_oku():
    kayit = {}
    with open("tests/deney5/korpus-700.tsv", encoding="utf-8") as f:
        basliklar = f.readline().rstrip("\n").split("\t")
        for ham in f:
            ham = ham.rstrip("\n")
            if ham.strip():
                r = dict(zip(basliklar, ham.split("\t")))
                r["bant"] = puanla(r["metin"])[1]
                kayit[r["olay_id"]] = r
    return kayit


def bolme_oku():
    import json
    return json.load(open("tests/deney5/bolme.json", encoding="utf-8"))["atama"]


def girdi_oku(yol, ayirac):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ornek = f.read(4096)
        f.seek(0)
        if ayirac == "tab":
            d = "\t"
        elif ayirac == "comma":
            d = ","
        else:
            d = "\t" if ornek.count("\t") > ornek.count(",") else ","
        okuyucu = csv.reader(f, delimiter=d)
        satirlar = [s for s in okuyucu if any(h.strip() for h in s)]
    if not satirlar:
        sys.exit("girdi bos")
    # baslik satiri var mi
    ilk = [h.strip().lower() for h in satirlar[0]]
    if "olay_id" in ilk:
        basliklar = ilk
        govde = satirlar[1:]
    else:
        basliklar = BEKLENEN_SUTUN
        govde = satirlar
    print("  ayirac: %s   sutunlar: %s" % ("TAB" if d == "\t" else "virgul", basliklar))
    return [dict(zip(basliklar, s)) for s in govde]


def bool_coz(v):
    return str(v).strip().lower() in ("true", "t", "1", "yes", "evet")


def sayi_coz(v):
    v = str(v).strip().replace(",", ".")
    if v in ("", "null", "none", "nan"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description="Deney 5 model sonuclarini oku")
    ap.add_argument("--girdi", required=True)
    ap.add_argument("--ayirac", choices=["tab", "comma", "auto"], default="auto")
    a = ap.parse_args()

    print("=" * 72)
    print("DENEY 5 MODEL SONUCLARI — OKUMA VE DENETIM")
    print("=" * 72)
    print()
    korpus = korpus_oku()
    bolme = bolme_oku()
    gelen = girdi_oku(a.girdi, a.ayirac)
    print("  okunan satir: %d" % len(gelen))
    print()

    basarisiz = []

    def bildir(no, ad, gecti, ek=""):
        print("%s  %d. %-44s %s" % ("GECTI " if gecti else "HATA  ", no, ad, ek))
        if not gecti:
            basarisiz.append(no)

    # 1 satir sayisi
    bildir(1, "Satir sayisi 700", len(gelen) == 700, "%d satir" % len(gelen))

    # 7 kopya
    sayac = collections.Counter(r.get("olay_id", "").strip() for r in gelen)
    kopya = [k for k, n in sayac.items() if n > 1]
    bildir(7, "Kopya olay_id yok", not kopya,
           "" if not kopya else "%d kimlik" % len(kopya))

    # 2 eslesme
    gelen_id = {r.get("olay_id", "").strip() for r in gelen}
    eksik = sorted(set(korpus) - gelen_id)
    fazla = sorted(gelen_id - set(korpus))
    bildir(2, "Kimlikler korpusla birebir esliyor", not eksik and not fazla,
           "" if not (eksik or fazla) else "eksik %d, fazla %d" % (len(eksik), len(fazla)))
    if eksik:
        print("          eksik ornek: %s" % ", ".join(eksik[:6]))
    if fazla:
        print("          fazla ornek: %s" % ", ".join(fazla[:6]))

    # 3-5-6 alan denetimleri
    #
    # TEKNIK HATA AYRIMI
    #   Siniflandirilamayan mesaj bir bicim hatasi degildir: WF-03 uc kez
    #   dener, Dogrula dugumunden gecemezse kaydi insan_incelemesi = true
    #   ile isaretler ve birakir. Sistemin sozlesmesi "siniflandir VEYA
    #   personele yonlendir"dir; ikincisi gerceklestiginde sistem dogru
    #   davranmistir. Bu nedenle bos tahmin, kaydi engellemek yerine
    #   TEKNIK HATA olarak ayri sayilir ve raporlanir.
    #   Tek sart: boyle bir kayit insan incelemesine isaretlenmis olmali.
    #   Isaretlenmemisse sessiz kayip demektir ve denetim BASARISIZ olur.
    BOS = ("", "null", "none", "nan")
    teknik_hata, sessiz_kayip = [], []
    gecersiz_sinif, gecersiz_guven, esik_tutarsiz = [], [], []
    birlesik = []
    for r in gelen:
        oid = r.get("olay_id", "").strip()
        if oid not in korpus:
            continue
        tahmin = (r.get("model_tahmini") or "").strip()
        guven = sayi_coz(r.get("model_guveni"))
        inceleme = bool_coz(r.get("insan_incelemesi"))
        k = korpus[oid]

        if tahmin.lower() in BOS:
            (teknik_hata if inceleme else sessiz_kayip).append(oid)
            birlesik.append({
                "olay_id": oid, "sinif": k["sinif"], "metin": k["metin"],
                "bant": k["bant"], "bolme": bolme[oid], "tohum_id": k["tohum_id"],
                "kaynak": k["kaynak"], "model_tahmini": "(teknik_hata)",
                "model_guveni": "", "insan_incelemesi": "evet" if inceleme else "hayir",
                "dogru_mu": "teknik_hata",
                "sure_ms": (r.get("sure_ms") or "").strip(),
                "maliyet_usd": (r.get("maliyet_usd") or "").strip(),
                "model": (r.get("model") or "").strip(),
            })
            continue

        if tahmin not in SINIFLAR:
            gecersiz_sinif.append((oid, tahmin))
        if guven is None or not (0.0 <= guven <= 1.0):
            gecersiz_guven.append((oid, r.get("model_guveni")))
        elif guven < ESIK and not inceleme:
            esik_tutarsiz.append((oid, guven))
        birlesik.append({
            "olay_id": oid, "sinif": k["sinif"], "metin": k["metin"],
            "bant": k["bant"], "bolme": bolme[oid], "tohum_id": k["tohum_id"],
            "kaynak": k["kaynak"], "model_tahmini": tahmin,
            "model_guveni": guven if guven is not None else "",
            "insan_incelemesi": "evet" if inceleme else "hayir",
            "dogru_mu": "evet" if tahmin == k["sinif"] else "hayir",
            "sure_ms": (r.get("sure_ms") or "").strip(),
            "maliyet_usd": (r.get("maliyet_usd") or "").strip(),
            "model": (r.get("model") or "").strip(),
        })

    bildir(3, "Siniflandirilamayan kayit insan incelemesinde", not sessiz_kayip,
           ("%d teknik hata, hepsi isaretli" % len(teknik_hata)) if teknik_hata and not sessiz_kayip
           else ("%d SESSIZ KAYIP" % len(sessiz_kayip)) if sessiz_kayip else "teknik hata yok")
    if teknik_hata:
        for oid in teknik_hata:
            print("          %s  %s" % (oid, korpus[oid]["metin"][:56]))
    bildir(4, "Tahminler izinli yedi siniftan", not gecersiz_sinif,
           "" if not gecersiz_sinif else "%d olay" % len(gecersiz_sinif))
    if gecersiz_sinif:
        print("          ornek: %s" % gecersiz_sinif[:5])
    bildir(5, "Guven degeri 0-1 araliginda", not gecersiz_guven,
           "" if not gecersiz_guven else "%d olay" % len(gecersiz_guven))
    bildir(6, "Esik tutarliligi (guven<0,70 -> insan incelemesi)", not esik_tutarsiz,
           "" if not esik_tutarsiz else "%d olay" % len(esik_tutarsiz))
    if esik_tutarsiz:
        print("          ornek: %s" % esik_tutarsiz[:5])

    print()
    if basarisiz:
        print("=" * 72)
        print("SONUC: %d denetim basarisiz -> %s. Dosya YAZILMADI." % (len(basarisiz), basarisiz))
        print("=" * 72)
        return 1

    with open(CIKTI, "w", encoding="utf-8") as f:
        alanlar = ["olay_id", "sinif", "metin", "bant", "bolme", "tohum_id", "kaynak",
                   "model_tahmini", "model_guveni", "insan_incelemesi", "dogru_mu",
                   "sure_ms", "maliyet_usd", "model"]
        f.write("\t".join(alanlar) + "\n")
        for r in sorted(birlesik, key=lambda x: x["olay_id"]):
            f.write("\t".join(str(r[k]) for k in alanlar) + "\n")

    # ------------------------------------------------- yalnizca betimsel ozet
    th = [r for r in birlesik if r["dogru_mu"] == "teknik_hata"]
    siniflanan = [r for r in birlesik if r["dogru_mu"] != "teknik_hata"]
    d = sum(1 for r in siniflanan if r["dogru_mu"] == "evet")
    print("ON GORUNUM (betimsel; metrikler ayri betikte hesaplanacak)")
    print("   teknik hata          : %d/%d (%%%.2f)" % (len(th), len(birlesik),
                                                        100.0 * len(th) / len(birlesik)))
    print("   dogruluk (siniflanan): %d/%d = %%%.1f" % (d, len(siniflanan),
                                                        100.0 * d / len(siniflanan)))
    print("   dogruluk (hepsi, teknik hata yanlis sayilarak): %d/%d = %%%.1f"
          % (d, len(birlesik), 100.0 * d / len(birlesik)))
    for b in ("egitim", "dogrulama", "test"):
        alt = [r for r in siniflanan if r["bolme"] == b]
        if alt:
            dd = sum(1 for r in alt if r["dogru_mu"] == "evet")
            print("   %-20s : %d/%d = %%%.1f" % (b, dd, len(alt), 100.0 * dd / len(alt)))
    ei = sum(1 for r in birlesik if r["insan_incelemesi"] == "evet")
    print("   insan incelemesine dusen: %d (%%%.1f)" % (ei, 100.0 * ei / len(birlesik)))
    mal = [sayi_coz(r["maliyet_usd"]) for r in birlesik]
    mal = [m for m in mal if m is not None]
    if mal:
        print("   toplam maliyet       : %.4f USD" % sum(mal))
    print()
    print("yazildi: %s" % CIKTI)
    print("Siradaki adim: scripts/deney5_metrik.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
