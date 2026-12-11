# 🎵 Ses İzi — Sesine Göre Türkçe Şarkı Öneren ve Müziği Görünür Kılan Uygulama

**Ses İzi**, Türkçe şarkıları adına veya türüne göre değil, **sesine** (tempo, frekans, tını)
bakarak karşılaştıran bir müzik öneri sistemidir. Uygulamanın **Hisset** bölümü ise müziği
**işitme engelli ve az duyan kullanıcılar** için renge, harekete, titreşime ve yazıya çevirir.

Veri Madenciliği dersi için **Sude** tarafından hazırlanmıştır.

## ✨ Neler yapabiliyor?

| Sekme | Ne işe yarar? |
|---|---|
| 🎧 **Keşfet** | Bir şarkı seç, dinle, sözlerini oku ve **ses olarak en çok benzeyen** şarkıları kartlarda gör. Radar grafik iki şarkının ses özelliklerini karşılaştırır. |
| 🗺 **Müzik Haritası** | Tüm şarkılar PCA ile 2 boyutlu bir haritada. Birbirine yakın noktalar birbirine benzeyen şarkılar. Türe ya da ses kümesine göre renklendirilebilir. |
| 📊 **Kategoriler** | Türlerin tempo, parlaklık, bas oranı gibi özelliklerini kutu grafiği ve ısı haritasıyla karşılaştırır. |
| 🌈 **Hisset** | İşitme engelliler için görsel müzik kartı (ayrıntılar aşağıda). |

### 🌈 Hisset: müziği görmek ve hissetmek

Duyamayan biri bir şarkıyı nasıl "dinleyebilir"? Bu bölüm sesi başka duyulara çevirir:

- **Bas / Vokal-Orta / Tiz göstergeleri:** Şarkının o anki sesi üç frekans bandına ayrılır.
  Her bant bir renkle ve yüzdeyle gösterilir:
  - 🩷 **Bas** (250 Hz altı): davul, bas gitar. Vücutta en çok hissedilen ses.
  - 💛 **Vokal / Orta** (250–4000 Hz): insan sesi ve melodi.
  - 🩵 **Tiz / Zil** (4000 Hz üstü): ziller, "s" ve "ş" sesleri.
- **Parlayan dalgalar:** Her bant bir dalga. Ses güçlendikçe dalga büyür.
- **Ritim:** Her vuruşta ekran parlar, **Android telefonda Chrome ile açılırsa telefon titrer**.
- **Ruh hali etiketi:** Şarkının enerjisine, temposuna ve parlaklığına bakarak basit kurallarla
  "Enerjik & Coşkulu", "Hüzünlü & Derin" gibi bir etiket verilir. O an hangi sesin öne çıktığı da yazılır.
- **Zamanlı şarkı sözleri:** O an söylenen satır büyük yazılır, rengi o an öne çıkan sesin rengidir.

## 🔬 Yöntem

1. **Veri seti:** Bu proje için hazırlanan `veri/sarkilar.json` (5500 şarkı, 12 kategori)
   ve `veri/sanatcilar.json` (796 sanatçı).
2. **Temizlik:** Boşluk temizleme, tekrar eden kayıtları atma, şüpheli sanatçı adlarını işaretleme.
3. **Ses verisi:** Deezer'ın herkese açık 30 saniyelik önizlemeleri indirilir.
4. **Özellik çıkarma (librosa):** Her önizlemeden 33 özellik çıkarılır: tempo, RMS enerji, spektral merkez
   (parlaklık), bant genişliği, rolloff, sıfır geçiş oranı, bas oranı, dinamik, 13 MFCC ve 12 chroma.
5. **Ölçekleme:** StandardScaler ile her özellik aynı ölçeğe getirilir.
6. **Öneri:** İçerik tabanlı, kosinüs benzerliği en yüksek şarkılar önerilir.
7. **Kümeleme:** K-Means. Küme sayısı (3–10) silhouette skoruna göre seçilir.
   Kümelerin türlerle örtüşmesi Adjusted Rand Index ile ölçülür.
8. **Görselleştirme:** PCA ile 2 boyut, Plotly grafikleri, Streamlit arayüzü.

**Neden librosa?** Ücretsiz ve açık kaynak bir Python kütüphanesi. Müzik bilgi erişimi (MIR) alanında
yaygın olarak kullanılıyor. İnternet ya da API anahtarı gerektirmeden bilgisayarda çalışıyor ve
ihtiyacımız olan bütün özellikleri (MFCC, chroma, spektral özellikler, tempo ve vuruş tespiti) tek
pakette sunuyor.

## 📁 Dosyalar

| Dosya | Ne yapar? |
|---|---|
| `veri/sanatcilar.json`, `veri/sarkilar.json` | Projenin veri seti |
| `ayarlar.py` | Klasör yolları ve özellik listesi (ortak ayarlar) |
| `1_temizle.py` | Veriyi temizler → `veri/sarkilar_temiz.csv` |
| `2_onizleme_indir.py` | Deezer'dan 30 sn önizlemeleri indirir → `onizlemeler/` |
| `3_ozellik_cikar.py` | librosa ile ses özelliklerini çıkarır → `veri/ozellikler.csv` |
| `4_analiz.py` | PCA + K-Means kümeleme → `veri/analiz.csv` |
| `app.py` | Streamlit arayüzü |
| `sozler.py` | Şarkı sözlerini LRCLIB'den getirir |
| `hisset.html` | Hisset sekmesindeki görsel müzik kartı (HTML + JavaScript) |

## 🚀 Kurulum ve çalıştırma (Windows, VS Code)

```powershell
# 1) Sanal ortam oluştur ve aktif et
py -3.13 -m venv .venv
.venv\Scripts\activate

# 2) Kütüphaneleri kur
pip install -r requirements.txt

# 3) Veriyi hazırla (2. ve 3. adım 15-30 dk sürebilir, yarıda kesilirse kaldığı yerden devam eder)
python 1_temizle.py
python 2_onizleme_indir.py
python 3_ozellik_cikar.py
python 4_analiz.py

# 4) Uygulamayı aç (tarayıcıda http://localhost:8501 açılır)
python -m streamlit run app.py
```

> `activate` "running scripts is disabled" hatası verirse bir kez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` çalıştırıp tekrar dene.

📱 **Telefondan açmak (titreşim için):** Bilgisayar ve telefon aynı Wi-Fi'deyken terminalde yazan
**Network URL** adresini Android telefonda Chrome ile aç.

## ⚖ Telif hakkı notu

- Şarkıların ses dosyaları (Deezer önizlemeleri) bu depoya **konmamıştır**. Herkes kendi bilgisayarında
  `2_onizleme_indir.py` ile indirir.
- Şarkı sözleri uygulama açıkken [LRCLIB](https://lrclib.net)'den canlı çekilir, **hiçbir yere kaydedilmez**.
- Şarkıların ve sözlerin tüm hakları sahiplerine aittir. Bu proje eğitim amaçlıdır.

## 👩‍💻 Hazırlayan

**Sude** · Veri Madenciliği dersi projesi

## 🛠 Kullanılan teknolojiler

Python · librosa · pandas · NumPy · scikit-learn · Plotly · Streamlit · HTML/JavaScript (Canvas, Vibration API)
