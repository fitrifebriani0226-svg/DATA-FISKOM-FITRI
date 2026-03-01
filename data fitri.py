import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# ==========================================================
# KONFIGURASI
# ==========================================================
st.set_page_config(page_title="Dashboard Analisis Ujian V3", layout="wide")
st.title("📊 Dashboard Analisis Hasil Ujian Siswa")
st.markdown("Analisis Mendalam Data 50 Siswa × 20 Soal")

# ==========================================================
# UPLOAD FILE
# ==========================================================
uploaded_file = st.file_uploader("Upload File Excel Nilai", type=["xlsx"])

if uploaded_file:

    df = pd.read_excel(uploaded_file)
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    if len(numeric_cols) < 20:
        st.error("Minimal harus ada 20 kolom numerik (soal).")
        st.stop()

    # Pilih kolom soal manual
    selected_cols = st.multiselect(
        "Pilih Kolom Soal",
        numeric_cols,
        default=numeric_cols[:20]
    )

    if len(selected_cols) < 5:
        st.warning("Pilih minimal 5 soal.")
        st.stop()

    data = df[selected_cols].copy()

    # ==========================================================
    # HITUNG NILAI
    # ==========================================================
    data["Total"] = data.sum(axis=1)
    data["Rata"] = data[selected_cols].mean(axis=1)

    # Kategori Nilai
    def kategori(nilai):
        if nilai >= 80:
            return "A"
        elif nilai >= 70:
            return "B"
        elif nilai >= 60:
            return "C"
        else:
            return "D"

    data["Kategori"] = data["Total"].apply(kategori)

    # ==========================================================
    # 1️⃣ STATISTIK UTAMA
    # ==========================================================
    st.header("1️⃣ Statistik Utama")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Jumlah Siswa", len(data))
    col2.metric("Rata-rata Total", round(data["Total"].mean(),2))
    col3.metric("Nilai Maksimum", data["Total"].max())
    col4.metric("Nilai Minimum", data["Total"].min())

    # Pie kategori
    fig1, ax1 = plt.subplots()
    data["Kategori"].value_counts().plot(kind="pie", autopct="%1.1f%%", ax=ax1)
    ax1.set_ylabel("")
    ax1.set_title("Distribusi Kategori Nilai")
    st.pyplot(fig1)

    st.divider()

    # ==========================================================
    # 2️⃣ ANALISIS PER SOAL
    # ==========================================================
    st.header("2️⃣ Analisis Tingkat Kesukaran Soal")

    rata_soal = data[selected_cols].mean()

    fig2, ax2 = plt.subplots(figsize=(10,4))
    rata_soal.plot(kind="bar", ax=ax2)
    ax2.set_title("Rata-rata Skor Tiap Soal")
    st.pyplot(fig2)

    # Klasifikasi soal
    kategori_soal = []
    for nilai in rata_soal:
        if nilai >= 0.75 * rata_soal.max():
            kategori_soal.append("Mudah")
        elif nilai >= 0.5 * rata_soal.max():
            kategori_soal.append("Sedang")
        else:
            kategori_soal.append("Sulit")

    hasil_soal = pd.DataFrame({
        "Rata-rata": rata_soal,
        "Kategori": kategori_soal
    })

    st.dataframe(hasil_soal)

    st.divider()

    # ==========================================================
    # 3️⃣ TREN PERFORMA SISWA
    # ==========================================================
    st.header("3️⃣ Tren Performa Siswa")

    fig3, ax3 = plt.subplots()
    data["Total"].sort_values().reset_index(drop=True).plot(ax=ax3)
    ax3.set_title("Urutan Skor Siswa")
    ax3.set_ylabel("Total Nilai")
    st.pyplot(fig3)

    st.divider()

    # ==========================================================
    # 4️⃣ CLUSTERING SISWA
    # ==========================================================
    st.header("4️⃣ Segmentasi Siswa")

    jumlah_cluster = st.slider("Jumlah Cluster", 2, 5, 3)

    scaler = StandardScaler()
    scaled = scaler.fit_transform(data[selected_cols])

    kmeans = KMeans(n_clusters=jumlah_cluster, random_state=42, n_init=10)
    data["Cluster"] = kmeans.fit_predict(scaled)

    fig4, ax4 = plt.subplots()
    sns.scatterplot(
        x=data[selected_cols[0]],
        y=data[selected_cols[1]],
        hue=data["Cluster"],
        palette="Set1",
        ax=ax4
    )
    ax4.set_title("Visualisasi Cluster Siswa")
    st.pyplot(fig4)

    cluster_summary = data.groupby("Cluster")["Total"].mean()
    st.dataframe(cluster_summary)

    st.divider()

    # ==========================================================
    # 5️⃣ RANKING SISWA
    # ==========================================================
    st.header("5️⃣ Ranking 10 Besar")

    ranking = data.sort_values("Total", ascending=False)
    st.dataframe(ranking[["Total", "Kategori"]].head(10))

    st.success("✅ Analisis selesai. Dashboard siap digunakan.")

else:
    st.info("Silakan upload file Excel untuk memulai analisis.")