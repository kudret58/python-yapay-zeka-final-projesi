"""
config.py
---------
Projenin butun ayarlari burada toplanir.

Sifre ve anahtar gibi gizli bilgiler kodun icine YAZILMAZ.
Bunlar proje klasorundeki .env dosyasindan okunur.
Boylece kod GitHub'a yuklendiginde anahtarlarimiz sizmaz.
"""

import os

from dotenv import load_dotenv

# .env dosyasindaki satirlari okuyup ortam degiskeni haline getirir.
load_dotenv()


# --- 1. ADIM: VERI KAYNAGI -------------------------------------------------

# Takip edecegimiz GitHub deposu. Herkese acik oldugu icin sifre gerekmez.
TARGET_REPO = os.getenv("TARGET_REPO", "pandas-dev/pandas")

# Kac tane issue cekecegiz?
ISSUE_COUNT = int(os.getenv("ISSUE_COUNT", "30"))

# Istege bagli: GitHub token'i. Bos birakilabilir.
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


# --- 2. ADIM: GRAFIK -------------------------------------------------------

# Grafigin kaydedilecegi klasor ve dosya adi
OUTPUT_DIR = "output"
CHART_PATH = os.path.join(OUTPUT_DIR, "issue_label_dagilimi.png")
REPORT_PATH = os.path.join(OUTPUT_DIR, "son_rapor.txt")

# Grafigin uzerine yazilacak filigran
WATERMARK_TEXT = os.getenv("WATERMARK_TEXT", "Hazirlayan: Ad Soyad")


# --- 3. ADIM: YAPAY ZEKA ---------------------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")


# --- 4. ADIM: BILDIRIM -----------------------------------------------------

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
