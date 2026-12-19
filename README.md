# Ses İzi

Ses İzi, Türkçe şarkıları sesine göre karşılaştıran bir öneri uygulaması. Şarkının adına ya da türüne bakmıyor; temposuna, frekanslarına ve tınısına bakıp ona en çok benzeyen şarkıları buluyor. Uygulamanın Hisset bölümü ise müziği işitme engelli ve az duyan kullanıcılar için renge, harekete, titreşime ve yazıya çeviriyor.

Veri Madenciliği dersi için dört kişilik bir ekip olarak hazırladık.

## Uygulamada neler var

Uygulama dört sekmeden oluşuyor.

**Keşfet:** Bir şarkı seçiyorsunuz, dinleyip sözlerini okuyabiliyorsunuz. Altta sesi en çok benzeyen şarkılar listeleniyor. Radar grafikle iki şarkının ses özelliklerini yan yana görebiliyorsunuz.

![Keşfet sekmesi](ekran_goruntuleri/kesfet.png)

**Müzik Haritası:** Bütün şarkılar PCA ile iki boyutlu bir haritaya yerleştirildi. Birbirine yakın noktalar, sesi birbirine benzeyen şarkılar. Harita türe ya da ses kümesine göre renklendirilebiliyor.

![Müzik Haritası](ekran_goruntuleri/harita.png)

**Kategoriler:** Türleri tempo, parlaklık, bas oranı gibi özelliklere göre kutu grafiği ve ısı haritasıyla karşılaştırıyor.

![Kategoriler](ekran_goruntuleri/kategoriler.png)

**Hisset:** Bu bölüm "duyamayan biri bir şarkıyı nasıl dinleyebilir?" sorusundan çıktı. Şarkının o anki sesi üç banda ayrılıyor: bas (250 Hz altı), vokal/orta (250-4000 Hz) ve tiz (4000 Hz üstü). Her bant kendi renginde bir dalga olarak gösteriliyor ve ses güçlendikçe dalga büyüyor. Her vuruşta ekran parlıyor, Android telefonda Chrome ile açılırsa telefon da titriyor. Ekranda ayrıca şarkının ruh hali ("Enerjik & Coşkulu", "Hüzünlü & Derin" gibi) ve o an söylenen satır yazıyor.

![Hisset](ekran_goruntuleri/hisset.png)

## Nasıl çalışıyor

Veri setimizde 12 kategoride 5500 şarkı ve 796 sanatçı var. Veriyi temizledikten sonra Deezer'ın herkese açık 30 saniyelik önizlemelerini indirdik ve librosa ile her birinden 33 ses özelliği çıkardık: tempo, enerji, spektral özellikler, bas oranı, 13 MFCC ve 12 chroma gibi. Özellikleri StandardScaler ile aynı ölçeğe getirdik.

Öneriler kosinüs benzerliğine göre yapılıyor. Kümeleme için K-Means kullandık; küme sayısını silhouette skoruyla seçtik, kümelerin türlerle ne kadar örtüştüğüne de Adjusted Rand Index ile baktık. Görselleştirme tarafında PCA, Plotly ve Streamlit var.

librosa'yı ücretsiz olduğu, internet ya da API anahtarı istemediği ve ihtiyacımız olan bütün özellikleri tek pakette sunduğu için seçtik.

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `veri/sarkilar.json`, `veri/sanatcilar.json` | Veri seti |
| `ayarlar.py` | Klasör yolları ve özellik listesi |
| `1_temizle.py` | Veriyi temizler |
| `2_onizleme_indir.py` | Deezer önizlemelerini indirir |
| `3_ozellik_cikar.py` | librosa ile ses özelliklerini çıkarır |
| `4_analiz.py` | PCA ve K-Means |
| `app.py` | Streamlit arayüzü |
| `sozler.py` | Şarkı sözlerini LRCLIB'den getirir |
| `hisset.html` | Hisset sekmesindeki görsel müzik kartı |

## Kurulum

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python 1_temizle.py
python 2_onizleme_indir.py
python 3_ozellik_cikar.py
python 4_analiz.py

python -m streamlit run app.py
```

2. ve 3. adımlar 15-30 dakika sürebiliyor, yarıda kesilirse kaldığı yerden devam ediyor. `activate` "running scripts is disabled" hatası verirse bir kez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` çalıştırmak yeterli.

Titreşimi denemek için bilgisayar ve telefon aynı Wi-Fi'deyken terminalde çıkan Network URL adresini Android telefonda Chrome ile açabilirsiniz.

## Telif hakkı

Şarkıların ses dosyaları bu depoda yok, herkes kendi bilgisayarına `2_onizleme_indir.py` ile indiriyor. Şarkı sözleri uygulama açıkken LRCLIB'den çekiliyor ve hiçbir yere kaydedilmiyor. Şarkıların ve sözlerin tüm hakları sahiplerine ait, proje yalnızca eğitim amaçlı.

## Ekip

- **Sudenaz Var** -
- **Asya İrem  Karademir** -
- **Defne Gülce Taşdemir** -
- **İrem Erguvan** -

## Kullanılan teknolojiler

Python, librosa, pandas, NumPy, scikit-learn, Plotly, Streamlit, HTML/JavaScript
