import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Dashboard Padi Provinsi Lampung 2025",
    page_icon="🌾",
    layout="wide"
)

st.title("🌾 Dashboard Luas Panen, Produktivitas & Produksi Padi Provinsi Lampung (2025)")
st.markdown("Analisis perbandingan antar Kabupaten/Kota di Provinsi Lampung (Kualitas Gabah Kering Giling / GKG).")

NAMA_FILE = "Luas Panen, Produktivitas, dan Produksi Padi Menurut Kabupaten_Kota di Provinsi Lampung, 2025.xlsx"

df_raw = pd.read_excel(NAMA_FILE)

col_name = df_raw.columns[0]
headers = [h.strip() for h in col_name.split(",")]
df = df_raw[col_name].astype(str).str.split(",", expand=True)
df.columns = headers
df = df.iloc[:15].copy()

COL_WILAYAH = headers[0]
COL_LUAS = headers[1]
COL_PROD_HA = headers[2]
COL_PRODUKSI = headers[3]

for c in [COL_LUAS, COL_PROD_HA, COL_PRODUKSI]:
    df[c] = pd.to_numeric(df[c])

st.sidebar.header("🔍 Filter Wilayah")
semua_wilayah = df[COL_WILAYAH].tolist()
pilihan_wilayah = st.sidebar.multiselect(
    "Pilih Kabupaten/Kota:",
    options=semua_wilayah,
    default=semua_wilayah
)

df_filtered = df[df[COL_WILAYAH].isin(pilihan_wilayah)]

if df_filtered.empty:
    st.warning("Silakan pilih minimal satu Kabupaten/Kota pada filter di sebelah kiri.")
    st.stop()

st.subheader("Ringkasan Statistik Wilayah Terpilih")
c1, c2, c3 = st.columns(3)
c1.metric("Total Luas Panen", f"{df_filtered[COL_LUAS].sum():,.0f} Ha")
c2.metric("Total Produksi Padi", f"{df_filtered[COL_PRODUKSI].sum():,.0f} Ton")
c3.metric("Rata-rata Produktivitas", f"{df_filtered[COL_PROD_HA].mean():.2f} Ku/Ha")

st.divider()

col_kiri, col_kanan = st.columns(2)

with col_kiri:
    st.subheader("Produksi Padi per Kabupaten/Kota (Ton)")
    df_sorted_prod = df_filtered.sort_values(by=COL_PRODUKSI, ascending=True)
    fig_prod = px.bar(
        df_sorted_prod,
        x=COL_PRODUKSI,
        y=COL_WILAYAH,
        orientation="h",
        text_auto=".2s",
        color=COL_PRODUKSI,
        color_continuous_scale="Greens",
        labels={COL_PRODUKSI: "Produksi (Ton)", COL_WILAYAH: ""}
    )
    fig_prod.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_prod, use_container_width=True)

with col_kanan:
    st.subheader("Hubungan Luas Panen vs Produktivitas")
    fig_scatter = px.scatter(
        df_filtered,
        x=COL_LUAS,
        y=COL_PROD_HA,
        size=COL_PRODUKSI,
        color=COL_WILAYAH,
        hover_name=COL_WILAYAH,
        labels={
            COL_LUAS: "Luas Panen (Ha)",
            COL_PROD_HA: "Produktivitas (Ku/Ha)",
            COL_PRODUKSI: "Produksi (Ton)"
        }
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Perbandingan Luas Panen Padi (Ha)")
df_sorted_luas = df_filtered.sort_values(by=COL_LUAS, ascending=False)
fig_luas = px.bar(
    df_sorted_luas,
    x=COL_WILAYAH,
    y=COL_LUAS,
    text_auto=".2s",
    labels={COL_LUAS: "Luas Panen (Ha)", COL_WILAYAH: "Kabupaten/Kota"}
)
st.plotly_chart(fig_luas, use_container_width=True)

st.divider()

st.subheader("📋 Tabel Data Lengkap")
st.dataframe(df_filtered, use_container_width=True, hide_index=True)
