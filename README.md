# GitHub Issue & Depo Takipçisi — Otomatize Veri Boru Hattı

**Python ve Yapay Zeka dersi final projesi — Senaryo B**

Bir açık kaynak GitHub deposunun en son açılan issue kayıtlarını **canlı API'den**
çeken, Pandas ile işleyen, yapay zekaya analiz ettiren ve sonucu Telegram kanalına
otomatik gönderen **uçtan uca çalışan bir veri boru hattı (pipeline)**.

---

## Boru Hattı

```
┌──────────────────────┐
│  GitHub REST API     │  1. ADIM — Canlı veri çekme
│  requests · JSON     │  (token gerekmez)
└──────────┬───────────┘
           │  list (JSON kayıtları)
           ▼
┌──────────────────────┐
│  Pandas + Matplotlib │  2. ADIM — İşleme ve grafik
│  DataFrame · groupby │  filigranlı PNG
└──────────┬───────────┘
           │  DataFrame + özet sözlüğü + PNG
           ▼
┌──────────────────────┐
│  Google Gemini       │  3. ADIM — Rol tanımlı prompt
│  generateContent     │  yönetici özeti
└──────────┬───────────┘
           │  metin (str)
           ▼
┌──────────────────────┐
│  Telegram Bot API    │  4. ADIM — Otomatik bildirim
│  sendPhoto · sendMessage │
└──────────────────────┘
```

---

## Dosya Yapısı

```
.
├── main.py                 # 4 adımı sırayla çalıştırır
├── src/
│   ├── config.py           # Ayarlar ve .env okuma
│   ├── data_fetcher.py     # 1. ADIM — GitHub'dan canlı veri
│   ├── data_processor.py   # 2. ADIM — Pandas + filigranlı grafik
│   ├── llm_analyzer.py     # 3. ADIM — Prompt + Gemini
│   └── notifier.py         # 4. ADIM — Telegram gönderimi
├── output/                 # Üretilen grafik ve rapor
├── requirements.txt
├── .env.example            # Örnek ayar dosyası
└── .gitignore              # .env'i korur
```

---

## Kurulum

**1. Bağımlılıkları kurun**

```bash
pip install -r requirements.txt
```

**2. Ayar dosyasını oluşturun**

```bash
copy .env.example .env     # Windows
cp .env.example .env       # Linux / macOS
```

**3. Anahtarları alın ve `.env` içine yazın**

| Ayar | Nereden alınır |
|---|---|
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) — ücretsiz |
| `TELEGRAM_BOT_TOKEN` | Telegram'da **@BotFather** → `/newbot` |
| `TELEGRAM_CHAT_ID` | Telegram'da **@userinfobot** → `/start` |
| `WATERMARK_TEXT` | Grafiğe basılacak ad ve numaranız |

> **Önemli:** Kendi botunuza Telegram'dan en az bir kez `/start` yazın.
> Bot, kendisine hiç yazmamış birine mesaj gönderemez.

---

## Çalıştırma

```bash
python main.py
```

Başka bir depoyu takip etmek için depo adını argüman olarak verin:

```bash
python main.py facebook/react
```

### Üretilen dosyalar

| Dosya | İçerik |
|---|---|
| `output/issue_label_dagilimi.png` | Filigranlı etiket dağılımı grafiği |
| `output/son_rapor.txt` | Telegram'a gönderilen rapor metni |

---

## Teknik Notlar

**Canlı veri garantisi.** Kod hiçbir yerel dosyadan veya elle yazılmış veriden
okuma yapmaz. Her çalıştırmada `requests.get()` ile GitHub'a gidilir; grafiğin
köşesindeki üretim zaman damgası bunu doğrular.

**Pull Request filtresi.** GitHub'ın `/issues` ucu Pull Request'leri de döndürür.
Kod, `pull_request` anahtarı bulunan kayıtları eleyerek yalnızca gerçek
issue'ları işler.

**Çoklu etiket.** Bir issue birden fazla etiket taşıyabildiği için `explode()` ile
her etiket kendi satırına açılır, sonra `groupby()` ile sayılır.

**Yeniden deneme.** Gemini yoğun olduğunda 503, Telegram'a resim yüklenirken
bazen bağlantı kopması yaşanabilir. Her iki yerde de istek birkaç kez tekrarlanır.

**Hata toleransı.** Yapay zekaya veya Telegram'a ulaşılamazsa program çökmez;
uyarı yazıp devam eder ve çıkış kodu 0 ile biter.

---

## Bağlantılar

- **GitHub Repo:** `<REPO_LINKINIZ>`
- **YouTube Anlatım Videosu:** `<VIDEO_LINKINIZ>`

## Ders Bilgileri

- **Ders:** Python ve Yapay Zeka
- **Ders Sorumlusu:** Öğr. Gör. Abdullah ALAGÖZ
- **Senaryo:** B — GitHub Issue & Depo Takipçisi
