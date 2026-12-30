"""
llm_analyzer.py  --  3. ADIM: YAPAY ZEKA ILE ANALIZ
----------------------------------------------------
Pandas ile hesapladigimiz ozeti bir metin (prompt) icine yerlestirip
Google Gemini'ye gonderir ve donen yorumu geri dondurur.
"""

import time

import requests

from src import config


# Modele "sen kimsin" diyen talimat.
# Rol vermek, ciktinin kalitesini belirgin sekilde artirir.
SISTEM_TALIMATI = (
    "Sen deneyimli bir yazilim takim lidersin. Acik kaynak projelerin issue "
    "akisini okuyup ekibe gunluk ozet cikariyorsun. Sadece sana verilen veriye "
    "bak, kendin bilgi uydurma. Cevabini Turkce yaz."
)


def build_prompt(df, ozet, repo):
    """
    Modele gonderecegimiz metni hazirlar.
    """
    # Etiket listesini satir satir yaz (en cok kullanilan 10 tanesi)
    etiket_satirlari = ""
    sayac = 0
    for etiket in ozet["etiket_dagilimi"]:
        if sayac >= 10:
            break
        adet = ozet["etiket_dagilimi"][etiket]
        etiket_satirlari += "- " + etiket + ": " + str(adet) + " issue\n"
        sayac += 1

    # Issue basliklarini numaralandirarak alt alta yaz
    baslik_satirlari = ""
    sira = 1
    for index, satir in df.iterrows():
        baslik_satirlari += str(sira) + ". " + satir["baslik"] + "\n"
        sira += 1

    istem = (
        "Asagida " + repo + " deposundan CANLI olarak cekilmis "
        + str(ozet["toplam_issue"]) + " issue kaydinin ozeti var.\n\n"

        "### SAYISAL OZET\n"
        "- Toplam issue: " + str(ozet["toplam_issue"])
        + " (acik: " + str(ozet["acik"])
        + ", kapali: " + str(ozet["kapali"]) + ")\n"
        "- Toplam yorum: " + str(ozet["toplam_yorum"])
        + " (ortalama: " + str(ozet["ortalama_yorum"]) + ")\n"
        "- Farkli yazar sayisi: " + str(ozet["yazar_sayisi"]) + "\n\n"

        "### ETIKET DAGILIMI\n" + etiket_satirlari + "\n"
        "### ISSUE BASLIKLARI\n" + baslik_satirlari + "\n"

        "### GOREV\n"
        "Bu GitHub bildirimlerine bakarak, yazilimcilarin su an en cok hangi "
        "konuda zorlandigini 3 maddede ozetle.\n\n"
        "Ciktini tam olarak su formatta ver (her madde en fazla 2 cumle):\n\n"
        "1. Konu basligi: aciklama\n"
        "2. Konu basligi: aciklama\n"
        "3. Konu basligi: aciklama\n\n"
        "Sonra 'ONERI:' yazip ekibe tek cumlelik bir tavsiye ver."
    )

    print("  Istem hazirlandi:", len(istem), "karakter")
    return istem


def analyze(df, ozet, repo):
    """
    Istemi Gemini'ye gonderir ve donen metni dondurur.

    Anahtar yoksa veya hata olursa basit bir yedek ozet dondurur,
    boylece program cokmez.
    """
    istem = build_prompt(df, ozet, repo)

    # Anahtar girilmemisse yapay zekaya gitmeden yedek ozeti kullan
    if config.GEMINI_API_KEY == "":
        print("  UYARI: GEMINI_API_KEY bos. Yedek ozet kullaniliyor.")
        print("  Gercek analiz icin .env dosyasina anahtarinizi yazin.")
        return yedek_ozet(ozet, repo), "yedek"

    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           + config.GEMINI_MODEL + ":generateContent")

    basliklar = {
        "Content-Type": "application/json",
        "x-goog-api-key": config.GEMINI_API_KEY,
    }

    govde = {
        "system_instruction": {"parts": [{"text": SISTEM_TALIMATI}]},
        "contents": [{"role": "user", "parts": [{"text": istem}]}],
        "generationConfig": {
            "temperature": 0.4,      # dusuk deger = daha tutarli cevap
            "maxOutputTokens": 2000,
        },
    }

    print("  Gemini'ye gonderiliyor (model:", config.GEMINI_MODEL + ")")

    # Sunucu yogunsa 503 doner. Bu gecici bir durumdur, birkac kez deneyelim.
    cevap = None
    for deneme in range(1, 4):
        try:
            cevap = requests.post(url, headers=basliklar, json=govde, timeout=60)
        except requests.exceptions.RequestException:
            print("  Deneme", deneme, "/3 - baglanti kurulamadi, 3 sn bekleniyor")
            time.sleep(3)
            continue

        # 503 = sunucu yogun, 429 = kota doldu. Ikisi de gecici.
        if cevap.status_code == 503 or cevap.status_code == 429:
            print("  Deneme", deneme, "/3 - sunucu mesgul, 3 sn bekleniyor")
            time.sleep(3)
            cevap = None
            continue

        break

    if cevap is None:
        print("  UYARI: Gemini'ye ulasilamadi. Yedek ozet kullaniliyor.")
        return yedek_ozet(ozet, repo), "yedek"

    if cevap.status_code != 200:
        print("  UYARI: Gemini", cevap.status_code, "kodu dondurdu.")
        print("  Yanit:", cevap.text[:200])
        return yedek_ozet(ozet, repo), "yedek"

    # Gelen JSON'un icinden metni cikar
    sonuc = cevap.json()
    metin = sonuc["candidates"][0]["content"]["parts"][0]["text"]
    metin = metin.strip()

    print("  Analiz alindi:", len(metin), "karakter")
    return metin, "gemini"


def yedek_ozet(ozet, repo):
    """
    Yapay zekaya ulasilamazsa kullanilan basit ozet.
    Programin her kosulda calismasini saglar.
    """
    satirlar = ""
    sira = 1

    for etiket in ozet["etiket_dagilimi"]:
        if sira > 3:
            break
        adet = ozet["etiket_dagilimi"][etiket]
        satirlar += (str(sira) + ". " + etiket + ": Son "
                     + str(ozet["toplam_issue"]) + " issue icinde " + str(adet)
                     + " kez gecti.\n")
        sira += 1

    satirlar += ("\nONERI: " + repo + " deposunda issue basina ortalama "
                 + str(ozet["ortalama_yorum"]) + " yorum dusuyor. "
                 + "En cok konusulan #" + str(ozet["en_populer_numara"])
                 + " numarali kayit once incelenmeli.")

    return satirlar
