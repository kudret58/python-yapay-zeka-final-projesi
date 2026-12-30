"""
data_fetcher.py  --  1. ADIM: CANLI VERI CEKME
-----------------------------------------------
GitHub'in acik API'sine baglanip hedef deponun son issue'larini ceker.

ONEMLI: Burada hicbir hazir dosya veya elle yazilmis veri kullanilmaz.
Veriler her calistirmada internetten canli olarak alinir.
"""

import requests

from src import config


def fetch_issues(repo=None, count=None):
    """
    GitHub'dan issue listesini ceker.

    Basarili olursa issue listesi dondurur.
    Hata olursa ekrana mesaj yazar ve None dondurur.
    """
    # Parametre verilmemisse ayar dosyasindaki degerleri kullan
    if repo is None:
        repo = config.TARGET_REPO
    if count is None:
        count = config.ISSUE_COUNT

    url = "https://api.github.com/repos/" + repo + "/issues"

    # GitHub'in bizden istedigi basliklar
    headers = {"Accept": "application/vnd.github+json"}

    # Token varsa ekle (istek limitimiz artar). Yoksa da calisir.
    if config.GITHUB_TOKEN != "":
        headers["Authorization"] = "Bearer " + config.GITHUB_TOKEN
        print("  Token bulundu, kimlikli istek gonderiliyor.")
    else:
        print("  Token yok, anonim istek gonderiliyor.")

    # GitHub, issue listesine Pull Request'leri de karistirir.
    # Bu yuzden istedigimizden fazla cekip sonra onlari eleyecegiz.
    params = {
        "state": "all",        # hem acik hem kapali
        "sort": "created",     # olusturulma tarihine gore
        "direction": "desc",   # en yeniden eskiye
        "per_page": 100,
    }

    print("  Baglaniliyor:", url)

    try:
        cevap = requests.get(url, headers=headers, params=params, timeout=20)
    except requests.exceptions.RequestException as hata:
        print("  HATA: GitHub'a baglanilamadi ->", hata)
        return None

    if cevap.status_code == 404:
        print("  HATA: '" + repo + "' adinda bir depo bulunamadi.")
        return None

    if cevap.status_code != 200:
        print("  HATA: GitHub", cevap.status_code, "kodu dondurdu.")
        return None

    tum_kayitlar = cevap.json()

    # Pull Request'leri ele.
    # Bir kaydin icinde "pull_request" anahtari varsa o bir PR'dir, issue degil.
    issue_listesi = []
    for kayit in tum_kayitlar:
        if "pull_request" not in kayit:
            issue_listesi.append(kayit)

    # Istedigimiz sayiya kirp
    issue_listesi = issue_listesi[:count]

    if len(issue_listesi) == 0:
        print("  HATA: Hic issue bulunamadi.")
        return None

    print("  Toplam", len(tum_kayitlar), "kayit geldi.")
    print("  Bunlarin", len(issue_listesi), "tanesi gercek issue.")

    return issue_listesi
