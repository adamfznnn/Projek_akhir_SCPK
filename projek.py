import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Pemilihan Rumah Sakit Terbaik",
    layout="wide",
    page_icon="🏥"
)

# Load data
@st.cache_data
def load_data():
    return pd.read_csv("datars.csv")

rs_data = load_data()

# Kriteria dan tipe
kriteria = ['Jumlah Fasilitas Medis', 'Biaya Perawatan (Rp)', 
            'Rating Pasien', 'Jarak (km)', 'Waktu Tunggu (menit)']
jenis_kriteria = ['benefit', 'cost', 'benefit', 'cost', 'cost']

# Fungsi SAW
def saw(data, bobot, tipe):
    norm = data.copy()
    for i in range(len(tipe)):
        if tipe[i] == 'benefit':
            norm.iloc[:, i] = data.iloc[:, i] / data.iloc[:, i].max()
        else:
            norm.iloc[:, i] = data.iloc[:, i].min() / data.iloc[:, i]
    skor = norm.values @ (bobot / sum(bobot))
    return norm, skor

# Sidebar Navigasi
menu = st.sidebar.radio("Navigasi", [
    "📘 Deskripsi", 
    "🎯 Input Bobot", 
    "📊 Tabel Normalisasi", 
    "🫮 Bobot Normalisasi", 
    "🌟 Hasil dan Ranking", 
    "📈 Visualisasi"
])

if menu == "📘 Deskripsi":
    st.markdown("""
    <style>
    .big-title {
        font-size: 36px;
        font-weight: bold;
        color: #2C3E50;
    }
    .sub-text {
        font-size: 18px;
        color: #34495E;
    }
    </style>
    <div class='big-title'>🏥 Sistem Pendukung Keputusan Pemilihan Rumah Sakit Terbaik</div>
    <div class='sub-text'>
    Aplikasi ini membantu memilih <strong>rumah sakit terbaik</strong> berdasarkan beberapa kriteria menggunakan metode <strong>Simple Additive Weighting (SAW)</strong>.
    </div>
    """, unsafe_allow_html=True)

    with st.expander("ℹ️ Penjelasan Studi Kasus"):
        st.markdown("""
        **Kriteria Penilaian:**
        - ✅ **Jumlah Fasilitas Medis** *(semakin banyak, semakin baik)*
        - 💸 **Biaya Perawatan (Rp)** *(semakin murah, semakin baik)*
        - 🌟 **Rating Pasien** *(semakin tinggi, semakin baik)*
        - 📍 **Jarak (km)** *(semakin dekat, semakin baik)*
        - ⏱️ **Waktu Tunggu (menit)** *(semakin singkat, semakin baik)*

        **Metode SAW** menghitung skor total dari rumah sakit berdasarkan nilai normalisasi dan bobot kriteria.
        """)

if menu == "🎯 Input Bobot":
    st.subheader("🎯 Prioritaskan Kriteria Penilaian")
    st.caption("Geser untuk menentukan tingkat kepentingan masing-masing kriteria.")

    cols = st.columns(len(kriteria))
    bobots = []
    for i, k in enumerate(kriteria):
        with cols[i]:
            b = st.slider(f'{k}', 1, 10, 5, help="Semakin tinggi bobot, semakin penting kriterianya.")
            bobots.append(b)
    st.session_state['bobot_np'] = np.array(bobots, dtype=float)

    st.markdown("### Hasil Normalisasi Bobot")
    bobot_array = st.session_state['bobot_np']
    bobot_df = pd.DataFrame({
        "Kriteria": kriteria,
        "Bobot": bobot_array,
        "Bobot Normalisasi": bobot_array / sum(bobot_array)
    })
    st.dataframe(bobot_df.style
        .format({"Bobot": "{:.3f}", "Bobot Normalisasi": "{:.3f}"})
        .set_table_styles([
            {'selector': 'thead th', 'props': [('background-color', '#2ECC71'), ('color', 'white')]},
            {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#eafaf1')]}
        ]))

if 'bobot_np' not in st.session_state:
    st.session_state['bobot_np'] = np.array([5] * len(kriteria), dtype=float)

bobot_np = st.session_state['bobot_np']
data_kriteria = rs_data[kriteria]
norm_df, skor = saw(data_kriteria, bobot_np, jenis_kriteria)
rs_data['Skor Akhir'] = skor
rs_data['Ranking'] = rs_data['Skor Akhir'].rank(ascending=False).astype(int)
rs_data_sorted = rs_data.sort_values(by='Skor Akhir', ascending=False)
rs_data_sorted['🏆'] = rs_data_sorted['Ranking'].apply(lambda x: '🥇' if x == 1 else '🥈' if x == 2 else '🥉' if x == 3 else '')

if menu == "📊 Tabel Normalisasi":
    st.subheader("📊 Tabel Normalisasi")
    st.dataframe(norm_df.style.format("{:.3f}").set_table_styles([
        {'selector': 'thead th', 'props': [('background-color', '#3498DB'), ('color', 'white')]},
        {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f2f2f2')]}
    ]))

if menu == "🫮 Bobot Normalisasi":
    st.subheader("🫮 Bobot Ter-normalisasi")
    bobot_df = pd.DataFrame({"Kriteria": kriteria, "Bobot": bobot_np, "Bobot Normalisasi": bobot_np / sum(bobot_np)})
    st.dataframe(bobot_df.style
        .format({"Bobot": "{:.3f}", "Bobot Normalisasi": "{:.3f}"})
        .set_table_styles([
            {'selector': 'thead th', 'props': [('background-color', '#2ECC71'), ('color', 'white')]},
            {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#eafaf1')]}
    ]))

if menu == "🌟 Hasil dan Ranking":
    st.subheader("🌟 Hasil Akhir dan Ranking")
    format_dict = {k: "{:.3f}" for k in kriteria}
    format_dict.update({"Skor Akhir": "{:.3f}"})

    st.dataframe(rs_data_sorted[['🏆', 'Nama Rumah Sakit'] + kriteria + ['Skor Akhir', 'Ranking']].style
        .format(format_dict)
        .set_table_styles([
            {'selector': 'thead th', 'props': [('background-color', '#9B59B6'), ('color', 'white')]},
            {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f8f0fb')]}
    ]))

if menu == "📈 Visualisasi":
    st.subheader("📈 Visualisasi Skor Akhir")
    fig = px.bar(rs_data_sorted, x='Nama Rumah Sakit', y='Skor Akhir', color='Skor Akhir', text='Ranking',
                 color_continuous_scale='PuBuGn')
    fig.update_layout(xaxis_title="Rumah Sakit", yaxis_title="Skor Akhir", title="Ranking Rumah Sakit Berdasarkan Skor SAW")
    st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("""
---
<div style='text-align:center;'>
    Dibuat dengan penuh senyuman menggunakan <strong>Streamlit</strong> | Metode: <strong>SAW</strong> | 📚 Studi Kasus: <em>Pemilihan Rumah Sakit</em>
</div>
""", unsafe_allow_html=True)