"""
main.py  --  OTOMATIZE VERI BORU HATTI
=======================================
Python ve Yapay Zeka dersi final projesi
Senaryo B: GitHub Issue & Depo Takipcisi

Bu dosya 4 adimi sirayla calistirir:

    1. GitHub API'den canli veri cek
    2. Pandas ile isle, Matplotlib ile grafik ciz
    3. Yapay zekaya (Gemini) gonder, analiz al
    4. Telegram botu ile kanala gonder

Calistirmak icin:  python main.py
"""

import os
import sys
import time

from src import config
from src import data_fetcher
from src import data_processor
from src import llm_analyzer
from src import notifier


def baslik_yaz(yazi):
    """Terminalde adim basliklarini belirgin gosterir."""
    print("")
    print("=" * 60)
    print(yazi)
    print("=" * 60)


def main():
    baslangic = time.time()

    repo = config.TARGET_REPO
    adet = config.ISSUE_COUNT

    # Komut satirindan baska bir depo verilebilir:
    #   python main.py facebook/react
    if len(sys.argv) > 1:
        repo = sys.argv[1]

    baslik_yaz("OTOMATIZE VERI BORU HATTI BASLIYOR")
    print("Hedef depo   :", repo)
    print("Issue sayisi :", adet)
    print("Yapay zeka   :", config.GEMINI_MODEL)

    # ----------------------------------------------------------- 1. ADIM
    baslik_yaz("1. ADIM | GITHUB'DAN CANLI VERI CEKME")

    issues = data_fetcher.fetch_issues(repo, adet)

    if issues is None:
        print("\nVeri cekilemedi, program durduruluyor.")
        return 1

    print("  Ornek kayit: #" + str(issues[0]["number"]), "-", issues[0]["title"][:50])

    # ----------------------------------------------------------- 2. ADIM
    baslik_yaz("2. ADIM | PANDAS ILE ISLEME VE GRAFIK")

    df = data_processor.to_dataframe(issues)
    df = data_processor.clean(df)
    dagilim = data_processor.label_distribution(df)
    ozet = data_processor.summarize(df, dagilim)

    print("")
    print("  Toplam issue   :", ozet["toplam_issue"],
          "(acik", ozet["acik"], "/ kapali", ozet["kapali"], ")")
    print("  Ortalama yorum :", ozet["ortalama_yorum"])
    print("  En cok kullanilan etiketler:")

    sira = 0
    for etiket in ozet["etiket_dagilimi"]:
        if sira >= 5:
            break
        adet_etiket = ozet["etiket_dagilimi"][etiket]
        print("     -", etiket, "->", adet_etiket, "issue")
        sira += 1

    print("")
    grafik_yolu = data_processor.create_chart(dagilim, repo, ozet["toplam_issue"])

    # ----------------------------------------------------------- 3. ADIM
    baslik_yaz("3. ADIM | YAPAY ZEKA ILE ANALIZ")

    analiz, kaynak = llm_analyzer.analyze(df, ozet, repo)

    print("")
    print("  --- Yapay zekanin cevabi ---")
    for satir in analiz.split("\n"):
        print("  " + satir)

    # ----------------------------------------------------------- 4. ADIM
    baslik_yaz("4. ADIM | TELEGRAM BOTU ILE BILDIRIM")

    mesaj = notifier.format_report(analiz, ozet, repo, kaynak)

    # Raporun bir kopyasini dosyaya da yaz
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)

    dosya = open(config.REPORT_PATH, "w", encoding="utf-8")
    dosya.write(mesaj)
    dosya.close()
    print("  Rapor dosyaya kaydedildi:", config.REPORT_PATH)

    gonderildi = notifier.send(mesaj, grafik_yolu)

    if gonderildi:
        print("  Bildirim basariyla iletildi.")
    else:
        # Gonderim basarisiz olsa bile program hata vermeden bitsin.
        print("  Bildirim gonderilemedi (yukaridaki mesaja bakin).")

    # ----------------------------------------------------------- BITIS
    sure = time.time() - baslangic

    baslik_yaz("BORU HATTI TAMAMLANDI")
    print("Gecen sure      :", round(sure, 2), "saniye")
    print("Uretilen grafik :", grafik_yolu)
    print("Uretilen rapor  :", config.REPORT_PATH)

    return 0


# Bu dosya dogrudan calistirildiginda main() fonksiyonu devreye girer.
if __name__ == "__main__":
    sys.exit(main())
