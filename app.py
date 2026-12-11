# app.py
# Streamlit arayüzü:  streamlit run app.py
#
# Sekmeler:
#   🎧 Keşfet         : bir şarkı seç, ses olarak en benzer şarkıları gör
#   🗺️ Müzik Haritası : tüm şarkılar 2 boyutlu haritada (PCA)
#   📊 Kategoriler    : türlerin ses özelliklerini karşılaştır
#   🌈 Hisset         : işitme engelliler için görsel müzik kartı (bas/vokal/tiz,
#                       ruh hali, vuruşta parlama + titreşim, zamanlı sözler)

import base64
import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity

from ayarlar import PROJE, ANALIZ_CSV, ONIZLEME, OZELLIKLER, OZELLIK_ADLARI, NOTALAR
from sozler import soz_getir

# ------------------------------------------------------------------------
# Sayfa ayarları ve görünüm (CSS)
# ------------------------------------------------------------------------
st.set_page_config(page_title="Ses İzi · Türkçe Müzik Önerici", page_icon="🎵", layout="wide")

st.markdown("""
<style>
/* Arka plan: koyu mor-lacivert geçiş */
.stApp { background: linear-gradient(160deg, #0f0c29 0%, #1d1747 50%, #24243e 100%); color: #eee; }
h1, h2, h3 { color: #fff !important; }
/* Başlık kutusu */
.baslik { padding: 1.4rem 1.8rem; border-radius: 18px; margin-bottom: 1rem;
          background: linear-gradient(90deg, #ff6a88 0%, #a26bfa 50%, #4facfe 100%); }
.baslik h1 { margin: 0; font-size: 2.2rem; }
.baslik p  { margin: .2rem 0 0; font-size: 1.05rem; opacity: .95; }
/* Şarkı kartı */
.kart { background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12);
        border-radius: 16px; padding: .7rem; text-align: center; height: 100%; }
.kart img { width: 100%; border-radius: 12px; }
.kart .ad { font-weight: 700; margin-top: .4rem; font-size: .95rem; }
.kart .sanatci { opacity: .75; font-size: .85rem; }
.rozet { display: inline-block; padding: 2px 10px; border-radius: 99px; font-size: .72rem;
         background: rgba(162,107,250,.35); margin-top: .3rem; }
.yuzde { font-size: 1.3rem; font-weight: 800; color: #7ee8fa; }
/* Metrik kutuları */
[data-testid="stMetric"] { background: rgba(255,255,255,.06); border-radius: 14px; padding: .6rem .9rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="baslik">
  <h1>🎵 Ses İzi</h1>
  <p>Türkçe şarkıları sadece <b>seslerine</b> (tempo, frekans, tını) bakarak eşleştiren öneri sistemi</p>
</div>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------------
# Veriyi yükle. @st.cache_data: dosya bir kez okunur, sonra hafızadan gelir.
# ------------------------------------------------------------------------
@st.cache_data
def veri_yukle():
    veri = pd.read_csv(ANALIZ_CSV)
    veri["etiket"] = veri["sarki"] + " — " + veri["sanatci"]
    # Dominant nota: 12 chroma değerinden en büyüğü
    chroma = veri[[f"chroma_{i}" for i in range(1, 13)]].values
    veri["nota"] = [NOTALAR[i] for i in chroma.argmax(axis=1)]
    return veri


@st.cache_data
def benzerlik_matrisi(veri):
    """Her şarkı çifti için kosinüs benzerliği (-1 ile 1 arası)."""
    X = StandardScaler().fit_transform(veri[OZELLIKLER])
    return cosine_similarity(X)


@st.cache_data(ttl=3600, show_spinner="Sözler getiriliyor...")
def sozleri_al(sanatci, sarki, album, sure):
    """LRCLIB'den sözleri getirir. Aynı şarkı için bir saat boyunca hafızada tutulur."""
    return soz_getir(sanatci, sarki, album, sure)


if not ANALIZ_CSV.exists():
    st.error("veri/analiz.csv bulunamadı. Önce 1, 2, 3 ve 4 numaralı scriptleri sırayla çalıştır.")
    st.stop()

veri = veri_yukle()
benzerlik = benzerlik_matrisi(veri)


def mp3_yolu(deezer_id):
    return ONIZLEME / f"{deezer_id}.mp3"


# ------------------------------------------------------------------------
# Kenar çubuğu (sidebar): filtreler
# ------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Ayarlar")
    kategoriler = sorted(veri["kategori"].unique())
    secili_kat = st.multiselect("Şarkı listesi için kategori", kategoriler, placeholder="Hepsi")
    oneri_sayisi = st.slider("Kaç öneri gösterilsin?", 3, 15, 6)
    ayni_tur = st.toggle("Sadece aynı kategoriden öner", value=False)
    farkli_sanatci = st.toggle("Aynı sanatçıyı önerme", value=True)
    st.divider()
    st.caption(f"📀 {len(veri)} şarkı · {veri['sanatci'].nunique()} sanatçı · "
               f"{veri['kume'].nunique()} ses kümesi")

liste = veri[veri["kategori"].isin(secili_kat)] if secili_kat else veri
secim = st.selectbox("🔎 Bir şarkı seç (yazarak arayabilirsin)", liste["etiket"].sort_values())
sira = veri.index[veri["etiket"] == secim][0]       # seçilen şarkının satır numarası
sarki = veri.loc[sira]


def oneriler_bul(sira, n):
    """Seçilen şarkıya en benzer n şarkıyı döndürür."""
    tablo = veri.copy()
    tablo["benzerlik"] = benzerlik[sira]
    tablo = tablo.drop(index=sira)                    # kendisini önerme
    if ayni_tur:
        tablo = tablo[tablo["kategori"] == veri.loc[sira, "kategori"]]
    if farkli_sanatci:
        tablo = tablo[tablo["artist_id"] != veri.loc[sira, "artist_id"]]
    return tablo.sort_values("benzerlik", ascending=False).head(n)


oneriler = oneriler_bul(sira, oneri_sayisi)

sekme1, sekme2, sekme3, sekme4 = st.tabs(
    ["🎧 Keşfet", "🗺️ Müzik Haritası", "📊 Kategoriler", "🌈 Hisset (işitme engelli modu)"])

# ========================================================================
# SEKME 1: Keşfet
# ========================================================================
with sekme1:
    sol, sag = st.columns([1, 2])
    with sol:
        st.image(sarki["kapak"], width="stretch")
        if mp3_yolu(sarki["deezer_id"]).exists():
            st.audio(str(mp3_yolu(sarki["deezer_id"])))
        st.link_button("Deezer'da dinle ↗", sarki["deezer_link"], width="stretch")
        # Şarkı sözleri (LRCLIB'den canlı çekilir, bir saat hafızada tutulur)
        st.markdown("#### 📝 Şarkı sözleri")
        soz = sozleri_al(sarki["sanatci"], sarki["sarki"], sarki["album"], sarki["sure_sn"])
        if soz["duz"]:
            with st.container(height=360):          # kaydırılabilir kutu
                st.text(soz["duz"])
        else:
            st.caption(soz["hata"] or "Söz bulunamadı.")

    with sag:
        st.subheader(sarki["sarki"])
        st.markdown(f"**{sarki['sanatci']}** · {sarki['album']} · "
                    f"<span class='rozet'>{sarki['kategori']}</span>", unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tempo (BPM)", f"{sarki['tempo']:.0f}")
        m2.metric("Parlaklık (Hz)", f"{sarki['parlaklik']:.0f}")
        m3.metric("Bas oranı", f"%{100 * sarki['bas_orani']:.0f}")
        m4.metric("Baskın nota", sarki["nota"])

        # Radar grafik: seçilen şarkı vs en benzer şarkı.
        # Değerleri 0-100 arası yüzdelik sıraya çeviriyoruz ki aynı ölçekte olsun.
        ana = list(OZELLIK_ADLARI.keys())
        yuzdelik = veri[ana].rank(pct=True) * 100
        isimler = [OZELLIK_ADLARI[o].split(" (")[0] for o in ana]
        radar = go.Figure()
        radar.add_trace(go.Scatterpolar(r=yuzdelik.loc[sira], theta=isimler, fill="toself",
                                        name=sarki["sarki"], line_color="#ff6a88"))
        if len(oneriler):
            ilk = oneriler.index[0]
            radar.add_trace(go.Scatterpolar(r=yuzdelik.loc[ilk], theta=isimler, fill="toself",
                                            name=veri.loc[ilk, "sarki"], line_color="#4facfe",
                                            opacity=.6))
        radar.update_layout(polar=dict(radialaxis=dict(range=[0, 100], showticklabels=False),
                                       bgcolor="rgba(0,0,0,0)"),
                            paper_bgcolor="rgba(0,0,0,0)", font_color="#eee", height=330,
                            margin=dict(l=40, r=40, t=30, b=20),
                            legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(radar, width="stretch")

    st.markdown("### 💜 Bunu sevdiysen bunları da dinle")
    if oneriler.empty:
        st.info("Bu filtrelerle öneri bulunamadı.")
    # Kartları 3'lü satırlar halinde diz
    for bas in range(0, len(oneriler), 3):
        kolonlar = st.columns(3)
        for kolon, (_, o) in zip(kolonlar, oneriler.iloc[bas:bas + 3].iterrows()):
            with kolon:
                st.markdown(f"""
                <div class="kart">
                  <img src="{o['kapak']}">
                  <div class="ad">{o['sarki']}</div>
                  <div class="sanatci">{o['sanatci']}</div>
                  <div class="rozet">{o['kategori']}</div>
                  <div class="yuzde">%{100 * (o['benzerlik'] + 1) / 2:.0f} benzer</div>
                </div>""", unsafe_allow_html=True)
                if mp3_yolu(o["deezer_id"]).exists():
                    st.audio(str(mp3_yolu(o["deezer_id"])))

    st.caption("Benzerlik: 33 ses özelliği standartlaştırılıp kosinüs benzerliği ile hesaplandı "
               "(-1..1 aralığı %0..%100'e çevrildi).")

# ========================================================================
# SEKME 2: Müzik Haritası
# ========================================================================
with sekme2:
    renk = st.radio("Renklendir", ["kategori", "kume"], horizontal=True,
                    format_func=lambda x: "Kategori" if x == "kategori" else "Ses kümesi (K-Means)")
    harita = veri.copy()
    harita["kume"] = "Küme " + harita["kume"].astype(str)
    sekil = px.scatter(harita, x="pca_x", y="pca_y", color=renk, hover_name="sarki",
                       hover_data={"sanatci": True, "kategori": True, "tempo": ":.0f",
                                   "pca_x": False, "pca_y": False},
                       opacity=.75, height=620, color_discrete_sequence=px.colors.qualitative.Bold)
    # Seçilen şarkıyı yıldızla göster
    sekil.add_trace(go.Scatter(x=[sarki["pca_x"]], y=[sarki["pca_y"]], mode="markers+text",
                               marker=dict(symbol="star", size=22, color="white",
                                           line=dict(color="black", width=1)),
                               text=[sarki["sarki"]], textposition="top center",
                               name="Seçilen şarkı"))
    sekil.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.03)",
                        font_color="#eee", xaxis_title="PCA 1", yaxis_title="PCA 2")
    st.plotly_chart(sekil, width="stretch")
    st.caption("Her nokta bir şarkı. Birbirine yakın noktalar ses olarak benzer. "
               "33 özellik PCA ile 2 boyuta indirildi.")

    st.markdown("#### Kümeler hangi türlerden oluşuyor?")
    capraz = pd.crosstab(harita["kume"], harita["kategori"], normalize="index") * 100
    isi = px.imshow(capraz.round(0), text_auto=True, aspect="auto",
                    color_continuous_scale="Purp", labels=dict(color="%"))
    isi.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#eee", height=450)
    st.plotly_chart(isi, width="stretch")

# ========================================================================
# SEKME 3: Kategoriler
# ========================================================================
with sekme3:
    oz = st.selectbox("Özellik seç", list(OZELLIK_ADLARI.keys()), format_func=OZELLIK_ADLARI.get)
    sirali = veri.groupby("kategori")[oz].median().sort_values().index   # medyana göre sırala
    kutu = px.box(veri, x="kategori", y=oz, color="kategori", points=False,
                  category_orders={"kategori": list(sirali)},
                  color_discrete_sequence=px.colors.qualitative.Bold, height=480)
    kutu.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)",
                       plot_bgcolor="rgba(255,255,255,.03)", font_color="#eee",
                       xaxis_title="", yaxis_title=OZELLIK_ADLARI[oz])
    st.plotly_chart(kutu, width="stretch")

    st.markdown("#### Türlerin ses parmak izi")
    st.caption("Her hücre: o türün ortalamasının genel ortalamadan kaç standart sapma uzak olduğu "
               "(kırmızı = yüksek, mavi = düşük).")
    ana = list(OZELLIK_ADLARI.keys())
    z = (veri[ana] - veri[ana].mean()) / veri[ana].std()       # z-skoru
    z["kategori"] = veri["kategori"]
    ortalama = z.groupby("kategori").mean().rename(columns=lambda c: OZELLIK_ADLARI[c].split(" (")[0])
    isi2 = px.imshow(ortalama.round(2), text_auto=True, aspect="auto",
                     color_continuous_scale="RdBu_r", zmin=-1.5, zmax=1.5)
    isi2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#eee", height=500)
    st.plotly_chart(isi2, width="stretch")

# ========================================================================
# SEKME 4: Hisset (işitme engelliler için görsel müzik kartı)
# ========================================================================
@st.cache_data
def hisset_verisi(dosya):
    """Önizlemenin her ~0.05 saniyesi için bas / orta / tiz / enerji (0-1) ve vuruş anları."""
    import librosa                       # sadece bu sekmede lazım, burada import ediyoruz
    y, sr = librosa.load(dosya, sr=22050, duration=30)
    hop = 1024                            # 1024 örnek ≈ 0.046 saniye

    # Spektrum: hangi anda hangi frekansta ne kadar ses var
    S = np.abs(librosa.stft(y, hop_length=hop)) ** 2
    hz = librosa.fft_frequencies(sr=sr)

    def bant(alt, ust):
        """Bir frekans aralığının zaman içindeki gücü, 0-1 arasına ölçeklenmiş."""
        guc = np.sqrt(S[(hz >= alt) & (hz < ust)].sum(axis=0))
        return np.round(guc / (guc.max() + 1e-9), 3).tolist()

    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    _, vuruslar = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
    return {
        "adim": hop / sr,
        "bas": bant(0, 250),              # bas: davul, bas gitar
        "orta": bant(250, 4000),          # vokal / orta: insan sesi, melodi
        "tiz": bant(4000, 20000),         # tiz: ziller, "s" sesleri
        "enerji": np.round(rms / (rms.max() + 1e-9), 3).tolist(),
        "vurus": np.round(librosa.frames_to_time(vuruslar, sr=sr, hop_length=hop), 3).tolist(),
    }


def ruh_hali(sira):
    """Şarkının ruh halini basit kurallarla tahmin eder.
    Enerji, parlaklık ve bas oranı için şarkının tüm şarkılar arasındaki sırasına (yüzdelik) bakıyoruz."""
    sirali = veri[["enerji", "parlaklik", "bas_orani"]].rank(pct=True).loc[sira]
    tempo = veri.loc[sira, "tempo"]
    if sirali["enerji"] > 0.6 and tempo >= 115:
        return "🔥 Enerjik & Coşkulu"
    if sirali["enerji"] < 0.4 and tempo < 100:
        return "🌊 Hüzünlü & Derin"
    if sirali["bas_orani"] > 0.6:
        return "🥁 Güçlü & Ritmik"
    if sirali["parlaklik"] > 0.6:
        return "✨ Parlak & Neşeli"
    return "🍃 Sakin & Akıcı"


with sekme4:
    st.caption("Müziği görerek ve hissederek deneyimle: renkler sesin kalınlığını, dalgalar gücünü, "
               "parlamalar ritmi gösterir. 📳 Android + Chrome'da her vuruşta telefon titrer.")
    dosya = mp3_yolu(sarki["deezer_id"])
    if not dosya.exists():
        st.warning("Bu şarkının önizlemesi indirilmemiş. Başka bir şarkı seç.")
    else:
        bilgi = hisset_verisi(str(dosya))
        soz = sozleri_al(sarki["sanatci"], sarki["sarki"], sarki["album"], sarki["sure_sn"])
        ses64 = base64.b64encode(dosya.read_bytes()).decode()

        # hisset.html şablonunu oku, yer tutucuları doldur.
        # ("</" -> "<\/" değişimi: söz içinde "</script>" geçerse sayfa bozulmasın diye)
        sablon = (PROJE / "hisset.html").read_text(encoding="utf-8")
        html = (sablon.replace("__SES__", ses64)
                      .replace("__VERI__", json.dumps(bilgi))
                      .replace("__TEMPO__", f"{sarki['tempo']:.0f}")
                      .replace("__RUH__", ruh_hali(sira))
                      .replace("__SOZ__", json.dumps(soz["senkron"]).replace("</", "<\\/")))
        st.iframe(html, height=570 if soz["senkron"] else 490)

        if not soz["senkron"]:
            st.caption(f"📝 {soz['hata'] or 'Bu şarkının zamanlı sözü yok, sözler Keşfet sekmesinde.'}")
