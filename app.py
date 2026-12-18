# app.py - Praktikum 10: Dasbor Penjualan siap deploy
import platform
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dasbor Penjualan (Deploy)", layout="wide")

VERSI = "1.1"
KOLOM_WAJIB = {
    "id_transaksi", "tanggal", "produk", "kategori",
    "wilayah", "jumlah", "harga_satuan",
}
# Alamat data dihitung dari lokasi berkas ini, bukan dari folder kerja
BERKAS_BAWAAN = Path(__file__).resolve().parent / "data" / "penjualan.csv"

# 1. Fungsi bantu
def rahasia(nama, bawaan=None):
    """Ambil nilai dari st.secrets; kembalikan nilai bawaan bila tidak ada."""
    try:
        return st.secrets[nama]
    except (KeyError, FileNotFoundError):
        return bawaan


def rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")

def siapkan(df):
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["total"] = df["jumlah"] * df["harga_satuan"]
    return df


@st.cache_data
def muat_bawaan(path):
    return siapkan(pd.read_csv(path))


# 2. Kode akses (opsional): aktif hanya bila KODE_AKSES ada di secrets
kode_benar = rahasia("KODE_AKSES")
if kode_benar:
    kode = st.sidebar.text_input("Kode akses", type="password")
    if kode != kode_benar:
        st.title("Dasbor Penjualan")
        st.info("Masukkan kode akses pada sidebar untuk membuka dasbor.")
        st.stop()

# 3. Sumber data: berkas bawaan atau unggahan pengguna
st.sidebar.header("Pengaturan")
unggahan = st.sidebar.file_uploader("Unggah CSV/Excel (opsional)", type=["csv", "xlsx"])

if unggahan is None:
    df = muat_bawaan(str(BERKAS_BAWAAN))
else:
    if unggahan.name.lower().endswith(".xlsx"):
        mentah = pd.read_excel(unggahan)
    else:
        mentah = pd.read_csv(unggahan)
    kurang = KOLOM_WAJIB - set(mentah.columns)
    if kurang:
        st.error("Kolom wajib tidak ditemukan: " + ", ".join(sorted(kurang)))
        st.stop()
    df = siapkan(mentah)

# 4. Filter pada sidebar
semua_kategori = sorted(df["kategori"].unique())
semua_wilayah = sorted(df["wilayah"].unique())
kategori = st.sidebar.multiselect("Kategori", semua_kategori, default=semua_kategori)
wilayah = st.sidebar.multiselect("Wilayah", semua_wilayah, default=semua_wilayah)
kata = st.sidebar.text_input("Cari produk", placeholder="mis. buku")

with st.sidebar.expander("Info lingkungan"):
    st.write(f"Sistem operasi: {platform.system()}")
    st.write(f"Python: {platform.python_version()}")
    st.write(f"Streamlit: {st.__version__}")
    st.write(f"pandas: {pd.__version__}")

hasil = df[df["kategori"].isin(kategori) & df["wilayah"].isin(wilayah)]
if kata:
    cocok = hasil["produk"].str.contains(kata, case=False, na=False, regex=False)
    hasil = hasil[cocok]

# 5. Tampilan utama
st.title("Dasbor Penjualan")
st.caption(f"Praktikum 10 - versi aplikasi {VERSI}")

if hasil.empty:
    st.warning("Tidak ada data yang cocok dengan filter.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Omzet", rupiah(hasil["total"].sum()))
k2.metric("Transaksi", len(hasil))
k3.metric("Unit Terjual", int(hasil["jumlah"].sum()))
k4.metric("Rata-rata/Transaksi", rupiah(hasil["total"].mean()))

kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Omzet per Kategori")
    per_kategori = hasil.groupby("kategori", as_index=False)["total"].sum()
    st.bar_chart(per_kategori, x="kategori", y="total")
with kanan:
    st.subheader("Tren Omzet Bulanan")
    tren = hasil.set_index("tanggal")["total"].resample("MS").sum().rename("omzet")
    st.line_chart(tren)

st.subheader("Data Terfilter")
st.dataframe(hasil, hide_index=True)
st.download_button(
    "Unduh data terfilter (CSV)",
    data=hasil.to_csv(index=False).encode("utf-8"),
    file_name="penjualan_terfilter.csv",
    mime="text/csv",
)

import hmac
import streamlit as st


def login() -> bool:
    if "peran" in st.session_state:
        return True

    kode = st.text_input("Kode akses", type="password")
    if not kode:
        return False

    for peran in ("admin", "tamu"):
        benar = st.secrets["kode_akses"][peran]
        if hmac.compare_digest(kode.encode(), benar.encode()):
            st.session_state["peran"] = peran
            st.rerun()

    st.error("Kode akses salah.")
    return False


if not login():
    st.stop()

peran = st.session_state["peran"]
st.sidebar.write(f"Masuk sebagai: **{peran}**")

if peran == "admin":
    st.download_button(
        "Unduh data terfilter",
        df_terfilter.to_csv(index=False).encode("utf-8"),
        file_name="data_terfilter.csv",
        mime="text/csv",
    )