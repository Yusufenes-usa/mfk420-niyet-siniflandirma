#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Danisman geri bildirimi uzerine eklenen uc analiz (8 Aralik 2026).

HEPSI ON KAYIT DISI VE BETIMSELDIR. Esik, cetvel, referans etiket ve
manset sonuc degistirilmemistir; yalnizca mevcut tahmin dosyasi yeniden
okunmustur.

  1. Guvenilirlik diyagrami verisi (madde 10) -> guvenilirlik-diyagrami.json
  2. Risk-kapsam egrisi verisi (madde 12)    -> risk-kapsam.json
  3. Teknik hata duyarlilik analizi (madde 5) -> teknik-hata-duyarlilik.json

Girdi : tests/deney5/model-tahminler.tsv  (700 satir)
Cikti : tests/deney5/*.json  +  analysis/*.png|svg
"""

import csv
import json
import os
import random

VERI = "tests/deney5/model-tahminler.tsv"
CIKTI_JSON = "tests/deney5"
TEKRAR, TOHUM = 10000, 42          # ana analizlerle ayni bootstrap ayari


# --------------------------------------------------------------- veri okuma
def satirlar():
    with open(VERI, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


TEKNIK = "(teknik_hata)"


def siniflanan(hepsi):
    """Model tahmini bulunan 699 olay. Teknik hatali olay disarida kalir.

    Teknik hatali satirda model_tahmini "(teknik_hata)", model_guveni bos ve
    dogru_mu "teknik_hata" yazar; uc denemede de bos yanit donen olaydir.
    """
    return [r for r in hepsi
            if r["model_tahmini"] not in ("", "null", None, TEKNIK)
            and r["model_guveni"] not in ("", "null", None)]


def guven(r):
    return float(r["model_guveni"])


def dogru(r):
    return r["dogru_mu"] == "evet"


# --------------------------------------------------------------- yardimcilar
def bootstrap_ga(degerler, islev, tekrar=TEKRAR, tohum=TOHUM):
    """Yuzde 95 persentil bootstrap araligi."""
    rastgele = random.Random(tohum)
    n = len(degerler)
    if n == 0:
        return [None, None]
    orneklemler = []
    for _ in range(tekrar):
        ornek = [degerler[rastgele.randrange(n)] for _ in range(n)]
        orneklemler.append(islev(ornek))
    orneklemler.sort()
    return [orneklemler[int(0.025 * tekrar)], orneklemler[int(0.975 * tekrar)]]


def makro_f1(kayitlar, siniflar):
    """Gercek ve tahmin kolonlarindan makro F1."""
    toplam = 0.0
    for s in siniflar:
        dp = sum(1 for r in kayitlar if r["sinif"] == s and r["model_tahmini"] == s)
        yp = sum(1 for r in kayitlar if r["sinif"] != s and r["model_tahmini"] == s)
        yn = sum(1 for r in kayitlar if r["sinif"] == s and r["model_tahmini"] != s)
        kesinlik = dp / (dp + yp) if dp + yp else 0.0
        duyarlilik = dp / (dp + yn) if dp + yn else 0.0
        f1 = 2 * kesinlik * duyarlilik / (kesinlik + duyarlilik) if kesinlik + duyarlilik else 0.0
        toplam += f1
    return toplam / len(siniflar)


# ------------------------------------------------ 1. guvenilirlik diyagrami
def guvenilirlik_diyagrami(sin):
    """Esit genislikli 10 kova; her kovada ortalama guven ve gozlenen dogruluk.

    ECE, kova agirliklariyla |guven - dogruluk| ortalamasidir; sonuclar.json
    icindeki ECE ile ayni tanimla hesaplanir ve karsilastirma icin yazilir.
    """
    # KOVA SINIRI: scripts/deney5_metrik.py ile AYNI olmak zorunda, yoksa
    # makalede iki farkli ECE cikar. Orada kovalar sagdan kapalidir: (alt, ust],
    # ilk kova kendi alt sinirini da kapsar. Fark isareti de ayni tanimdadir:
    # fark = guven - dogruluk (pozitif = asiri guvenli).
    kovalar = []
    ece = 0.0
    n = len(sin)
    for i in range(10):
        alt, ust = i / 10.0, (i + 1) / 10.0
        if i == 0:
            icinde = [r for r in sin if alt <= guven(r) <= ust]
        else:
            icinde = [r for r in sin if alt < guven(r) <= ust]
        if not icinde:
            continue
        og = sum(guven(r) for r in icinde) / len(icinde)
        dg = sum(1 for r in icinde if dogru(r)) / len(icinde)
        ece += len(icinde) / n * abs(og - dg)
        kovalar.append({"alt": alt, "ust": ust, "n": len(icinde),
                        "ortalama_guven": og, "dogruluk": dg, "fark": og - dg})
    return {
        "uretici": "scripts/makale_hakem_analizleri.py",
        "not": ("On kayit disi, betimsel. Danisman geri bildiriminin 10. maddesi. "
                "Guven, modelin kendi beyan ettigi degerdir; sonsal olasilik degildir."),
        "n": n, "kova_sayisi": 10, "kovalar": kovalar,
        "ece_yeniden_hesap": ece,
        "ortalama_guven": sum(guven(r) for r in sin) / n,
        "ortalama_dogruluk": sum(1 for r in sin if dogru(r)) / n,
    }


# ---------------------------------------------------- 2. risk-kapsam egrisi
def risk_kapsam(sin):
    """Her esikte kapsam, secici dogruluk/hata ve kacak hata sayisi.

    Esikler 0,50-0,95 arasinda 0,05 adimla; ayrica ana metindeki bes esik
    bu kumenin icindedir.
    """
    n = len(sin)
    noktalar = []
    for k in range(50, 100, 5):
        esik = k / 100.0
        otomatik = [r for r in sin if guven(r) >= esik]
        personele = n - len(otomatik)
        kacak = sum(1 for r in otomatik if not dogru(r))
        kapsam = len(otomatik) / n
        secici_dogruluk = (len(otomatik) - kacak) / len(otomatik) if otomatik else None
        noktalar.append({
            "esik": esik,
            "otomatik": len(otomatik),
            "kapsam": kapsam,
            "secici_dogruluk": secici_dogruluk,
            "secici_hata": (1 - secici_dogruluk) if secici_dogruluk is not None else None,
            "personele": personele,
            "personele_orani": personele / n,
            "kacak_hata": kacak,
            "kacak_hata_orani_tum_kumede": kacak / n,
        })
    return {
        "uretici": "scripts/makale_hakem_analizleri.py",
        "not": ("On kayit disi, betimsel. Danisman geri bildiriminin 12. maddesi. "
                "Ana metindeki esik 0,70 gelistirme kumesinde secilmis ve "
                "sinama kumesine bakilmadan sabitlenmistir; bu egri o karari "
                "degistirmez, baglamini gosterir."),
        "n": n, "noktalar": noktalar,
    }


# --------------------------------------- 3. teknik hata duyarlilik analizi
def teknik_hata_duyarlilik(hepsi, sin):
    """Teknik hatali olay basarisiz cikti sayilirsa olculer ne olur?

    Iki okuma verilir:
      A) Ana metindeki okuma  - olay disarida (n = 699)
      B) Duyarlilik okumasi   - olay yanlis sayilir (n = 700)
    """
    siniflar = sorted({r["sinif"] for r in hepsi})
    sin_id = {r["olay_id"] for r in sin}
    eksik = [r for r in hepsi if r["olay_id"] not in sin_id]

    # A: mevcut okuma
    dogru_a = sum(1 for r in sin if dogru(r))
    a = {"n": len(sin), "dogru": dogru_a, "dogruluk": dogru_a / len(sin),
         "makro_f1": makro_f1(sin, siniflar)}
    bayraklar = [1 if dogru(r) else 0 for r in sin]
    a["dogruluk_ga"] = bootstrap_ga(bayraklar, lambda x: sum(x) / len(x))

    # B: teknik hata yanlis sayilir. Makro F1 icin tahmin "hicbir sinif"
    # olarak islenir: ilgili sinifin yanlis negatifi artar, kimsenin
    # yanlis pozitifi artmaz.
    genis = sin + [dict(r, model_tahmini="__hicbir_sinif__") for r in eksik]
    dogru_b = dogru_a
    b = {"n": len(genis), "dogru": dogru_b, "dogruluk": dogru_b / len(genis),
         "makro_f1": makro_f1(genis, siniflar)}
    bayraklar_b = bayraklar + [0] * len(eksik)
    b["dogruluk_ga"] = bootstrap_ga(bayraklar_b, lambda x: sum(x) / len(x))

    return {
        "uretici": "scripts/makale_hakem_analizleri.py",
        "not": ("On kayit disi, betimsel. Danisman geri bildiriminin 5. maddesi. "
                "Manset sonuc A okumasidir; B yalnizca duyarliligi gosterir."),
        "teknik_hatali_olaylar": [r["olay_id"] for r in eksik],
        "teknik_hatali_olayin_sinifi": [r["sinif"] for r in eksik],
        "a_olay_disarida": a,
        "b_olay_yanlis_sayilir": b,
        "dogruluk_farki_puan": 100 * (a["dogruluk"] - b["dogruluk"]),
        "makro_f1_farki": a["makro_f1"] - b["makro_f1"],
    }


# ----------------------------------------------------------------- sekiller
def sekilleri_uret(gd, rk):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    MUREKKEP, MUREKKEP_ACIK = "#1a1c19", "#5c6159"
    IZGARA, ZEMIN = "#e3e5e0", "#fcfcfb"
    MODEL, TEMEL = "#1d4ed8", "#d97706"
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.edgecolor": IZGARA, "axes.labelcolor": MUREKKEP,
        "axes.titlesize": 10.5, "axes.titleweight": "bold",
        "axes.titlecolor": MUREKKEP,
        "xtick.color": MUREKKEP_ACIK, "ytick.color": MUREKKEP_ACIK,
        "figure.facecolor": ZEMIN, "axes.facecolor": ZEMIN,
        "savefig.facecolor": ZEMIN, "legend.frameon": False,
    })
    os.makedirs("analysis", exist_ok=True)

    def sadelestir(ax):
        for k in ("top", "right"):
            ax.spines[k].set_visible(False)
        ax.spines["left"].set_color(IZGARA)
        ax.spines["bottom"].set_color(IZGARA)
        ax.yaxis.grid(True, color=IZGARA, linewidth=.8)
        ax.set_axisbelow(True)

    from matplotlib.ticker import FuncFormatter
    # Turkce ondalik ayirici: eksen etiketlerinde de virgul kullanilir.
    vir1 = FuncFormatter(lambda x, _: ("%.1f" % x).replace(".", ","))
    vir0 = FuncFormatter(lambda x, _: ("%d" % x))

    def kaydet(fig, ad):
        for uz, dpi in (("png", 300), ("svg", 300)):
            fig.savefig(os.path.join("analysis", ad + "." + uz), dpi=dpi,
                        bbox_inches="tight")
        plt.close(fig)
        print("  yazildi: analysis/" + ad + ".{png,svg}")

    # --- guvenilirlik diyagrami: iki panel (kalibrasyon + kova yogunlugu)
    dolu = [k for k in gd["kovalar"] if k["n"] > 0]
    orta = [(k["alt"] + k["ust"]) / 2 for k in dolu]
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(5.1, 5.0), sharex=True,
        gridspec_kw={"height_ratios": [3, 1], "hspace": 0.12})

    ax1.plot([0, 1], [0, 1], linestyle=(0, (4, 3)), linewidth=1.1,
             color=MUREKKEP_ACIK, label="Kusursuz kalibrasyon")
    ax1.plot([k["ortalama_guven"] for k in dolu], [k["dogruluk"] for k in dolu],
             marker="o", markersize=5.5, linewidth=1.8, color=MODEL,
             label="Gözlenen doğruluk")
    for k in dolu:
        ax1.annotate(f"{k['n']}", (k["ortalama_guven"], k["dogruluk"]),
                     textcoords="offset points", xytext=(0, 8),
                     ha="center", fontsize=7.5, color=MUREKKEP_ACIK)
    ax1.set_ylabel("Gözlenen doğruluk")
    ax1.set_ylim(0, 1.04)
    ax1.yaxis.set_major_formatter(vir1)
    ax1.set_title("Model-beyanlı güvenin kalibrasyonu (n = %d)" % gd["n"])
    ax1.legend(loc="upper left")
    sadelestir(ax1)

    ax2.bar(orta, [k["n"] for k in dolu], width=0.085, color=TEMEL, alpha=.85)
    ax2.set_xlabel("Model-beyanlı güven")
    ax2.set_ylabel("Olay")
    ax2.set_xlim(0, 1.02)
    ax2.xaxis.set_major_formatter(vir1)
    ax2.yaxis.set_major_formatter(vir0)
    sadelestir(ax2)
    kaydet(fig, "sekil-guvenilirlik-diyagrami")

    # --- risk-kapsam: kapsam ekseninde secici hata + kacak hata, iki panel
    nk = rk["noktalar"]
    kapsam = [100 * p["kapsam"] for p in nk]
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(5.1, 5.0), sharex=True,
        gridspec_kw={"height_ratios": [2, 1], "hspace": 0.12})

    ax1.plot(kapsam, [100 * p["secici_hata"] for p in nk], marker="o",
             markersize=5, linewidth=1.8, color=MODEL)
    for p in nk:
        if p["esik"] in (0.50, 0.70, 0.90):
            saga = p["esik"] != 0.50
            ax1.annotate(("eşik " + ("%.2f" % p["esik"]).replace(".", ",")),
                         (100 * p["kapsam"], 100 * p["secici_hata"]),
                         textcoords="offset points",
                         xytext=((7, 2) if saga else (-8, 8)),
                         ha=("left" if saga else "right"),
                         fontsize=8, color=MUREKKEP)
    ax1.set_ylabel("Otomatik işlenende hata (%)")
    ax1.set_title("Risk–kapsam ödünleşimi (n = %d)" % rk["n"])
    sadelestir(ax1)

    ax2.plot(kapsam, [p["kacak_hata"] for p in nk], marker="s",
             markersize=5, linewidth=1.8, color=TEMEL)
    ax2.set_xlabel("Kapsam: otomatik işlenen mesaj oranı (%)")
    ax2.set_ylabel("Kaçak hata")
    sadelestir(ax2)
    kaydet(fig, "sekil-risk-kapsam")


# --------------------------------------------------------------------- main
def main():
    hepsi = satirlar()
    sin = siniflanan(hepsi)
    print("okunan: %d satir, siniflanan: %d" % (len(hepsi), len(sin)))

    isler = [
        ("guvenilirlik-diyagrami.json", guvenilirlik_diyagrami(sin)),
        ("risk-kapsam.json", risk_kapsam(sin)),
        ("teknik-hata-duyarlilik.json", teknik_hata_duyarlilik(hepsi, sin)),
    ]
    for ad, veri in isler:
        yol = os.path.join(CIKTI_JSON, ad)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
        print("  yazildi: " + yol)

    sekilleri_uret(isler[0][1], isler[1][1])


if __name__ == "__main__":
    main()
