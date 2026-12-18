import pandas as pd
import streamlit as st
from pathlib import Path

BERKAS = Path(__file__).resolve().parent / "data" / "penjualan.csv"

st.set_page_config(page_title="Perbandingan Omzet Wilayah", layout="wide")


@st.cache_data
def muat_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["tanggal"])
    df["omzet"] = df["jumlah"] * df["harga_satuan"]
    df["bulan"] = df["tanggal"].dt.strftime("%Y-%m")
    return df


def rupiah(angka: float) -> str:
    return "Rp {:,.0f}".format(angka).replace(",", ".")


st.title("Perbandingan Omzet Antar Wilayah")
st.caption("Omzet = jumlah × harga satuan")

try:
    data = muat_data(str(BERKAS))
except FileNotFoundError:
    st.error(f"Berkas {BERKAS} tidak ditemukan.")
    st.stop()

daftar_wilayah = sorted(data["wilayah"].unique())

c1, c2 = st.columns(2)
wilayah_a = c1.selectbox("Wilayah pertama", daftar_wilayah, index=0)
wilayah_b = c2.selectbox("Wilayah kedua", daftar_wilayah, index=1)

if wilayah_a == wilayah_b:
    st.warning("Pilih dua wilayah yang berbeda.")
    st.stop()

# KPI
omzet_a = data.loc[data["wilayah"] == wilayah_a, "omzet"].sum()
omzet_b = data.loc[data["wilayah"] == wilayah_b, "omzet"].sum()
selisih = omzet_a - omzet_b

k1, k2, k3 = st.columns(3)
k1.metric(f"Omzet {wilayah_a}", rupiah(omzet_a))
k2.metric(f"Omzet {wilayah_b}", rupiah(omzet_b))
k3.metric(
    f"Selisih ({wilayah_a} − {wilayah_b})",
    rupiah(abs(selisih)),
    delta=("+" if selisih >= 0 else "−") + rupiah(abs(selisih)),
)

st.divider()

# Grafik garis omzet bulanan (satu garis per wilayah)
st.subheader("Omzet bulanan")
terpilih = data[data["wilayah"].isin([wilayah_a, wilayah_b])]
bulanan = (
    terpilih.pivot_table(
        index="bulan", columns="wilayah", values="omzet", aggfunc="sum", fill_value=0
    )
    .reindex(sorted(data["bulan"].unique()), fill_value=0)
    [[wilayah_a, wilayah_b]]
)
st.line_chart(bulanan)