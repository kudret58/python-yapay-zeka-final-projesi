"""
data_processor.py  --  2. ADIM: PANDAS ILE ISLEME VE GRAFIK
------------------------------------------------------------
API'den gelen ham veriyi Pandas tablosuna (DataFrame) cevirir,
temizler, filtreler, gruplar ve Matplotlib ile grafigini cizer.
"""

import os

import matplotlib

# Bu satir, grafik cizerken ekranda pencere acilmasini engeller.
# pyplot'tan ONCE yazilmak zorundadir.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from src import config


def to_dataframe(issues):
    """
    GitHub'dan gelen listeyi Pandas tablosuna cevirir.

    Gelen veri ic ice gecmis haldedir (sozluk icinde sozluk, liste...).
    Biz sadece ihtiyacimiz olan sutunlari alip duz bir tablo yapiyoruz.
    """
    satirlar = []

    for issue in issues:
        # Etiketler sozluk listesi halinde gelir, biz sadece isimlerini aliyoruz
        etiketler = []
        for etiket in issue["labels"]:
            etiketler.append(etiket["name"])

        # Hic etiketi yoksa bos birakmak yerine bir isim verelim
        if len(etiketler) == 0:
            etiketler = ["etiketsiz"]

        satirlar.append({
            "numara": issue["number"],
            "baslik": issue["title"],
            "durum": issue["state"],
            "etiketler": etiketler,
            "yorum_sayisi": issue["comments"],
            "yazar": issue["user"]["login"],
            "olusturulma": issue["created_at"],
        })

    df = pd.DataFrame(satirlar)
    print("  Tablo olusturuldu:", len(df), "satir,", len(df.columns), "sutun")
    return df


def clean(df):
    """
    Tabloyu temizler ve yeni bir sutun ekler.
    """
    # Tarih yazisini gercek tarih tipine cevir
    df["olusturulma"] = pd.to_datetime(df["olusturulma"])

    # Basligi bos olan bozuk kayitlari at
    onceki_sayi = len(df)
    df = df[df["baslik"] != ""]

    if len(df) < onceki_sayi:
        print("  ", onceki_sayi - len(df), "bozuk kayit silindi")

    # FILTRELEME ORNEGI: en az bir yorum almis issue'lari isaretle
    df["tartisiliyor"] = df["yorum_sayisi"] > 0

    # En yeniden eskiye sirala
    df = df.sort_values("olusturulma", ascending=False)

    print("  Temizlik sonrasi", len(df), "kayit kaldi")
    return df


def label_distribution(df):
    """
    Hangi etiketten kac tane var, onu sayar.

    Bir issue birden fazla etiket tasiyabilir. Bu yuzden once explode()
    ile her etiketi kendi satirina ayiriyoruz, sonra grupluyoruz.
    """
    acilmis = df.explode("etiketler")
    dagilim = acilmis.groupby("etiketler").size()
    dagilim = dagilim.sort_values(ascending=False)

    print("  ", len(dagilim), "farkli etiket bulundu")
    return dagilim


def summarize(df, dagilim):
    """
    Rapor icin kullanacagimiz sayilari hesaplar ve sozluk olarak dondurur.
    """
    acik_sayisi = len(df[df["durum"] == "open"])
    kapali_sayisi = len(df[df["durum"] == "closed"])

    # En cok yorum alan 3 issue
    en_populer = df.sort_values("yorum_sayisi", ascending=False).head(3)

    ozet = {
        "toplam_issue": len(df),
        "acik": acik_sayisi,
        "kapali": kapali_sayisi,
        "toplam_yorum": int(df["yorum_sayisi"].sum()),
        "ortalama_yorum": round(df["yorum_sayisi"].mean(), 2),
        "tartisilan": int(df["tartisiliyor"].sum()),
        "yazar_sayisi": df["yazar"].nunique(),
        "etiket_dagilimi": dagilim.to_dict(),
        "en_populer_numara": int(en_populer.iloc[0]["numara"]),
    }

    print("  Ozet istatistikler hesaplandi")
    return ozet


def create_chart(dagilim, repo, issue_sayisi):
    """
    Etiket dagilimini cubuk grafik olarak cizer, uzerine filigran basar
    ve PNG dosyasi olarak kaydeder.
    """
    # output klasoru yoksa olustur
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)

    # En cok kullanilan 8 etiketi al.
    # Yatay grafikte en buyuk cubuk ustte gorunsun diye ters cevirdik.
    ilk_sekiz = dagilim.head(8)
    veri = ilk_sekiz.sort_values()

    etiket_isimleri = list(veri.index)
    etiket_sayilari = list(veri.values)

    # Grafigi ciz
    plt.figure(figsize=(10, 6), dpi=140)
    plt.barh(etiket_isimleri, etiket_sayilari, color="#2563eb")

    # Her cubugun ucuna sayisini yaz
    for i in range(len(etiket_sayilari)):
        plt.text(etiket_sayilari[i] + 0.1, i, str(etiket_sayilari[i]),
                 va="center", fontweight="bold", color="#1e3a8a")

    plt.title(repo + " - Son " + str(issue_sayisi) + " Issue'da Etiket Dagilimi",
              fontsize=14, fontweight="bold")
    plt.xlabel("Issue Sayisi")
    plt.ylabel("Etiket")
    plt.grid(axis="x", linestyle="--", alpha=0.3)

    # FILIGRAN: grafigin ortasina capraz, soluk bir yazi
    plt.figtext(0.5, 0.5, config.WATERMARK_TEXT,
                fontsize=30, color="gray", alpha=0.2,
                ha="center", va="center", rotation=28, fontweight="bold")

    plt.tight_layout()
    plt.savefig(config.CHART_PATH)
    plt.close()

    print("  Grafik kaydedildi:", config.CHART_PATH)
    return config.CHART_PATH
