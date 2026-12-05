"""Membuat data DUMMY (simulasi). Ini BUKAN data resmi PT Matahari.
Total penjualan kotor per tahun disamakan dengan angka laporan publik."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# Penjualan kotor setahun dalam juta rupiah (angka publik)
TOTAL = {2023: 12_552_700, 2024: 12_297_400, 2025: 11_027_800}
KERANJANG = {2023: 0.351, 2024: 0.363, 2025: 0.370}   # juta rupiah; 2025 asumsi
LEBARAN = {2023: 4, 2024: 4, 2025: 3}

GERAI = {  # nama gerai fiktif -> (wilayah, bobot penjualan)
    "Gerai Jakarta A": ("Jawa", 1.5), "Gerai Jakarta B": ("Jawa", 1.2),
    "Gerai Bandung": ("Jawa", 1.1), "Gerai Semarang": ("Jawa", 0.9),
    "Gerai Surabaya": ("Jawa", 1.3), "Gerai Yogyakarta": ("Jawa", 0.9),
    "Gerai Medan": ("Sumatra", 1.1), "Gerai Palembang": ("Sumatra", 0.8),
    "Gerai Makassar": ("Kalimantan-Sulawesi-Maluku", 1.0),
    "Gerai Balikpapan": ("Kalimantan-Sulawesi-Maluku", 0.8),
    "Gerai Manado": ("Kalimantan-Sulawesi-Maluku", 0.7),
    "Gerai Denpasar": ("Lainnya", 0.7),
}
KATEGORI = {"Fesyen Wanita": .30, "Fesyen Pria": .26, "Anak": .18,
            "Sepatu & Tas": .16, "Kosmetik & Rumah Tangga": .10}
# (merek fiktif, porsi, jenis penjualan)
MEREK = [("Merek A", .297, "Eceran"), ("Merek B", .403, "Konsinyasi"),
         ("Merek C", .300, "Konsinyasi")]
KANAL = {"Gerai": .93, "Online": .07}

baris = []
for tahun, total in TOTAL.items():
    bagian = []
    for bulan in range(1, 13):
        musim = 1.0
        if bulan == LEBARAN[tahun]: musim = 2.2
        elif bulan == LEBARAN[tahun] - 1: musim = 1.5
        elif bulan == 12: musim = 1.35
        for gerai, (wilayah, bobot) in GERAI.items():
            for kategori, pk in KATEGORI.items():
                for merek, pm, jenis in MEREK:
                    for kanal, pc in KANAL.items():
                        nilai = musim * bobot * pk * pm * pc * rng.normal(1, .08)
                        bagian.append([pd.Timestamp(tahun, bulan, 1), tahun, bulan, wilayah,
                                       gerai, kategori, merek, jenis, kanal, nilai])
    skala = total / sum(b[-1] for b in bagian)
    for b in bagian:
        jual = b[-1] * skala
        eceran = b[7] == "Eceran"
        bersih = jual if eceran else jual * 0.317          # konsinyasi: hanya komisi
        laba = jual * (0.418 if eceran else 0.317)         # total sekitar 34,7%
        trx = max(1, round(jual / (KERANJANG[tahun] * rng.normal(1, .04))))
        unit = round(trx * rng.uniform(2.0, 2.8))
        target = jual * rng.normal(1.04, .09)
        # stok akhir bulan hanya untuk eceran (barang konsinyasi milik pemasok)
        stok = (jual - laba) * 12 / 2.9 * rng.normal(1, .1) if eceran else 0
        baris.append(b[:-1] + [round(jual, 2), round(target, 2), round(bersih, 2),
                               round(laba, 2), trx, unit, round(stok, 2)])

kolom = ["tanggal", "tahun", "bulan", "wilayah", "gerai", "kategori", "merek",
         "jenis_penjualan", "kanal", "penjualan_kotor", "target", "pendapatan_bersih",
         "laba_kotor", "transaksi", "unit_terjual", "persediaan"]
df = pd.DataFrame(baris, columns=kolom)
df.to_csv("data_dummy_matahari.csv", index=False)
print(len(df), "baris tersimpan")
