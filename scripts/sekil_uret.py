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


# ------------------------------------------------------------ Deney 3 sekilleri
# Degerler elle yazilmaz: scripts/kappa_hesapla.py'nin urettigi
# tests/deney3/sonuclar.json okunur. Once o betik calistirilmalidir.
#
# RENK: insan etiketleyiciler GRIDIR (MUREKKEP_ACIK). Bu bir tercih degil
# tutarlilik geregidir: Sekil 5 (tezde Sekil 5.4) gri cubugu "her mesaji insan
# okur" durumuna vermistir; renk varligi izler. Model her sekilde oldugu gibi
# MAVI. Gri, paletin kategorik "renk doygunlugu" esiginin altinda kalir; bu
# bilinclidir. Kimlik yalniz renge dayanmaz: her satir adiyla etiketlidir ve
# model isareti ayrica sekil (kare) ile ayrisir. Dogrulayici sonucu: normal
# gorme dE 20,8, protan dE 19,4, zemin karsiti >= 3:1.

# Tezde etiketleyici adlari: hata enjeksiyonu hucreleri A, B1, B2, C1, C2, D
# adlarini kullandigindan ayni harf ikinci bir aileye verilmez. Depodaki
# protokol adlari A, B, C; tezdeki karsiliklari asagidadir.
TEZ_AD = {"A": "Referans", "B": "G1", "C": "G2"}

BANT_ORTA   = "#f4f5f2"   # Landis-Koch "orta" (0,41-0,60)
BANT_ONEMLI = "#eceee9"   # "onemli" (0,61-0,80)
BANT_TAM    = "#e1e4dc"   # "neredeyse tam" (0,81-1,00)


def deney3_oku():
    yol = os.path.join("tests", "deney3", "sonuclar.json")
    with open(yol, encoding="utf-8") as f:
        import json
        return json.load(f)


def landis_koch(ax, ust_etiket=False):
    ax.axvspan(.41, .61, color=BANT_ORTA, zorder=0, linewidth=0)
    ax.axvspan(.61, .80, color=BANT_ONEMLI, zorder=0, linewidth=0)
    ax.axvspan(.80, 1.0, color=BANT_TAM, zorder=0, linewidth=0)
    for x in (.61, .80):
        ax.axvline(x, color=MUREKKEP_ACIK, linewidth=.9,
                   linestyle=(0, (4, 3)), zorder=1)
    if ust_etiket:
        for x, ad in ((.535, "orta"), (.705, "önemli"), (.90, "neredeyse tam")):
            ax.text(x, 1.02, ad, transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=7.2, color=MUREKKEP_ACIK)


def nokta_aralik(ax, satirlar, isaret="o", boyut=6.5):
    """satirlar: [(etiket, deger, alt, ust)] - yukaridan asagiya."""
    for i, (et, d, lo, hi) in enumerate(satirlar):
        ax.plot([lo, hi], [i, i], color=MUREKKEP_ACIK, linewidth=1.8,
                solid_capstyle="round", zorder=3)
        m = isaret[i] if isinstance(isaret, (list, tuple)) else isaret
        ax.plot(d, i, marker=m, markersize=boyut + (1.5 if m == "D" else 0),
                color=MUREKKEP_ACIK, markeredgecolor=ZEMIN,
                markeredgewidth=1.2, zorder=4)
        ax.annotate(vir("%.3f" % d), (hi, i), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=7.6,
                    color=MUREKKEP)
    ax.set_yticks(range(len(satirlar)))
    ax.set_yticklabels([s[0] for s in satirlar], fontsize=8.2)
    ax.set_ylim(len(satirlar) - .5, -.6)
    for k in ("top", "right", "left"):
        ax.spines[k].set_visible(False)
    ax.spines["bottom"].set_color(IZGARA)
    ax.tick_params(axis="y", length=0)


# ---------------------------------------------------------------- Sekil 6
def sekil6_etiketleyici_uyumu():
    R = deney3_oku()
    ik, fl, zk = R["ikili"], R["fleiss"], R["zorluk"]
    T = TEZ_AD
    ust = [(f"{T['A']} – {T['B']} (Cohen κ)", ik["A-B"]["kappa"], *ik["A-B"]["ga"]),
           (f"{T['A']} – {T['C']} (Cohen κ)", ik["A-C"]["kappa"], *ik["A-C"]["ga"]),
           (f"{T['B']} – {T['C']} (Cohen κ)", ik["B-C"]["kappa"], *ik["B-C"]["ga"]),
           ("Üçü birlikte (Fleiss κ)", fl["kappa"], *fl["ga"])]
    alt = [(f"{ad} (n = {zk[z]['n']})", zk[z]["fleiss"], *zk[z]["ga"])
           for z, ad in (("kolay", "Kolay"), ("orta", "Orta"), ("zor", "Zor"))]

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.3, 4.3), sharex=True,
                                 gridspec_kw={"height_ratios": [4, 3],
                                              "hspace": .42})
    for ax in (a1, a2):
        landis_koch(ax, ust_etiket=(ax is a1))
    nokta_aralik(a1, ust, isaret=["o", "o", "o", "D"])
    nokta_aralik(a2, alt, isaret="D")
    a1.set_title("(a) Etiketleyiciler arası uyum, n = 60", loc="left", pad=16)
    a2.set_title("(b) Zorluk düzeyine göre Fleiss κ", loc="left", pad=6)
    a2.set_xlim(.45, 1.04)
    ticks = [.5, .61, .7, .8, .9, 1.0]
    a2.set_xticks(ticks)
    a2.set_xticklabels([vir("%.2f" % t) for t in ticks])
    a2.set_xlabel("κ")
    fig.text(.5, -.11,
             "Referans: tez sahibinin etiketleri; G1 ve G2: bağımsız gönüllüler.\n"
             "Yatay çizgiler, olaylar üzerinden yeniden örneklemeyle (10 000 tekrar)\n"
             "hesaplanan %95 güven aralığıdır. Gölgeli bantlar Landis ve Koch (1977)\n"
             "sınıflamasıdır; kesikli çizgiler ön kayıtlı karar eşikleridir (0,61 ve 0,80).",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-6-etiketleyici-uyumu")


# ---------------------------------------------------------------- Sekil 7
def sekil7_insan_tavani():
    """On kayit §8(b) 'insan tavani' karsilastirmasi, ayni 60 olay uzerinde.

    ON KAYIT DISI, BETIMSELDIR. Model tahminleri dondurulmus kumenin tek
    kosusundan okunur; model yeniden cagrilmaz.
    """
    R = deney3_oku()
    ik, mb = R["ikili"], R["model_betimsel"]
    T = TEZ_AD
    satir = [(f"{T['A']} – {T['B']}", ik["A-B"]["ham"], False),
             (f"{T['A']} – {T['C']}", ik["A-C"]["ham"], False),
             (f"{T['B']} – {T['C']}", ik["B-C"]["ham"], False),
             (f"Model – {T['A']}", mb["Model-A"]["ham"], True),
             (f"Model – {T['B']}", mb["Model-B"]["ham"], True),
             (f"Model – {T['C']}", mb["Model-C"]["ham"], True)]
    satir.sort(key=lambda s: -s[1])
    insan = [s[1] * 100 for s in satir if not s[2]]
    lo, hi = min(insan), max(insan)

    fig, ax = plt.subplots(figsize=(6.0, 3.1))
    ax.axvspan(lo, hi, color=BANT_ONEMLI, zorder=0, linewidth=0)
    ax.text((lo + hi) / 2, 1.02, "etiketleyiciler arası aralık",
            transform=ax.get_xaxis_transform(), ha="center", va="bottom",
            fontsize=7.2, color=MUREKKEP_ACIK)
    for i, (ad, ham, model_mi) in enumerate(satir):
        x = ham * 100
        renk = MAVI if model_mi else MUREKKEP_ACIK
        # Eksen 75'ten basladigi icin noktaya uzanan bir sap uzunluk algisi
        # yaratirdi; bunun yerine tam genislikte notr kilavuz cizgisi.
        ax.axhline(i, color=IZGARA, linewidth=.8, zorder=1)
        ax.plot(x, i, marker=("s" if model_mi else "o"), markersize=7,
                color=renk, markeredgecolor=ZEMIN, markeredgewidth=1.2, zorder=3)
        ax.annotate("%" + vir("%.1f" % x) + f"  ({round(ham*60)}/60)", (x, i),
                    xytext=(7, 0), textcoords="offset points", va="center",
                    fontsize=7.6, color=MUREKKEP)
    ax.set_yticks(range(len(satir)))
    ax.set_yticklabels([s[0] for s in satir], fontsize=8.2)
    ax.set_ylim(len(satir) - .5, -.6)
    ax.set_xlim(75, 104)
    ax.set_xticks([75, 80, 85, 90, 95, 100])
    ax.set_xlabel("Ham uyum (%)")
    for k in ("top", "right", "left"):
        ax.spines[k].set_visible(False)
    ax.spines["bottom"].set_color(IZGARA)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Model ve etiketleyiciler: aynı 60 olayda ham uyum",
                 loc="left", pad=16)
    fig.text(.5, -.21,
             "Gri daire: iki etiketleyici; mavi kare: model ile bir etiketleyici.\n"
             "Referans: tez sahibinin etiketleri; G1 ve G2: bağımsız gönüllüler.\n"
             "Model tahminleri dondurulmuş kümenin tek koşusundan alınmıştır; ek model\n"
             "çağrısı yapılmamıştır. Ön kayıt dışı, betimsel bir karşılaştırmadır.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-7-insan-tavani")


# ===================================================================
# DENEY 5 SEKILLERI (8-11)
#
# UCUNCU RENK
#   Klasik makine ogrenmesi ailesi icin #047857 secildi. Ayrisma
#   OKLab uzerinden hesaplandi (dE x100): normal gormede maviye 25,6
#   turuncuya 26,5; dikromat simulasyonunda (Vienot 1999) en kotu
#   durum 14,0. Esikler: normal gorme >= 15, renk korlugu >= 8.
#   Uc seri ayrica UC FARKLI DOKU tasir, boylece gri tonlamali
#   baskida kimlik renge bagli kalmaz:
#     model          duz
#     temel cizgi    ///
#     klasik ML      ...
#
# DEGERLER DOSYADAN OKUNUR
#   Hicbir sayi bu dosyaya gomulmemistir; tests/deney5/sonuclar.json
#   ve ml-sonuclar.json okunur. Deney 3 sekillerindeki kuralin aynisi.
# ===================================================================

YESIL = "#047857"        # klasik makine ogrenmesi ailesi
YESIL_KOYU = "#024633"

# Sinif ve yontem kodlari depoda ASCII tutulur (SQL, JSON, betik uyumu icin).
# Sekillerde okunabilir Turkce karsiliklari kullanilir.
SINIF_AD = {"randevu_talebi": "randevu talebi", "randevu_iptal": "randevu iptal",
            "uyelik_sorgu": "üyelik sorgu", "fiyat_sorgu": "fiyat sorgu",
            "program_bilgi": "program bilgi", "odeme": "ödeme", "diger": "diğer"}
SINIF_KISA = {"randevu_talebi": "rand. talebi", "randevu_iptal": "rand. iptal",
              "uyelik_sorgu": "üyelik", "fiyat_sorgu": "fiyat",
              "program_bilgi": "program", "odeme": "ödeme", "diger": "diğer"}
YONTEM_AD = {
    "TF-IDF(sozcuk)+NB": "TF-IDF (sözcük) + NB",
    "TF-IDF(sozcuk)+LinearSVC": "TF-IDF (sözcük) + LinearSVC",
    "TF-IDF(sozcuk)+LogReg": "TF-IDF (sözcük) + LogReg",
    "TF-IDF(karakter)+LinearSVC": "TF-IDF (karakter) + LinearSVC",
    "TF-IDF(karakter)+LogReg": "TF-IDF (karakter) + LogReg",
    "Kural tabanli temel cizgi": "Kural tabanlı temel çizgi",
}


def deney5_oku():
    import json
    with open("tests/deney5/sonuclar.json", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- Sekil 8
def sekil8_korpus_karsilastirma():
    """Dondurulmus kume ile Deney 5 korpusu arasindaki dusus.

    FORM: gruplu cubuk. Iki korpus x iki yontem; karsilastirilan sey
    buyukluk, o yuzden cubuk.

    Bu sekil Deney 5'in varlik nedenini tek bakista gosterir: sentetik
    uretimi dondurulmus kume HER IKI yontemi de kayiriyordu, dusus
    modele ozgu degil.
    """
    R = deney5_oku()["deney2_karsilastirma"]
    d2, d5 = R["deney2_dondurulmus_200"], R["deney5_tamami_700"]
    # Tezde deneyler islevsel adlariyla anilir (tez s. 78 dipnotu); sekil
    # etiketi de buna uyar. n = 699: teknik hatali D5K-413-4 iki yontemden de
    # cikarilir, karsilastirma esli kalir.
    etiket = ["Dondurulmuş küme\n(n = %d)" % d2["n"],
              "Ölçeklendirilmiş korpus\n(n = %d)" % d5["n"]]
    temel = [100 * d2["temel_cizgi_dogruluk"], 100 * d5["temel_cizgi_dogruluk"]]
    model = [100 * d2["dogruluk"], 100 * d5["dogruluk"]]

    fig, ax = plt.subplots(figsize=(5.0, 3.3))
    ikili_cubuk(ax, etiket, temel, model, bicim="%.1f", birim="")
    ax.set_ylabel("Doğruluk (%)")
    ax.set_ylim(0, 108)
    # Cubuklar tabandan tavana doldugu icin eksen ici bos alan yok;
    # gosterge eksenin ustune alinir.
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=2,
              fontsize=8, frameon=False, handlelength=1.6,
              columnspacing=1.4, borderpad=0)
    for i, (t, m) in enumerate(zip(temel, model)):
        ax.annotate(vir("%+.1f" % (m - t)) + " puan",
                    (i, max(t, m) + 6), ha="center", fontsize=7.4,
                    color=MUREKKEP_ACIK)
    fig.text(.5, -.152,
             "Her iki yöntem de yeni korpusta düşüyor: model %s → %s, temel çizgi %s → %s.\n"
             "Her sütunda iki yöntem aynı olaylarda ölçülmüştür. Düşüş modele özgü değildir."
             % tuple(vir("%.1f" % v) for v in
                     (model[0], model[1], temel[0], temel[1])),
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-8-korpus-karsilastirma")


# ---------------------------------------------------------------- Sekil 9
def sekil9_yontem_karsilastirma():
    """Yedi yontemin Macro F1 degeri ve %95 bootstrap guven araligi.

    FORM: nokta-aralik. Karsilastirilan sey tek bir olcut ve her birinin
    belirsizligi var; cubuk belirsizligi gosteremez.

    RENK varligi izler: model mavi, kural temel cizgisi turuncu, klasik
    yontemler yesil. Isaret bicimi de aileye gore degisir (D / s / o),
    yani kimlik renge bagli degildir.
    """
    K = deney5_oku()["karsilastirma_595"]

    def aile(ad):
        if ad.startswith("Claude"):
            return MAVI, "D"
        if "temel cizgi" in ad:
            return TURUNC, "s"
        return YESIL, "o"

    satir = [(YONTEM_AD.get(k["yontem"], k["yontem"]), k["makro_f1"],
              k["makro_f1_ga"][0], k["makro_f1_ga"][1]) for k in K]
    renkler = [aile(k["yontem"])[0] for k in K]
    isaretler = [aile(k["yontem"])[1] for k in K]

    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    for i, ((et, d, lo, hi), c, m) in enumerate(zip(satir, renkler, isaretler)):
        ax.plot([lo, hi], [i, i], color=c, linewidth=2, alpha=.55,
                solid_capstyle="round", zorder=3)
        ax.plot(d, i, marker=m, markersize=7 if m == "D" else 6.5, color=c,
                markeredgecolor=ZEMIN, markeredgewidth=1.2, zorder=4)
        ax.annotate(vir("%.3f" % d), (hi, i), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=7.6,
                    color=MUREKKEP)
    ax.set_yticks(range(len(satir)))
    ax.set_yticklabels([s[0] for s in satir], fontsize=8.2)
    ax.set_ylim(len(satir) - .5, -.6)
    for k in ("top", "right", "left"):
        ax.spines[k].set_visible(False)
    ax.spines["bottom"].set_color(IZGARA)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True, color=IZGARA, linewidth=.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Makro F1 (%95 bootstrap güven aralığı)")
    ax.set_xlim(.35, 1.0)
    ax.set_xticks([.4, .5, .6, .7, .8, .9, 1.0])
    ax.set_xticklabels([vir("%.1f" % t) for t in (.4, .5, .6, .7, .8, .9, 1.0)])
    # Renk ve isaret bicimi yontem AILESINI kodlar; satir adlari kimligi
    # zaten tasir, ama ailelerin ne demek oldugu gostergede yazili olmali.
    from matplotlib.lines import Line2D
    ax.legend(handles=[
        Line2D([], [], color=MAVI, marker="D", markersize=6, linewidth=2,
               alpha=.75, markeredgecolor=ZEMIN, label="Dil modeli"),
        Line2D([], [], color=YESIL, marker="o", markersize=6, linewidth=2,
               alpha=.75, markeredgecolor=ZEMIN, label="Klasik makine öğrenmesi"),
        Line2D([], [], color=TURUNC, marker="s", markersize=6, linewidth=2,
               alpha=.75, markeredgecolor=ZEMIN, label="Kural tabanlı temel çizgi"),
    ], loc="upper right", fontsize=7.6, frameon=False, handlelength=1.8,
       borderpad=0, labelspacing=.35)
    fig.text(.5, -.147,
             "Aynı 595 öğe üzerinde. Klasik yöntemler grup bazlı 5 katlı çapraz doğrulamanın\n"
             "kat dışı tahminlerinden; dil modeli eğitilmediği için aynı öğelerde doğrudan.\n"
             "Dil modelinin aralığı diğerlerinin hiçbiriyle örtüşmemektedir.",
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-9-yontem-karsilastirma")


# --------------------------------------------------------------- Sekil 10
def sekil10_karisiklik_d5():
    """Deney 5 karisiklik matrisi.

    FORM: isi haritasi. Olculen sey iki kategorik eksenin kesisimindeki
    buyukluk; tek hue aciktan koyuya (sirali olcut), gokkusagi degil.
    """
    R = deney5_oku()
    m = R["model"]["tamami_700"]
    S = R["siniflar"]
    kisa = [SINIF_KISA[s] for s in S]

    harita = LinearSegmentedColormap.from_list("mavi_rampa", [ZEMIN, MAVI])
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    enb = max(max(r) for r in m["matris"])
    ax.imshow(m["matris"], cmap=harita, vmin=0, vmax=enb)
    for i in range(len(S)):
        for j in range(len(S)):
            v = m["matris"][i][j]
            if v == 0:
                continue
            ax.annotate(str(v), (j, i), ha="center", va="center", fontsize=8,
                        color=ZEMIN if v > enb * .55 else MUREKKEP,
                        fontweight="bold" if i == j else "normal")
    ax.set_xticks(range(len(S)))
    ax.set_xticklabels(kisa, rotation=38, ha="right", fontsize=7.6)
    ax.set_yticks(range(len(S)))
    ax.set_yticklabels(kisa, fontsize=7.6)
    ax.set_xlabel("Modelin tahmini")
    ax.set_ylabel("Gerçek sınıf")
    for k in ("top", "right", "left", "bottom"):
        ax.spines[k].set_visible(False)
    ax.tick_params(length=0)
    en = sorted(((m["matris"][i][j], S[i], S[j])
                 for i in range(len(S)) for j in range(len(S)) if i != j),
                reverse=True)[:2]
    fig.text(.5, -.109,
             "En büyük iki karışma: %s → %s (%d olay) ve %s → %s (%d olay).\n"
             "Köşegen doğru sınıflamalardır."
             % (SINIF_AD[en[0][1]], SINIF_AD[en[0][2]], en[0][0],
                SINIF_AD[en[1][1]], SINIF_AD[en[1][2]], en[1][0]),
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-10-karisiklik-matrisi-d5")


# --------------------------------------------------------------- Sekil 11
def sekil11_esik_d5():
    """Deney 5 esik taramasi — Eksen 2.

    CIFT EKSEN KULLANILMAZ: kapsam ile otomatik dogruluk yuzde, kacak
    hata adettir. Ayni eksende gosterilemezler; x eksenini paylasan iki
    panel kullanilir.
    """
    T = deney5_oku()["esik_taramasi"]
    esik = [t["esik"] for t in T]
    kapsam = [100 * t["kapsam"] for t in T]
    oto = [100 * t["otomatik_dogruluk"] for t in T]
    kacak = [t["kacak_hata"] for t in T]

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(5.6, 4.2), sharex=True,
                                 gridspec_kw={"height_ratios": [2, 1], "hspace": .14})
    a1.plot(esik, kapsam, color=MAVI, linewidth=2, marker="o", markersize=5.5,
            label="Kapsam (otomatik işlenen oran)", zorder=3)
    # Otomatik dogruluk da MODELIN olcutudur; ikinci bir varlik degildir.
    # O yuzden ikinci bir KIMLIK rengi (yesil, turuncu) kullanilmaz: yesil
    # Sekil 9'da klasik ML ailesini, turuncu kural temel cizgisini isaretler.
    # Ikinci olcut notr griyle ve farkli isaret/cizgi bicimiyle ayrilir.
    a1.plot(esik, oto, color=MUREKKEP_ACIK, linewidth=2, marker="^", markersize=5.5,
            linestyle=(0, (5, 2)), label="Otomatik işlem doğruluğu", zorder=3)
    # 0,50 esiginde iki egri kesisir. Etiketi sabit yone koymak orada
    # cakismaya yol acar; yon her noktada hangi serinin ustte oldugundan
    # belirlenir.
    for x, yk, yo in zip(esik, kapsam, oto):
        ust = 1 if yk >= yo else -1
        # Zemin kutusu etiketi hem izgaradan hem de 0,70 kesikli cizgisinden ayirir.
        kutu = dict(facecolor=ZEMIN, edgecolor="none", pad=1.2)
        a1.annotate(vir("%.1f" % yk), (x, yk), xytext=(0, 9 * ust),
                    textcoords="offset points", ha="center", fontsize=6.8,
                    color=MAVI, va="bottom" if ust > 0 else "top",
                    bbox=kutu, zorder=5)
        a1.annotate(vir("%.1f" % yo), (x, yo), xytext=(0, -9 * ust),
                    textcoords="offset points", ha="center", fontsize=6.8,
                    color=MUREKKEP_ACIK, va="top" if ust > 0 else "bottom",
                    bbox=kutu, zorder=5)
    a2.bar(esik, kacak, width=.045, color=MAVI, edgecolor=MAVI,
           linewidth=0, zorder=3)
    for x, y in zip(esik, kacak):
        a2.annotate(str(y), (x, y), xytext=(0, 4), textcoords="offset points",
                    ha="center", fontsize=7, color=MUREKKEP_ACIK, zorder=5,
                    bbox=dict(facecolor=ZEMIN, edgecolor="none", pad=1.2))
    a1.set_ylabel("Yüzde")
    a2.set_ylabel("Kaçak hata")
    a2.set_xlabel("Güven eşiği")
    a1.set_ylim(32, 106)
    a2.set_ylim(0, max(kacak) * 1.3)
    a2.set_xticks(esik)
    a2.set_xticklabels([vir("%.2f" % e) for e in esik])
    for ax in (a1, a2):
        ax.axvline(0.70, color=MUREKKEP_ACIK, linewidth=1,
                   linestyle=(0, (4, 3)), zorder=1)
        sadelestir(ax)
    a1.legend(loc="lower left", fontsize=7.8)
    fig.text(.5, -.119,
             "Kesikli çizgi üretimde kullanılan eşiktir (0,70): kapsam %%%s, otomatik işlem\n"
             "doğruluğu %%%s, kaçak hata %d. Eşik yükseldikçe doğruluk artar, kapsam düşer."
             % (vir("%.1f" % (100 * T[2]["kapsam"])),
                vir("%.1f" % (100 * T[2]["otomatik_dogruluk"])), T[2]["kacak_hata"]),
             fontsize=7.5, color=MUREKKEP_ACIK, ha="center")
    kaydet(fig, "sekil-11-esik-taramasi-d5")


SEKILLER = {"1": sekil1_zorluk, "2": sekil2_sinif_f1, "3": sekil3_esik,
            "4": sekil4_karisiklik, "5": sekil5_yuk,
            "6": sekil6_etiketleyici_uyumu, "7": sekil7_insan_tavani,
            "8": sekil8_korpus_karsilastirma, "9": sekil9_yontem_karsilastirma,
            "10": sekil10_karisiklik_d5, "11": sekil11_esik_d5}


if __name__ == "__main__":
    import sys
    # Arguman verilmezse hepsi uretilir; ornek: python3 scripts/sekil_uret.py 6 7
    secim = sys.argv[1:] or list(SEKILLER)
    print("Tez şekilleri üretiliyor...")
    for k in secim:
        SEKILLER[k]()
    print("Bitti.")
