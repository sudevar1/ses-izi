# sozler.py
# Şarkı sözlerini LRCLIB'den (https://lrclib.net) getiren küçük yardımcı modül.
#
# LRCLIB ücretsiz, anahtar (API key) istemeyen bir şarkı sözü servisidir.
# İki tür söz verebilir:
#   - syncedLyrics : zamanlı söz (LRC formatı), ör. "[00:12.34] Bir satır"
#   - plainLyrics  : düz söz (zaman bilgisi yok)
#
# Telif hakkı nedeniyle sözleri projeye KAYDETMİYORUZ; uygulama açıkken
# internetten çekip sadece ekranda gösteriyoruz.

import re
import requests

LRCLIB = "https://lrclib.net/api"
# LRCLIB, kim olduğumuzu belirten bir User-Agent göndermemizi rica ediyor
BASLIK = {"User-Agent": "SesIzi/1.0 (ogrenci veri madenciligi projesi)"}


def lrc_coz(metin):
    """LRC metnini [(saniye, satir), ...] listesine çevirir.

    Örnek satır: "[01:02.50] Merhaba"  ->  (62.5, "Merhaba")
    """
    satirlar = []
    for satir in metin.splitlines():
        # Bir satırda birden fazla zaman olabilir: [00:10.00][00:40.00] Nakarat
        zamanlar = re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]", satir)
        yazi = re.sub(r"\[[^\]]*\]", "", satir).strip()
        for dakika, saniye in zamanlar:
            satirlar.append((int(dakika) * 60 + float(saniye), yazi))
    return sorted(satirlar)


def soz_getir(sanatci, sarki, album="", sure=None):
    """Şarkının sözlerini döndürür.

    Dönen sözlük:
      {"senkron": [(saniye, satir), ...] veya None,
       "duz": "düz söz metni" veya None,
       "hata": None veya hata mesajı}
    """
    sonuc = {"senkron": None, "duz": None, "hata": None}
    try:
        # 1) Önce tam eşleşme dene (sanatçı + şarkı + albüm + süre)
        parametre = {"artist_name": sanatci, "track_name": sarki}
        if album:
            parametre["album_name"] = album
        if sure:
            parametre["duration"] = int(sure)
        cevap = requests.get(f"{LRCLIB}/get", params=parametre, headers=BASLIK, timeout=10)
        kayit = cevap.json() if cevap.status_code == 200 else None

        # 2) Bulamazsa arama yap ve zamanlı sözü olan ilk sonucu al
        if not kayit:
            cevap = requests.get(f"{LRCLIB}/search",
                                 params={"artist_name": sanatci, "track_name": sarki},
                                 headers=BASLIK, timeout=10)
            bulunanlar = cevap.json() if cevap.status_code == 200 else []
            bulunanlar = sorted(bulunanlar, key=lambda k: not k.get("syncedLyrics"))
            kayit = bulunanlar[0] if bulunanlar else None
    except (requests.RequestException, ValueError) as hata:
        sonuc["hata"] = f"Söz servisine bağlanılamadı ({type(hata).__name__})"
        return sonuc

    if not kayit:
        sonuc["hata"] = "Bu şarkının sözü bulunamadı."
        return sonuc
    if kayit.get("instrumental"):
        sonuc["hata"] = "Bu parça enstrümantal (sözsüz)."
        return sonuc

    if kayit.get("syncedLyrics"):
        sonuc["senkron"] = lrc_coz(kayit["syncedLyrics"])
    sonuc["duz"] = kayit.get("plainLyrics") or None
    if not sonuc["duz"] and sonuc["senkron"]:
        sonuc["duz"] = "\n".join(s for _, s in sonuc["senkron"])
    return sonuc


# Bu dosyayı tek başına çalıştırınca küçük bir deneme yapar:
#   python sozler.py
if __name__ == "__main__":
    s = soz_getir("Manga", "Dünyanın Sonuna Doğmuşum")
    print("Hata:", s["hata"])
    print("Zamanlı satır sayısı:", len(s["senkron"] or []))
    print((s["duz"] or "")[:200])
