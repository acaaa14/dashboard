# Langkah membuat dasbor Streamlit Matahari

## A. Perancangan (bisa dipakai untuk Bab 4)
1. **Pengguna:** manajemen dan manajer regional.
2. **Tujuan:** memantau pencapaian target, mencari wilayah, gerai, atau kategori yang tertinggal.
3. **Jenis dasbor:** strategis dan analitis.
4. **KPI dan grafik:**

| KPI | Rumus | Tampilan |
|---|---|---|
| Penjualan kotor | jumlah penjualan_kotor | Kartu, garis, batang |
| Pendapatan bersih | jumlah pendapatan_bersih | Kartu |
| Pencapaian target | penjualan / target | Kartu, bullet chart |
| Margin kotor | laba_kotor / penjualan_kotor | Kartu |
| Rata-rata keranjang | penjualan / transaksi | Kartu |
| Transaksi dan unit | jumlah | Kartu |
| Perputaran persediaan | HPP eceran disetahunkan / rata-rata persediaan | Kartu |
| Pertumbuhan | dibanding bulan yang sama tahun lalu | Delta pada kartu |
| Kontribusi kategori, merek | penjualan per kelompok | Batang terurut |

Pertumbuhan pada data dummy bukan SSSG resmi.

5. **Tata letak:** filter di samping, kartu KPI di atas, tren dan target di tengah, kategori dan merek di bawah.

## B. Menjalankan di komputer
1. Pasang Python 3.10 atau lebih baru (centang "Add Python to PATH").
2. Ekstrak ZIP, buka foldernya di VS Code, lalu buka Terminal.
3. (Disarankan) buat lingkungan virtual:
   `python -m venv .venv`, lalu `.venv\Scripts\activate` (Mac/Linux: `source .venv/bin/activate`)
4. `pip install -r requirements.txt`
5. `python buat_data_dummy.py` (opsional, CSV sudah tersedia)
6. `streamlit run app.py`
7. Browser membuka http://localhost:8501

## C. Online (opsional)
Unggah semua file ke repositori GitHub, buka share.streamlit.io, pilih repositori dan `app.py`, lalu Deploy.

## D. Uji sebelum dikumpulkan
- Tahun 2024 tanpa filter: penjualan kotor sekitar Rp12,30 T.
- Coba setiap filter dan drill-down.
- Tahun 2023 tidak punya pembanding, jadi sebagian delta kosong.
- Ambil tangkapan layar untuk makalah.

## E. Kamus data dummy (nilai uang dalam JUTA rupiah)
tanggal, tahun, bulan, wilayah, gerai, kategori, merek, jenis_penjualan (Eceran/Konsinyasi),
kanal (Gerai/Online), penjualan_kotor, target, pendapatan_bersih, laba_kotor, transaksi,
unit_terjual, persediaan (stok akhir bulan, hanya eceran).

Nama gerai, merek, pembagian per wilayah/kategori/kanal, target, dan stok semuanya karangan.
Hanya total tahunan (dan keranjang 2023-2024, diambil dari makalah) yang mengacu pada angka nyata.
