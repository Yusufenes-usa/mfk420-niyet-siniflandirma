#!/usr/bin/env python3
"""Deney 5 olcum ozetini ham parti kaydindan uretir.

Girdi : tests/deney5/olcum-partileri.csv   (workflow_runs disa aktarimi)
        tests/deney5/korpus-700.tsv        (mesaj sayisi buradan okunur)
Cikti : tests/deney5/olcum-ozet.json

Bu betik 28 Kasim 2026'da yazildi. Onceki olcum-ozet.json elle hesaplanmisti
ve "mesaj basina" diye etiketlenen degerler 700 mesaja degil, partilerin token
sayilarindan cikarilan 706 siniflandirma cagrisina bolunmustu. Buradaki
"mesaj basina" degerler mesaj sayisina (700) bolunur; cagri sayisi ayrica ve
CIKARIM olarak verilir.

Parti zaman penceresi on kayitta tanimli degildir; 27 Kasim 15:35-15:40 UTC
araligindaki WF-03 satirlari Deney 5 beslemesine aittir (olay_id'ler 'D5'
onekiyle sinirlanmisti). 15:45:47'deki on altinci parti pencerenin
disindadir ve ne isledigi belirlenememistir; ayri raporlanir.
"""
import csv
import json
from pathlib import Path

D5 = Path("tests/deney5")
PENCERE = ("2026-11-27 15:35:00", "2026-11-27 15:40:00")
PARTI_BOYU = 50          # WF-03 toplu sorgusundaki limit (besleme sirasinda)


def main():
    satirlar = list(csv.DictReader(open(D5 / "olcum-partileri.csv", encoding="utf-8")))
    with open(D5 / "korpus-700.tsv", encoding="utf-8") as f:
        mesaj = sum(1 for _ in csv.DictReader(f, delimiter="\t"))

    def ici(r):
        return PENCERE[0] <= r["baslangic"][:19] < PENCERE[1]

    p = [r for r in satirlar if ici(r)]
    disi_ayni_gun = [r for r in satirlar
                     if r["baslangic"].startswith("2026-11-27") and not ici(r)]
    eski = [r for r in satirlar if not r["baslangic"].startswith("2026-11-27")]

    gi = sum(int(r["girdi_token"]) for r in p)
    ci = sum(int(r["cikti_token"]) for r in p)
    usd = round(sum(float(r["maliyet_usd"]) for r in p), 6)
    sure_ms = sum(int(r["sure_ms"]) for r in p)
    kismi = [r for r in p if r["durum"] == "kismi"]
    hata = 0
    for r in kismi:
        hata += int(r["hata_mesaji"].split()[0])

    # Cagri sayisi kayitta yok. Partinin girdi tokeni / mesaj basina girdi
    # tokeni ile cikarilir: tam partiler ~50, son kucuk parti ~6.
    tam = [r for r in p if int(r["girdi_token"]) > 20000]
    kucuk = [r for r in p if int(r["girdi_token"]) <= 20000]
    tam_ort = sum(int(r["girdi_token"]) for r in tam) / (len(tam) * PARTI_BOYU)
    kucuk_cagri = [round(int(r["girdi_token"]) / tam_ort) for r in kucuk]
    cagri = len(tam) * PARTI_BOYU + sum(kucuk_cagri)

    ozet = {
        "kaynak": "tests/deney5/olcum-partileri.csv",
        "uretici": "scripts/deney5_olcum_ozet.py",
        "pencere_utc": "%s - %s" % (min(r["baslangic"][:19] for r in p),
                                    max(r["baslangic"][:19] for r in p)),
        "parti_sayisi": len(p),
        "mesaj_sayisi": mesaj,
        "girdi_token": gi,
        "cikti_token": ci,
        "toplam_maliyet_usd": usd,
        "toplam_sure_sn": round(sure_ms / 1000, 1),
        "mesaj_basina_maliyet_usd": round(usd / mesaj, 6),
        "mesaj_basina_girdi_token": round(gi / mesaj, 1),
        "mesaj_basina_cikti_token": round(ci / mesaj, 1),
        "mesaj_basina_isleme_hizi_ms": round(sure_ms / mesaj, 1),
        "kismi_parti": len(kismi),
        "bildirilen_mesaj_hatasi": hata,
        "cikarim": {
            "siniflandirma_cagrisi": cagri,
            "yeniden_deneme": cagri - mesaj,
            "yontem": ("%d tam parti x %d + kucuk parti(lar) %s; kucuk parti "
                       "cagri sayisi = girdi token / tam partilerin cagri basina "
                       "ortalama girdi tokeni (%.1f)"
                       % (len(tam), PARTI_BOYU, kucuk_cagri, tam_ort)),
            "durum": ("KAYITTAN SAYILMADI, TOKENLARDAN CIKARILDI. Dogrulama: "
                      "messages tablosunda D5 olaylari icin sum(siniflama_denemesi)"),
        },
        "pencere_disi_ayni_gun": [
            {"baslangic": r["baslangic"][:19], "girdi_token": int(r["girdi_token"]),
             "maliyet_usd": float(r["maliyet_usd"]),
             "not": "Ozete dahil edilmedi; ne isledigi belirlenemedi"}
            for r in disi_ayni_gun],
        "deney5_disi_tek_mesaj_kosulari": {
            "not": ("Deney 5'e AIT DEGIL. 19-21 Kasim 2026, normal sohbet yolu, "
                    "tek mesajlik kosular. Deney 5 tek mesaj gecikmesini olcmedi."),
            "kosu": len(eski),
            "tarih": "%s - %s" % (min(r["baslangic"][:10] for r in eski),
                                  max(r["baslangic"][:10] for r in eski)),
            "sure_ms_ortalama": round(sum(int(r["sure_ms"]) for r in eski) / len(eski), 1),
            "sure_ms_aralik": [min(int(r["sure_ms"]) for r in eski),
                               max(int(r["sure_ms"]) for r in eski)],
        },
    }
    json.dump(ozet, open(D5 / "olcum-ozet.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(ozet, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
