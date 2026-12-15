# Dapur Prima · Executive Command Center (Sub-Topik 5 / DA 4)

Dashboard eksekutif interaktif untuk PT Rasa Prima Nusantara: KPI 2025 vs 2024, liga outlet,
pola jam & channel, menu engineering, efektivitas promo, segmen pelanggan & risiko churn,
**sistem monitoring (lampu peringatan dini)**, dan **5 keputusan strategis**.

## Isi folder

```
dapur_prima_dashboard/
├── app.py                 # tampilan Streamlit
├── dp_core.py             # logika analitik & grafik (sama dengan notebook Bagian 5)
├── requirements.txt
├── .streamlit/config.toml # tema warna
├── data/                  # 6 file hasil notebook Sub-Topik 1-4
└── notebook/              # notebook Colab lengkap (DA 1 s/d DA 4)
```

## Fitur

- **Filter kota** (Semua / Surabaya / Yogyakarta) mengubah KPI, tren, liga outlet, peta panas, mix channel, matriks prioritas, dan daftar P1.
- **Atur ambang monitoring** di sidebar: ubah batas Aman/Kritis, dan seluruh lampu, status outlet, serta vonis promo langsung dihitung ulang.
- **Unduh** laporan Excel, tabel lampu monitoring (CSV), dan daftar kerja CRM pelanggan P1 (CSV).
- **Rekonsiliasi otomatis**: total omzet & jumlah order di level order dicek sama dengan data item.
- Responsif: nyaman dibuka di laptop maupun HP.

## Menjalankan di komputer sendiri

```bash
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501` di browser.

## Deploy ke Streamlit Community Cloud (gratis)

1. Buat repository baru di GitHub (misalnya `dapur-prima-dashboard`), lalu upload **seluruh isi** folder ini
   (termasuk folder `data/` dan `.streamlit/`). Cara termudah: di halaman repo klik **Add file → Upload files**, lalu seret semua file & folder.
   Catatan: folder yang diawali titik (`.streamlit`) kadang tidak ikut saat diseret; jika begitu, buat file `.streamlit/config.toml` lewat **Add file → Create new file** dan salin isinya.
2. Buka **https://share.streamlit.io**, login dengan akun GitHub.
3. Klik **Create app → Deploy a public app from GitHub**.
4. Isi: Repository = repo tadi, Branch = `main`, Main file path = `app.py`.
   Di **Advanced settings**, pilih Python **3.12**.
5. Klik **Deploy**. Sekitar 2-3 menit kemudian aplikasi aktif dengan alamat `https://<nama-app>.streamlit.app`.

## Memperbarui data

1. Jalankan notebook di folder `notebook/` di Google Colab (Runtime → Run all) dengan data transaksi terbaru.
2. Salin 6 file berikut ke folder `data/` (timpa yang lama):
   `fact_penjualan.csv`, `order_perilaku_pelanggan.csv`, `hasil_segmentasi_churn_pelanggan.csv`,
   `Hasil_Analisis_Performa_Menu.csv`, `Hasil_Perbandingan_Promo.csv`, `evaluasi_model_ads.csv`.
3. Commit/upload ulang ke GitHub. Streamlit Cloud otomatis memperbarui aplikasi.

## Catatan penting

- Jika repo dan aplikasi dibuat **public**, siapa pun bisa melihat data di folder `data/`.
  Untuk data perusahaan asli, gunakan repo private atau atur aplikasi agar hanya bisa dibuka orang tertentu.
- `customer_id` adalah hasil simulasi (seed 42) dari DA 3, sehingga segmen & skor churn menggambarkan pola simulasi.
- Ambang lampu monitoring dan target keputusan adalah usulan tim DA 4 yang perlu disepakati direksi.
