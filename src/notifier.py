"""
notifier.py  --  4. ADIM: TELEGRAM BOTU ILE BILDIRIM
-----------------------------------------------------
Boru hattinin son adimi. Yapay zekanin yazdigi ozeti ve filigranli
grafigi Telegram kanalina gonderir.
"""

import time
from datetime import datetime

import requests

from src import config


# Telegram, bir resmin altyazisinda en fazla 1024 karaktere izin verir.
ALTYAZI_SINIRI = 1024


def format_report(analiz, ozet, repo, kaynak):
    """
    Telegram'a gonderecegimiz mesaj metnini hazirlar.

    <b>...</b> etiketleri yaziyi kalin yapar (Telegram HTML modu).
    """
    tarih = datetime.now().strftime("%d.%m.%Y %H:%M")

    # En cok kullanilan 3 etiketi yan yana yaz
    etiket_yazisi = ""
    sira = 0
    for etiket in ozet["etiket_dagilimi"]:
        if sira >= 3:
            break
        adet = ozet["etiket_dagilimi"][etiket]
        if sira > 0:
            etiket_yazisi += ", "
        etiket_yazisi += etiket + " (" + str(adet) + ")"
        sira += 1

    mesaj = (
        "<b>GUNLUK GELISTIRICI RAPORU</b>\n"
        "<b>Depo:</b> " + repo + "\n"
        "<b>Tarih:</b> " + tarih + "\n"
        "--------------------------------\n\n"

        "<b>VERI OZETI</b>\n"
        "- Incelenen issue: " + str(ozet["toplam_issue"])
        + " (acik " + str(ozet["acik"])
        + " / kapali " + str(ozet["kapali"]) + ")\n"
        "- Toplam yorum: " + str(ozet["toplam_yorum"])
        + " (ortalama " + str(ozet["ortalama_yorum"]) + ")\n"
        "- Katkida bulunan: " + str(ozet["yazar_sayisi"]) + " kisi\n"
        "- One cikan etiketler: " + etiket_yazisi + "\n\n"

        "<b>YAPAY ZEKA ANALIZI</b>\n" + analiz + "\n\n"

        "--------------------------------\n"
        "<i>Otomatik uretildi | Analiz: " + kaynak + "</i>"
    )

    return mesaj


def resim_gonder(altyazi, resim_yolu):
    """
    Telegram'a resim gonderir. Basarili olursa True dondurur.

    Dosya yuklerken baglanti bazen kopabiliyor. Bu gecici bir durum,
    o yuzden birkac kez deniyoruz.
    """
    url = "https://api.telegram.org/bot" + config.TELEGRAM_BOT_TOKEN + "/sendPhoto"

    veri = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "caption": altyazi,
        "parse_mode": "HTML",
    }

    for deneme in range(1, 6):
        try:
            # Dosyayi her denemede yeniden aciyoruz.
            # Acmazsak ikinci denemede bos dosya gonderilir!
            dosya = open(resim_yolu, "rb")
            cevap = requests.post(url, data=veri, files={"photo": dosya}, timeout=60)
            dosya.close()
        except requests.exceptions.RequestException:
            print("  Deneme", deneme, "/5 - baglanti koptu, 3 sn bekleniyor")
            time.sleep(3)
            continue

        if cevap.status_code == 200:
            print("  Grafik gonderildi")
            return True

        print("  Telegram hatasi:", cevap.status_code, cevap.text[:150])
        return False

    print("  HATA: Resim 5 denemede gonderilemedi.")
    return False


def metin_gonder(mesaj):
    """
    Telegram'a sadece yazi gonderir. Basarili olursa True dondurur.
    """
    url = "https://api.telegram.org/bot" + config.TELEGRAM_BOT_TOKEN + "/sendMessage"

    veri = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": mesaj,
        "parse_mode": "HTML",
    }

    for deneme in range(1, 6):
        try:
            cevap = requests.post(url, data=veri, timeout=60)
        except requests.exceptions.RequestException:
            print("  Deneme", deneme, "/5 - baglanti koptu, 3 sn bekleniyor")
            time.sleep(3)
            continue

        if cevap.status_code == 200:
            print("  Rapor metni gonderildi")
            return True

        print("  Telegram hatasi:", cevap.status_code, cevap.text[:150])
        return False

    print("  HATA: Mesaj 5 denemede gonderilemedi.")
    return False


def send(mesaj, resim_yolu):
    """
    Raporu Telegram'a gonderir.

    Mesaj kisaysa resmin altyazisi olarak tek seferde gider.
    Uzunsa once resim, sonra metin ayri mesaj olarak gonderilir.
    """
    # Ayarlar eksikse gondermeyi hic deneme
    if config.TELEGRAM_BOT_TOKEN == "" or config.TELEGRAM_CHAT_ID == "":
        print("  UYARI: TELEGRAM_BOT_TOKEN veya TELEGRAM_CHAT_ID bos.")
        print("  .env dosyasini doldurup tekrar deneyin.")
        return False

    if len(mesaj) <= ALTYAZI_SINIRI:
        # Kisa mesaj: resim ve yazi tek mesajda
        return resim_gonder(mesaj, resim_yolu)

    # Uzun mesaj: once resim, sonra tam metin
    resim_tamam = resim_gonder("<b>GUNLUK GELISTIRICI RAPORU</b>", resim_yolu)
    metin_tamam = metin_gonder(mesaj)

    return resim_tamam and metin_tamam
