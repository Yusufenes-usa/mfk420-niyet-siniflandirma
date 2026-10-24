#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anahtar kelime tabanli temel cizgi siniflandirici (Deney 2 karsilastirmasi).

AMAC
  WF-03'teki buyuk dil modeli siniflandiricisinin basarimini, ayni yedi
  sinifli taksonomiyi kullanan kural tabanli bir temel cizgiye karsi olcmek.
  Tez ve makale icin "model gercekten gerekli mi" sorusunun olculmus yaniti.

YONTEM DISIPLINI
  Kurallar YALNIZCA gelistirme kumesinde (kume = 'gelistirme', 81 olay)
  yazilmistir. Dondurulmus kume (kume = 'dondurulmus', 200 olay) kurallar
  dondurulduktan sonra BIR KEZ calistirilir. Bu, tezin 5.4 bolumundeki esik
  secimi bulgusuyla ayni disiplindir: test kumesinde secim yapmak yanlis
  isletme kararina goturur. Temel cizgiyi test kumesinde iyilestirmek de
  ayni hatadir ve karsilastirmayi gecersiz kilar.

GIRDI
  Sekme ile ayrilmis, basliksiz satirlar (psql -At -F'\t' ciktisi):
    olay_id <TAB> metin <TAB> dogru_sinif <TAB> zorluk [<TAB> model_sinif
    [<TAB> model_guveni]]
  Son iki sutun verilirse model ile esli karsilastirma da hesaplanir.

KULLANIM
  psql ... | python3 scripts/anahtar_kelime_temel.py --kume gelistirme --hatalar
  psql ... | python3 scripts/anahtar_kelime_temel.py --kume dondurulmus \
      --cikti tests/temel-cizgi/tahminler.tsv

Bagimlilik yoktur; yalnizca standart kutuphane. Sunucuda da calisir.
"""

import argparse
import math
import re
import sys
from collections import Counter, defaultdict

# ---------------------------------------------------------------------
# Taksonomi. Sira ONEMLIDIR: ilk eslesen kural kazanir.
#
# Oncelik sirasi, dogru etiketleri uretirken kullanilan K1 kuralindan
# turetilmistir (db/006_sert_vakalar.sql): "bir mesajda birden fazla niyet
# varsa is akisi tetikleyen (eylem gerektiren) niyet secilir". Bu yuzden
# eylem gerektiren siniflar (iptal, randevu, odeme) bilgi sorgularindan
# once gelir. Temel cizgi ile dogru etiketler ayni cok-niyetlilik kuralini
# kullanir; aksi halde karsilastirma temel cizgi aleyhine egilir.
# ---------------------------------------------------------------------
SINIFLAR = [
    "randevu_iptal",
    "randevu_talebi",
    "odeme",
    "fiyat_sorgu",
    "uyelik_sorgu",
    "program_bilgi",
    "diger",
]

# Her kural: (sinif, [desen, ...]). Desenler sade() ciktisi uzerinde,
# yani ASCII'ye indirgenmis kucuk harfli metinde aranir.
#
# Bir desen iki bicimde yazilabilir:
#   "metin"            -> tek duzenli ifade, eslesirse kural tutar
#   ("a", "b")         -> demet; TUMU eslesirse kural tutar
# Demet bicimi, tek basina bir sinifa, baska bir sozcukle birlikte baska
# bir sinifa isaret eden govdeler icindir. "paket" tek basina uyelik
# sorgusudur ("studyo paketi var mi"), fiyat sozcuguyle birlikte fiyat
# sorgusudur ("pt paketleri ne kadar").
#
# Turkce sondan eklemeli oldugu icin desenler govde olarak yazilmistir:
# "iptal" deseni "iptalini", "iptal etmek" biciminin hepsini yakalar.
# Kelime siniri ve ileriye bakis yalnizca yanlis eslesmenin gelistirme
# kumesinde OLCULDUGU yerlerde kullanilmistir; ornegin "kaca kadar acik"
# bir saat sorusudur, "kaca" ise fiyat sorusu.
GUN = (r"(yarin|bugun|bu aksam|bu sabah|pazartesi|sali|carsamba|persembe|"
       r"cuma|cumartesi|pazar|hafta sonu)")

KURALLAR = [
    # ---------------------------------------------------------------
    # Sinif disi korumalar. Isletme gelen kutusuna duzenli olarak dusen
    # ama yedi sinifin hicbirine girmeyen mesajlar; alan sozcukleri
    # tasidiklari icin (ornegin "antrenor alimi") yanlis sinifa
    # gitmemeleri gerekir.
    # ---------------------------------------------------------------
    ("diger", [
        r"\bcv\b", r"eleman alimi", r"personel alimi", r"is basvuru",
        r"is ilani",
    ]),
    # ---------------------------------------------------------------
    # Eylem gerektiren siniflar (K1: is akisi tetikleyen niyet kazanir)
    # ---------------------------------------------------------------
    ("randevu_iptal", [
        r"iptal",
        r"ertele",
        r"gelemeyecek", r"gelemem", r"gelemiyorum", r"gelmeyecegim",
        r"katilamayacak", r"katilamiyorum",
        r"vazgec",
        r"yerine",            # "cumartesi yerine pazar"
        r"degistir",          # "seansi degistirelim"
        r"ara ver",           # "iki hafta ara vermek istiyorum"
        r"olmayacak",         # "bugun olmayacak maalesef"
        r"baska (bir )?gune",
    ]),
    ("randevu_talebi", [
        r"randevu",
        r"rezervasyon",
        r"yer ayir",          # ayirt, ayirtmak, ayiralim
        r"yer cikar",
        r"bos yer", r"bos saat", r"bos mu", r"musait",
        r"kayit olmak istiyorum", r"kaydolmak istiyorum",
        r"gelmek istiyor", r"gelmeyi planl",
        r"gelebilir miyim", r"ne zaman gelebilir",
        r"ders almak istiyorum", r"antrenman almak istiyorum",
        r"ayarla",            # ayarlayalim, ayarlayabilir, ayarlasak
        r"sabitle",
        r"ders yaz", r"yazabilir",
        # Gun adi + saat + talep belirteci birlikte gectiginde randevu
        # talebidir: "yarin 11 olur mu", "mrb yarin bos yrr varmi 8de".
        # Ucu birden arandigi icin "aksam 19 00 dan sonra hangi dersler"
        # gibi program sorularina takilmaz.
        # Sayinin sonunda kelime siniri ARANMAZ: "8de" biciminde yazilan
        # saatler ("yarin bos yrr varmi 8de") aksi halde kacar.
        (GUN, r"\b\d{1,2}", r"(olur mu|var mi|varmi|musait|bos|deneme|uygun)"),
    ]),
    # ---------------------------------------------------------------
    # Bilgi sorgulari
    # ---------------------------------------------------------------
    ("odeme", [
        r"odeme", r"odeyebilir", r"odedi", r"odemek",
        r"fatura",
        r"taksit",
        r"havale", r"\beft\b", r"iban",
        r"kredi karti", r"kart ile", r"kartla",
        r"nakit",
        r"dekont",
        r"hesap numara",
        r"iade", r"geri alabilir", r"geri odeme",
    ]),
    ("fiyat_sorgu", [
        r"fiyat",
        r"ucret",
        r"pahali", r"ucuz",
        r"kac para", r"kaca(?! kadar)", r"ne kadara",
        r"kampanya", r"indirim", r"promosyon", r"\bzam\b",
        r"tarife",
        r"\btl\b", r"lira",
        r"butce",
        r"avantajli", r"rakam",
        # "ne kadar kaldi" kalan sure sorusudur, fiyat sorusu degildir.
        r"ne kadar(?! kaldi)",
        # paket + bedel belirteci -> fiyat; paket tek basina -> uyelik
        (r"paket", r"(ne kadar|fiyat|ucret|kac para|kaca|\btl\b|lira)"),
    ]),
    ("uyelik_sorgu", [
        r"uyelik", r"uyeligim", r"uyelig", r"uye olarak",
        r"abonelik", r"abonman",
        r"ne zaman bitiyor", r"bitis tarihi", r"ne zaman biter", r"bitti mi",
        r"ne zaman dol",      # "benimki ne zaman doluyor"
        r"kalan seans", r"kac seans", r"seansim",
        r"ne kadar kaldi", r"kac gun kaldi",
        r"dondur",            # uyelik dondurma
        r"yenile",            # uyelik yenileme
        r"uzat",
        r"durumum",
        r"paket",             # bedel belirteci yoksa uyelik sorgusu
    ]),
    ("program_bilgi", [
        r"program",
        r"ders saat", r"saat kacta", r"kacta", r"hangi saat", r"hangi gun",
        r"hangi dersler", r"kaca kadar",
        r"egitmen", r"antrenor", r"hoca kim", r"hangi hoca",
        r"calisma saat", r"acik mi", r"kapali mi", r"acilis", r"kapanis",
        r"takvim",
        r"grup ders", r"pilates", r"yoga", r"spinning", r"zumba",
        r"ders var", r"dersi var",
        r"sakin zaman", r"yogun saat",
    ]),
]


def sade(metin):
    """Turkce metni ASCII kucuk harfe indirger.

    Python'un str.lower() metodu 'I' harfini 'i' yapar ama Turkce'de
    noktasiz 'I' kucugu 'i'dir ve 'İ' harfinin kucugu 'i' + birlesen nokta
    (U+0307) olur. Dogrudan lower() kullanmak bu yuzden eslesmeleri bozar.
    Once harf esleme tablosu uygulanir, sonra lower() cagrilir.
    """
    tablo = str.maketrans({
        "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g",
        "ı": "i", "I": "i", "İ": "i", "i": "i",
        "ö": "o", "Ö": "o", "ş": "s", "Ş": "s",
        "ü": "u", "Ü": "u",
        "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u",
    })
    s = metin.translate(tablo).lower()
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def sinifla(metin):
    """Mesaji yedi siniftan birine atar.

    Donen deger: (sinif, eslesen_desen). Hicbir kural eslesmezse
    ('diger', None) doner. Temel cizginin 'diger' sinifi iki farkli seyi
    ortulur: gercekten sinif disi mesajlar ve kurallarin yakalayamadigi
    mesajlar. Modelin 'diger' sinifiyla ayni anlama gelmez; bu fark
    sonuclarda ayrica raporlanir.
    """
    s = sade(metin)
    for sinif, desenler in KURALLAR:
        for d in desenler:
            if isinstance(d, tuple):
                if all(re.search(p, s) for p in d):
                    return sinif, " + ".join(d)
            elif re.search(d, s):
                return sinif, d
    return "diger", None


# ---------------------------------------------------------------------
# Olcum
# ---------------------------------------------------------------------
def metrikler(ciftler):
    """ciftler: [(dogru, tahmin), ...] -> (dogruluk, sinif_bazli, makro_f1)"""
    toplam = len(ciftler)
    dogru_sayi = sum(1 for d, t in ciftler if d == t)
    dogruluk = dogru_sayi / toplam if toplam else 0.0

    sinif_bazli = {}
    f1ler = []
    for c in SINIFLAR:
        tp = sum(1 for d, t in ciftler if d == c and t == c)
        fp = sum(1 for d, t in ciftler if d != c and t == c)
        fn = sum(1 for d, t in ciftler if d == c and t != c)
        kesinlik = tp / (tp + fp) if (tp + fp) else 0.0
        duyarlilik = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * kesinlik * duyarlilik / (kesinlik + duyarlilik)
              if (kesinlik + duyarlilik) else 0.0)
        destek = tp + fn
        sinif_bazli[c] = (kesinlik, duyarlilik, f1, destek)
        if destek:                      # destegi olmayan sinif makroya girmez
            f1ler.append(f1)
    makro_f1 = sum(f1ler) / len(f1ler) if f1ler else 0.0
    return dogruluk, sinif_bazli, makro_f1


def karisiklik(ciftler):
    m = defaultdict(Counter)
    for d, t in ciftler:
        m[d][t] += 1
    return m


def mcnemar_iki_yonlu(b, c):
    """Esli karsilastirma icin tam binom testi (iki yonlu).

    b: modelin dogru, temel cizginin yanlis oldugu olay sayisi
    c: modelin yanlis, temel cizginin dogru oldugu olay sayisi

    Ki-kare yaklasiklamasi yerine tam test kullanilir; b + c kucuk
    oldugunda (bu olcekte beklenen durum) yaklasiklama guvenilir degildir.
    scipy bagimliligi getirmemek icin elle hesaplanir.
    """
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    kuyruk = sum(math.comb(n, i) for i in range(0, k + 1))
    p = 2.0 * kuyruk / (2 ** n)
    return min(1.0, p)


# ---------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kume", required=True,
                    choices=["gelistirme", "dondurulmus"],
                    help="Yalnizca raporda etiket olarak kullanilir.")
    ap.add_argument("--hatalar", action="store_true",
                    help="Yanlis siniflanan mesajlari listele.")
    ap.add_argument("--cikti", help="Tahminlerin yazilacagi TSV dosyasi.")
    a = ap.parse_args()

    satirlar = []
    for ham in sys.stdin:
        ham = ham.rstrip("\n")
        if not ham.strip():
            continue
        p = ham.split("\t")
        if len(p) < 4:
            print("ATLANDI (4 sutundan az): " + ham[:80], file=sys.stderr)
            continue
        satirlar.append(p)

    if not satirlar:
        print("Girdi bos. psql ciktisini boruyla verdiginden emin ol.",
              file=sys.stderr)
        return 1

    model_var = len(satirlar[0]) >= 5 and any(s[4].strip() for s in satirlar)

    kayitlar = []
    for p in satirlar:
        olay_id, metin, dogru, zorluk = p[0], p[1], p[2], p[3]
        model = p[4] if len(p) > 4 else ""
        guven = p[5] if len(p) > 5 else ""
        tahmin, desen = sinifla(metin)
        kayitlar.append({
            "id": olay_id, "metin": metin, "dogru": dogru, "zorluk": zorluk,
            "temel": tahmin, "desen": desen or "", "model": model,
            "guven": guven,
        })

    ciftler = [(k["dogru"], k["temel"]) for k in kayitlar]
    dogruluk, sinif_bazli, makro = metrikler(ciftler)

    print("=" * 66)
    print("ANAHTAR KELIME TEMEL CIZGISI — kume: %s" % a.kume)
    print("=" * 66)
    print("Olay sayisi      : %d" % len(kayitlar))
    print("Dogruluk         : %.4f  (%d/%d)"
          % (dogruluk, sum(1 for d, t in ciftler if d == t), len(ciftler)))
    print("Makro F1         : %.4f" % makro)
    dusen = sum(1 for k in kayitlar if k["temel"] == "diger")
    print("'diger'e dusen   : %d  (%%%.1f) — bunun %d tanesi kural"
          " eslesmedigi icin"
          % (dusen, 100.0 * dusen / len(kayitlar),
             sum(1 for k in kayitlar if not k["desen"])))
    print()
    print("%-16s %9s %10s %7s %8s" % ("sinif", "kesinlik", "duyarlilik",
                                      "F1", "destek"))
    print("-" * 66)
    for c in SINIFLAR:
        ke, du, f1, de = sinif_bazli[c]
        print("%-16s %9.3f %10.3f %7.3f %8d" % (c, ke, du, f1, de))

    print()
    print("Karisiklik matrisi (satir = dogru, sutun = temel cizgi tahmini)")
    kisa = {c: c[:6] for c in SINIFLAR}
    print("%-16s" % "" + "".join("%8s" % kisa[c] for c in SINIFLAR))
    km = karisiklik(ciftler)
    for d in SINIFLAR:
        print("%-16s" % d + "".join("%8d" % km[d][t] for t in SINIFLAR))

    # Zorluga gore
    zor = defaultdict(list)
    for k in kayitlar:
        zor[k["zorluk"] or "(bos)"].append((k["dogru"], k["temel"]))
    if len(zor) > 1:
        print()
        print("Zorluga gore dogruluk")
        for z in sorted(zor):
            dd, _, _ = metrikler(zor[z])
            print("  %-10s %.3f  (n=%d)" % (z, dd, len(zor[z])))

    # Model ile esli karsilastirma
    if model_var:
        m_ciftler = [(k["dogru"], k["model"]) for k in kayitlar
                     if k["model"].strip()]
        m_dogruluk, m_sinif, m_makro = metrikler(m_ciftler)
        ortak = [k for k in kayitlar if k["model"].strip()]
        b = sum(1 for k in ortak
                if k["model"] == k["dogru"] and k["temel"] != k["dogru"])
        c = sum(1 for k in ortak
                if k["model"] != k["dogru"] and k["temel"] == k["dogru"])
        ikisi_de = sum(1 for k in ortak
                       if k["model"] == k["dogru"] and k["temel"] == k["dogru"])
        hicbiri = sum(1 for k in ortak
                      if k["model"] != k["dogru"] and k["temel"] != k["dogru"])
        p = mcnemar_iki_yonlu(b, c)
        print()
        print("=" * 66)
        print("ESLI KARSILASTIRMA — model (WF-03) ve temel cizgi")
        print("=" * 66)
        print("Karsilastirilan olay : %d" % len(ortak))
        print("Model dogrulugu      : %.4f   makro F1 %.4f"
              % (m_dogruluk, m_makro))
        print("Temel cizgi          : %.4f   makro F1 %.4f"
              % (dogruluk, makro))
        print("Fark (yuzde puan)    : %+.2f"
              % (100.0 * (m_dogruluk - dogruluk)))
        print()
        print("  ikisi de dogru          : %d" % ikisi_de)
        print("  yalniz model dogru  (b) : %d" % b)
        print("  yalniz temel dogru  (c) : %d" % c)
        print("  ikisi de yanlis         : %d" % hicbiri)
        print("  McNemar tam test, iki yonlu p = %.5f" % p)
        if p < 0.05:
            print("  -> Fark istatistiksel olarak anlamli (alfa = 0,05).")
        else:
            print("  -> Fark istatistiksel olarak anlamli DEGIL"
                  " (alfa = 0,05).")

    if a.hatalar:
        print()
        print("=" * 66)
        print("YANLIS SINIFLANANLAR (temel cizgi)")
        print("=" * 66)
        for k in kayitlar:
            if k["dogru"] != k["temel"]:
                print("%-10s dogru=%-15s temel=%-15s desen=%-18s %s"
                      % (k["id"], k["dogru"], k["temel"],
                         k["desen"] or "(eslesme yok)", k["metin"][:60]))

    if a.cikti:
        with open(a.cikti, "w", encoding="utf-8") as f:
            f.write("olay_id\tmetin\tdogru_sinif\tzorluk\ttemel_tahmin"
                    "\teslesen_desen\tmodel_tahmin\tmodel_guveni\n")
            for k in kayitlar:
                f.write("\t".join([
                    k["id"], k["metin"].replace("\t", " "), k["dogru"],
                    k["zorluk"], k["temel"], k["desen"], k["model"],
                    k["guven"]]) + "\n")
        print()
        print("Tahminler yazildi: %s" % a.cikti)

    return 0


if __name__ == "__main__":
    sys.exit(main())
