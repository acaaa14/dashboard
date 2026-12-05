from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dasbor Matahari (Simulasi)", layout="wide")
BIRU, HIJAU, MERAH = "#c8102e", "#15803d", "#f59e0b"  

st.markdown("""
<style>
/* Identitas merah Matahari pada navigasi dan judul. */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
    background-color: #a90e29;
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p {
    color: white;
}
[data-testid="stSidebar"] [data-baseweb="select"] {
    color: #1f1111;
}
[data-testid="stMain"] h1, [data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #a90e29;
}
[data-testid="stMetric"] {
    background: #fff0f2;
    border: 1px solid #e5e7eb;
    border-left: 5px solid #c8102e;
    border-radius: 10px;
    padding: 14px 16px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.06);
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def muat():
    folder = Path(__file__).resolve().parent
    return (pd.read_csv(folder / "data_dummy_matahari.csv", parse_dates=["tanggal"]),
            pd.read_csv(folder / "data_resmi_matahari.csv"))


def rupiah(juta):
    if abs(juta) >= 1_000_000:
        return f"Rp{juta / 1_000_000:,.2f} T"
    return f"Rp{juta / 1_000:,.1f} M"


def bagi(a, b):
    return a / b if b else 0


df, resmi = muat()
st.title("Dasbor Kinerja Penjualan Department Store")
st.caption("Studi kasus: PT Matahari Department Store Tbk · Tugas Intelegensia Bisnis")
st.warning("Tab Ringkasan dan Rincian memakai DATA DUMMY (simulasi), bukan data resmi perusahaan.")

# ---------- Filter ----------
st.sidebar.header("Filter")
tahun = st.sidebar.selectbox("Tahun", sorted(df.tahun.unique(), reverse=True), index=min(1, df.tahun.nunique() - 1))
bulan = st.sidebar.slider("Rentang bulan", 1, 12, (1, 12))
dasar = df[df.bulan.between(*bulan)]
for label, kolom in [("Wilayah", "wilayah"), ("Gerai", "gerai"), ("Kategori", "kategori"),
                     ("Merek", "merek"), ("Kanal", "kanal"), ("Jenis penjualan", "jenis_penjualan")]:
    pilih = st.sidebar.multiselect(label, sorted(df[kolom].unique()), placeholder="Semua")
    if pilih:
        dasar = dasar[dasar[kolom].isin(pilih)]

kini, lalu = dasar[dasar.tahun == tahun], dasar[dasar.tahun == tahun - 1]
if kini.empty:
    st.info("Tidak ada data untuk filter ini.")
    st.stop()


def delta(a, b):
    return f"{(a / b - 1) * 100:+.1f}% vs {tahun - 1}" if b else None


tab1, tab2, tab3, tab4 = st.tabs(["Ringkasan", "Rincian", "Data Resmi", "Semua Data"])

with tab1:
    jual, jual_l = kini.penjualan_kotor.sum(), lalu.penjualan_kotor.sum()
    capai = bagi(jual, kini.target.sum())
    margin = bagi(kini.laba_kotor.sum(), jual) * 100
    margin_l = bagi(lalu.laba_kotor.sum(), jual_l) * 100
    keranjang = bagi(jual, kini.transaksi.sum()) * 1000  # ribu rupiah
    keranjang_l = bagi(jual_l, lalu.transaksi.sum()) * 1000

    k = st.columns(4)
    k[0].metric("Penjualan kotor", rupiah(jual), delta(jual, jual_l))
    k[1].metric("Pencapaian target", f"{capai:.1%}",
                f"{(capai - 1) * 100:+.1f} poin dari target")
    k[2].metric("Margin kotor", f"{margin:.1f}%",
                f"{margin - margin_l:+.1f} poin" if jual_l else None)
    k[3].metric("Rata-rata keranjang", f"Rp{keranjang:,.0f} rb", delta(keranjang, keranjang_l))

    bersih = kini.pendapatan_bersih.sum()
    trx, unit = kini.transaksi.sum(), kini.unit_terjual.sum()
    k = st.columns(4)
    k[0].metric("Pendapatan bersih", rupiah(bersih),
                delta(bersih, lalu.pendapatan_bersih.sum()))
    k[1].metric("Jumlah transaksi", f"{trx / 1e6:,.2f} juta", delta(trx, lalu.transaksi.sum()))
    k[2].metric("Unit terjual", f"{unit / 1e6:,.2f} juta", delta(unit, lalu.unit_terjual.sum()))
    hpp = (kini.penjualan_kotor - kini.laba_kotor)[kini.jenis_penjualan == "Eceran"].sum()
    stok = kini.groupby("bulan").persediaan.sum().mean()
    putar = bagi(hpp * 12 / kini.bulan.nunique(), stok)
    k[3].metric("Perputaran persediaan", f"{putar:.1f}x / tahun" if putar else "-")

    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.subheader("Tren penjualan vs target (Rp miliar)")
        t = kini.groupby("tanggal")[["penjualan_kotor", "target"]].sum() / 1000
        t = t.rename(columns={"penjualan_kotor": "Penjualan", "target": "Target"})
        t = t.reset_index().melt("tanggal", var_name="Seri", value_name="Nilai")
        st.altair_chart(alt.Chart(t).mark_line(point=True).encode(
            x=alt.X("yearmonth(tanggal):O", title="Bulan"), y=alt.Y("Nilai:Q", title=None),
            color=alt.Color("Seri:N", scale=alt.Scale(domain=["Penjualan", "Target"],
                                                      range=[BIRU, "#9ca3af"])),
            strokeDash="Seri:N", tooltip=["Seri", alt.Tooltip("Nilai:Q", format=",.1f")]),
            use_container_width=True)
    with kanan:
        st.subheader("Pencapaian target per wilayah")
        w = (kini.groupby("wilayah")[["penjualan_kotor", "target"]].sum() / 1000).reset_index()
        w["status"] = (w.penjualan_kotor >= w.target).map({True: "▲ Tercapai", False: "▼ Di bawah"})
        y = alt.Y("wilayah:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200))
        batang = alt.Chart(w).mark_bar().encode(
            y=y, x=alt.X("penjualan_kotor:Q", title="Rp miliar (garis hitam = target)"),
            color=alt.Color("status:N", title=None, scale=alt.Scale(
                domain=["▲ Tercapai", "▼ Di bawah"], range=[HIJAU, MERAH])),
            tooltip=["wilayah", "status", alt.Tooltip("penjualan_kotor:Q", format=",.1f"),
                     alt.Tooltip("target:Q", format=",.1f")])
        garis = alt.Chart(w).mark_tick(color="black", thickness=3, size=28).encode(
            y=y, x="target:Q")
        st.altair_chart(batang + garis, use_container_width=True)

    def batang_urut(kolom, judul):
        g = (kini.groupby(kolom).penjualan_kotor.sum() / 1000).reset_index()
        st.subheader(judul)
        st.altair_chart(alt.Chart(g).mark_bar(color=BIRU).encode(
            y=alt.Y(f"{kolom}:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
            x=alt.X("penjualan_kotor:Q", title="Rp miliar"),
            tooltip=[kolom, alt.Tooltip("penjualan_kotor:Q", format=",.1f")]),
            use_container_width=True)

    a, b = st.columns(2)
    with a:
        batang_urut("kategori", "Kontribusi kategori")
    with b:
        batang_urut("merek", "Kontribusi merek")

with tab2:
    st.subheader("Semua gerai")
    semua_gerai = kini.groupby(["wilayah", "gerai"], as_index=False).agg(
        penjualan_kotor=("penjualan_kotor", "sum"), target=("target", "sum"),
        laba_kotor=("laba_kotor", "sum"), transaksi=("transaksi", "sum"),
        unit_terjual=("unit_terjual", "sum"),
    )
    semua_gerai["pencapaian_persen"] = (semua_gerai.penjualan_kotor / semua_gerai.target.replace(0, float("nan")) * 100)
    st.caption("Nilai penjualan, target, dan laba dalam juta rupiah. Tabel mengikuti filter di samping.")
    st.dataframe(semua_gerai.round(2), hide_index=True, use_container_width=True)

    st.subheader("Drill-down: wilayah → gerai → kategori")
    wil = st.selectbox("Pilih wilayah", sorted(kini.wilayah.unique()))
    gerai = st.selectbox("Pilih gerai", sorted(kini[kini.wilayah == wil].gerai.unique()))
    for judul, data, kolom in [("Gerai di wilayah ini", kini[kini.wilayah == wil], "gerai"),
                               ("Kategori di gerai ini", kini[kini.gerai == gerai], "kategori")]:
        g = data.groupby(kolom)[["penjualan_kotor", "target", "laba_kotor", "transaksi"]].sum()
        hasil = pd.DataFrame({
            "Penjualan (Rp M)": g.penjualan_kotor / 1000,
            "Pencapaian (%)": g.penjualan_kotor / g.target * 100,
            "Margin (%)": g.laba_kotor / g.penjualan_kotor * 100,
            "Keranjang (Rp rb)": g.penjualan_kotor / g.transaksi * 1000,
        }).sort_values("Pencapaian (%)")
        st.markdown(f"**{judul}**")
        st.dataframe(hasil.round(1), use_container_width=True)

with tab3:
    st.subheader("Kinerja tingkat perusahaan (laporan publik)")
    st.caption("Tidak terpengaruh filter. Cocokkan lagi dengan Laporan Tahunan sebelum dikutip.")
    st.dataframe(resmi, hide_index=True, use_container_width=True)
    for kolom, judul in [("penjualan_kotor_miliar", "Penjualan kotor (Rp miliar)"),
                         ("laba_bersih_miliar", "Laba bersih (Rp miliar)"),
                         ("sssg_persen", "SSSG (%)")]:
        st.markdown(f"**{judul}**")
        st.altair_chart(alt.Chart(resmi).mark_bar(color=BIRU).encode(
            x=alt.X("tahun:O", title=None), y=alt.Y(f"{kolom}:Q", title=None),
            tooltip=["tahun", kolom]), use_container_width=True)


with tab4:
    st.subheader("Semua data simulasi")
    st.caption("Data mengikuti tahun, rentang bulan, dan filter di samping. Nilai uang dalam juta rupiah.")
    st.write(f"Jumlah baris: {len(kini):,}")
    st.dataframe(kini.sort_values(["tanggal", "wilayah", "gerai", "kategori", "merek", "kanal"]),
                 hide_index=True, use_container_width=True)
    st.download_button("Unduh data terfilter (CSV)",
                       kini.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"data_matahari_{tahun}.csv", mime="text/csv")
