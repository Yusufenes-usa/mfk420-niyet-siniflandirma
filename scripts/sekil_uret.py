#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tez Bolum 6 sekilleri.

Cikti: analysis/ altina hem PNG (200 dpi, sunum ve taslak icin) hem SVG
(vektor, tez metnine gomulecek olan).

RENK SECIMI
  Tez basilacagi icin marka rengi (#ccff00) kullanilmamistir: limon yesili
  beyaz zeminde okunmaz. Iki seri icin #1d4ed8 (model) ve #d97706 (temel
  cizgi) secildi; renk koru ayrimi dogrulandi (protan DeltaE 32,9, normal
  gorme 40,6, zemin karsiti 3:1 uzeri). Gri tonlamali baskida da ayrissin
  diye temel cizgi serisine ayrica tarama dokusu uygulanmistir, yani kimlik
  hicbir durumda yalnizca renge dayanmaz.

  Renk daima VARLIGI izler: model her sekilde ayni mavi, temel cizgi ayni
  turuncudur. Bir sekilde seri sayisi degisse bile renkler kaymaz.

CIFT EKSEN KULLANILMAMISTIR
  Olcegi farkli iki buyukluk (kapsam yuzdesi ve kacak hata sayisi) ayni
  eksende gosterilmez; bunun yerine x eksenini paylasan iki panel kullanilir.
"""

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

MAVI   = "#1d4ed8"   # model (WF-03)
TURUNC = "#d97706"   # anahtar kelime temel cizgisi
# Tarama dokusu, serinin kendi renginin koyu tonuyla cizilir: renkli baskida
# doku hafif kalir, gri tonlamada iki seriyi ayiran ikincil kodlamadir.
TURUNC_KOYU = "#8a4d04"
MUREKKEP      = "#1a1a1a"
MUREKKEP_ACIK = "#5f6368"
IZGARA        = "#e3e5e0"
ZEMIN         = "#fcfcfb"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": IZGARA,
    "axes.labelcolor": MUREKKEP,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": MUREKKEP,
    "xtick.color": MUREKKEP_ACIK,
    "ytick.color": MUREKKEP_ACIK,
    "figure.facecolor": ZEMIN,
    "axes.facecolor": ZEMIN,
    "savefig.facecolor": ZEMIN,
    "legend.frameon": False,
})

CIKTI = "analysis"
os.makedirs(CIKTI, exist_ok=True)


def sadelestir(ax, y_izgara=True):
    """Izgara ve eksenleri geri plana atar."""
    for k in ("top", "right"):
        ax.spines[k].set_visible(False)
    ax.spines["left"].set_color(IZGARA)
    ax.spines["bottom"].set_color(IZGARA)
    if y_izgara:
        ax.yaxis.grid(True, color=IZGARA, linewidth=.8)
        ax.set_axisbelow(True)


def vir(metin):
    """Ondalik ayiriciyi Turkce yazim kuralina cevirir: 89.0 -> 89,0."""
    return metin.replace(".", ",")


def kaydet(fig, ad):
    # SVG tezin icine vektor olarak gomulur; PNG 300 dpi, baski icin.
    for uzanti, cozunurluk in (("png", 300), ("svg", 300)):
        fig.savefig(os.path.join(CIKTI, ad + "." + uzanti),
                    dpi=cozunurluk, bbox_inches="tight")
    plt.close(fig)
    print("  yazildi: " + os.path.join(CIKTI, ad) + ".{png,svg}")


def ikili_cubuk(ax, etiketler, temel, model, bicim="%.1f", birim=""):
    """Iki serili gruplu cubuk. Temel cizgi serisi taramali (gri baski icin)."""
    n = len(etiketler)
    x = range(n)
    g = 0.37
    bosluk = 0.015          # komsu cubuklar arasinda zemin boslugu
    c1 = ax.bar([i - g/2 - bosluk for i in x], temel, g,
                label="Anahtar kelime temel çizgisi",
                color=TURUNC, edgecolor=TURUNC_KOYU, hatch="///", linewidth=.6)
    c2 = ax.bar([i + g/2 + bosluk for i in x], model, g, label="Model (WF-03)",
                color=MAVI, edgecolor=MAVI, linewidth=0)
    for cubuklar in (c1, c2):
        for b in cubuklar:
            ax.annotate(vir(bicim % b.get_height()) + birim,
                        (b.get_x() + b.get_width()/2, b.get_height()),
                        xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", fontsize=7.5,
                        color=MUREKKEP_ACIK)
    ax.set_xticks(list(x))
    ax.set_xticklabels(etiketler)
    sadelestir(ax)


# ---------------------------------------------------------------- Sekil 1
def sekil1_zorluk():
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ikili_cubuk(ax, ["Kolay\n(n=73)", "Orta\n(n=66)", "Zor\n(n=61)"],
                [89.0, 66.7, 63.9], [100.0, 97.0, 95.1], birim="")
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Doğruluk (%)")
    ax.set_title("Zorluk seviyesine göre sınıflandırma doğruluğu", pad=26)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005), fontsize=8, ncol=2)
    fig.text(.5, -.08,
             "Dondurulmuş küme, n = 200. Fark kolay mesajlarda 11,0 puan,\n"
             "zor mesajlarda 31,1 puandır.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-1-zorluga-gore-dogruluk")


# ---------------------------------------------------------------- Sekil 2
def sekil2_sinif_f1():
    siniflar = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu",
                "fiyat_sorgu", "program_bilgi", "odeme", "diger"]
    temel = [.603, .745, .808, .949, .830, .905, .500]
    model = [.960, .984, .982, 1.000, .964, 1.000, .933]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ikili_cubuk(ax, siniflar, temel, model, bicim="%.3f")
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, .25, .5, .75, 1.0])
    ax.set_yticklabels([vir("%.2f" % v) for v in (0, .25, .5, .75, 1.0)])
    ax.set_ylabel("F1 skoru")
    ax.set_title("Sınıf bazlı F1 skorları", pad=26)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005), fontsize=8, ncol=2)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right", fontsize=8)
    fig.text(.5, -.16,
             "İş akışı tetikleyen iki sınıfta (randevu_talebi, randevu_iptal)\n"
             "temel çizginin duyarlılığı %50–60 bandındadır.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-2-sinif-bazli-f1")


# ---------------------------------------------------------------- Sekil 3
def sekil3_esik():
    """Esik taramasi, iki kume yan yana.

    Bu sekil tezin en guclu metodolojik bulgusunu dogrudan gosterir:
    gelistirme kumesinde 0,70'ten 0,60'a inmek kacak hatayi 1'den 5'e
    cikarir; dondurulmus kumede ayni gecis kacak hatayi degistirmez.
    Esik sinama kumesine bakilarak secilseydi 0,60 uygun gorunur ve
    yanlis bir operasyonel karar verilirdi.

    RENK: iki panelde de olculen sey ayni varliktir (model), o yuzden
    tek renk kullanilir. Temel cizginin turuncusu burada kullanilmaz;
    renk varligi izler, panelin konusunu degil.
    """
    esik = [.50, .60, .70, .80, .85, .90]
    veri = {
        "Geliştirme kümesi (n = 81)":   ([95.1, 92.6, 81.5, 71.6, 67.9, 56.8],
                                         [5, 5, 1, 0, 0, 0]),
        "Dondurulmuş küme (n = 200)":   ([94.0, 91.5, 85.5, 78.5, 75.5, 66.0],
                                         [3, 1, 1, 1, 1, 0]),
    }
    fig, eks = plt.subplots(2, 2, figsize=(6.3, 4.1), sharex=True,
                            gridspec_kw={"height_ratios": [2, 1],
                                         "hspace": .16, "wspace": .22})
    for sutun, (baslik, (kapsam, kacak)) in enumerate(veri.items()):
        a1, a2 = eks[0][sutun], eks[1][sutun]
        a1.plot(esik, kapsam, color=MAVI, linewidth=2, marker="o", markersize=5.5,
                zorder=3)
        a2.plot(esik, kacak, color=MAVI, linewidth=2, marker="s", markersize=5.5,
                zorder=3)
        for x, y in zip(esik, kapsam):
            a1.annotate(vir("%.1f" % y), (x, y), xytext=(0, 6),
                        textcoords="offset points", ha="center",
                        fontsize=6.8, color=MUREKKEP_ACIK)
        for x, y in zip(esik, kacak):
            a2.annotate(str(y), (x, y), xytext=(0, 6),
                        textcoords="offset points", ha="center",
                        fontsize=7, color=MUREKKEP_ACIK)
        a1.set_title(baslik, fontsize=9.5)
        a1.set_ylim(48, 104); a2.set_ylim(-.6, 6.4)
        a2.set_yticks([0, 2, 4, 6])
        a2.set_xticks(esik)
        a2.set_xticklabels([vir("%.2f" % e) for e in esik])
        a2.set_xlabel("Güven eşiği")
        for ax in (a1, a2):
            ax.axvline(.70, color=MUREKKEP_ACIK, linewidth=1,
                       linestyle=(0, (4, 3)), zorder=1)
            sadelestir(ax)
        if sutun == 0:
            a1.set_ylabel("Kapsam (%)")
            a2.set_ylabel("Kaçak hata")
            a2.annotate("0,70 → 0,60:\nkaçak hata 1'den 5'e", (.825, 3.1),
                        fontsize=7.2, color=MUREKKEP_ACIK, ha="center")
        else:
            a2.annotate("0,70 → 0,60:\nkaçak hata değişmiyor", (.755, 4.3),
                        fontsize=7.2, color=MUREKKEP_ACIK, ha="center")
    fig.text(.5, -.10,
             "Kesikli çizgi seçilen eşiktir (0,70). Eşik soldaki kümede seçilmiş,\n"
             "sağdaki kümede yalnızca doğrulanmıştır. Kapsam ve kaçak hata\n"
             "ölçekleri farklı olduğu için ayrı satırlarda verilmiştir.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-3-esik-odunlesimi")


# ---------------------------------------------------------------- Sekil 4
def sekil4_karisiklik():
    siniflar = ["randevu_talebi", "randevu_iptal", "uyelik_sorgu",
                "fiyat_sorgu", "program_bilgi", "odeme", "diger"]
    ix = {s: i for i, s in enumerate(siniflar)}
    M = [[0]*7 for _ in range(7)]
    with open("tests/temel-cizgi/tahminler-dondurulmus.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            d, t = r["dogru_sinif"], r["model_tahmin"]
            if d in ix and t in ix:
                M[ix[d]][ix[t]] += 1

    ramp = LinearSegmentedColormap.from_list("mavi", ["#ffffff", MAVI])
    fig, ax = plt.subplots(figsize=(6.0, 5.2))
    en_buyuk = max(max(s) for s in M)
    ax.imshow(M, cmap=ramp, vmin=0, vmax=en_buyuk)
    for i in range(7):
        for j in range(7):
            v = M[i][j]
            if v == 0:
                continue
            ax.text(j, i, str(v), ha="center", va="center", fontsize=9,
                    color=("#ffffff" if v > en_buyuk*.55 else MUREKKEP),
                    fontweight=("bold" if i == j else "normal"))
    ax.set_xticks(range(7)); ax.set_yticks(range(7))
    ax.set_xticklabels(siniflar, rotation=35, ha="right", fontsize=8)
    ax.set_yticklabels(siniflar, fontsize=8)
    ax.set_xlabel("Model tahmini"); ax.set_ylabel("Doğru sınıf")
    ax.set_title("Karışıklık matrisi — model (n = 200)")
    for k in ax.spines.values():
        k.set_visible(False)
    ax.set_xticks([i - .5 for i in range(1, 7)], minor=True)
    ax.set_yticks([i - .5 for i in range(1, 7)], minor=True)
    ax.grid(which="minor", color=ZEMIN, linewidth=2)
    ax.tick_params(which="minor", length=0)
    fig.text(.5, -.16,
             "Beş hatanın dördü 0,70 güven eşiğinin altında gerçekleşmiş,\n"
             "yani insan incelemesine düşmüştür.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-4-karisiklik-matrisi")


# ---------------------------------------------------------------- Sekil 5
def sekil5_yuk():
    adlar = ["Sistem yok\n(her mesajı\ninsan okur)",
             "Anahtar kelime\nsistemi",
             "Bu çalışmanın\nsistemi"]
    insana = [200, 58, 29]
    kacak  = [None, 13, 1]
    renkler = [MUREKKEP_ACIK, TURUNC, MAVI]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(5.7, 3.0),
                                 gridspec_kw={"width_ratios": [1.35, 1],
                                              "wspace": .32})
    c = a1.bar(adlar, insana, .55, color=renkler, linewidth=.6)
    c[1].set_hatch("///"); c[1].set_edgecolor(TURUNC_KOYU)
    c[0].set_edgecolor(MUREKKEP_ACIK); c[2].set_edgecolor(MAVI)
    for b, v in zip(c, insana):
        a1.annotate(str(v), (b.get_x()+b.get_width()/2, v), xytext=(0, 3),
                    textcoords="offset points", ha="center", fontsize=8.5,
                    color=MUREKKEP_ACIK)
    a1.set_ylabel("İnsan dikkati gerektiren mesaj")
    a1.set_ylim(0, 225)
    a1.set_title("Operatöre ulaşan mesaj sayısı")
    sadelestir(a1)
    plt.setp(a1.get_xticklabels(), fontsize=7.5)

    adlar2 = adlar[1:]
    c2 = a2.bar(adlar2, kacak[1:], .45, color=[TURUNC, MAVI], linewidth=.6)
    c2[0].set_hatch("///"); c2[0].set_edgecolor(TURUNC_KOYU)
    c2[1].set_edgecolor(MAVI)
    for b, v in zip(c2, kacak[1:]):
        a2.annotate(str(v), (b.get_x()+b.get_width()/2, v), xytext=(0, 3),
                    textcoords="offset points", ha="center", fontsize=8.5,
                    color=MUREKKEP_ACIK)
    a2.set_ylabel("Kaçak hata")
    a2.set_ylim(0, 16)
    a2.set_title("İnsan incelemesinden kaçan hata")
    sadelestir(a2)
    plt.setp(a2.get_xticklabels(), fontsize=7.5)

    fig.text(.5, -.20,
             "Aynı 200 mesaj. İki ölçü farklı birimlerde olduğu için ayrı\n"
             "panellerde verilmiştir. Sistem yokken kaçak hata tanımsızdır:\n"
             "her mesajı insan okur.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-5-otomasyon-oncesi-sonrasi")


if __name__ == "__main__":
    print("Tez şekilleri üretiliyor...")
    sekil1_zorluk()
    sekil2_sinif_f1()
    sekil3_esik()
    sekil4_karisiklik()
    sekil5_yuk()
    print("Bitti.")
