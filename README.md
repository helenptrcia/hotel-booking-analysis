# 🏨 Hotel Booking Demand Analysis & Dashboard

Proyek ini merupakan analisis data menggunakan **Hotel Booking Demand Dataset** untuk memahami pola pembatalan pemesanan, musim ramai dan sepi, perubahan harga, serta sumber pendapatan dua hotel di Portugal.  
Hasil analisis disajikan dalam bentuk **Jupyter Notebook** dan **dashboard interaktif menggunakan Streamlit**.

🔗 **Dashboard:** _(https://hotel-booking-analysis-gdgoc27.streamlit.app/)_

---

## 📊 Dataset

**Hotel Booking Demand** (Antonio, Almeida & Nunes, 2019, *Data in Brief*), berisi 119.390 pemesanan dan 32 kolom dari sebuah City Hotel dan sebuah Resort Hotel di Portugal, dengan tanggal kedatangan Juli 2015 sampai Agustus 2017.

Sumber: [Kaggle: Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand)

---

## 🎯 Tujuan Proyek

Tujuan utama dari proyek ini adalah:
1. Melakukan **Exploratory Data Analysis (EDA)** untuk memahami karakteristik data pemesanan hotel.
2. Mengidentifikasi **faktor yang berkaitan dengan pembatalan** pemesanan.
3. Menganalisis **pola musiman** jumlah tamu, harga per malam (ADR), dan jarak pemesanan (lead time).
4. Mengidentifikasi **segmen pasar dan negara** dengan kontribusi pendapatan terbesar.
5. Menerapkan **machine learning sebagai pendukung insight**, yaitu klasifikasi pembatalan dengan Logistic Regression dan Random Forest, serta binning lead time.
6. Menyajikan hasil analisis dalam **dashboard interaktif**.

---

## ❓ Pertanyaan Bisnis

Analisis ini difokuskan untuk menjawab pertanyaan berikut:
1. Seberapa besar tingkat pembatalan pemesanan, dan faktor apa (tipe hotel, lead time, tipe deposit, segmen pasar, tamu berulang) yang paling berkaitan dengan pembatalan?
2. Kapan musim ramai dan musim sepi untuk City Hotel dan Resort Hotel, bagaimana harga rata-rata per malam (ADR) berubah, dan seberapa jauh hari sebelumnya tamu memesan untuk tiap musim?
3. Segmen pasar dan negara asal tamu mana yang memberi kontribusi pendapatan terbesar dari pemesanan yang tidak dibatalkan?

---

## 📁 Struktur Direktori

```text
submission/
├── dashboard/
│   ├── dashboard.py
│   ├── main_data.csv
│   └── feature_importance.csv
│
├── ML_Helen-Patricia.ipynb
├── README.md
└── requirements.txt
```

---

## 🧪 Alur Analisis Data

Alur analisis mengikuti kerangka **CRISP-DM**.
1. **Gathering Data:** Memuat dataset `hotel_bookings.csv` dari Google Drive.
2. **Assessing Data:** Pemeriksaan struktur data, tipe data, missing value, duplikasi, dan nilai yang tidak wajar.
3. **Cleaning Data:** Mengisi missing value, menyeragamkan kategori, menghapus data tidak valid (187 baris atau 0,16%), serta membuat fitur baru seperti `total_nights`, `total_guests`, `revenue`, dan `lead_time_group`.
4. **Data Preparation:** Data hasil cleaning disimpan sebagai `main_data.csv`, yang digunakan secara konsisten pada notebook dan dashboard.
5. **Exploratory Data Analysis (EDA):** Statistik deskriptif, korelasi, tingkat pembatalan per faktor, pola musiman, serta pendapatan per segmen dan negara.
6. **Analisis Lanjutan:** Klasifikasi pembatalan dengan Logistic Regression dan Random Forest, menggunakan data tanpa duplikat dan tanpa kolom yang isinya baru diketahui setelah tamu batal atau datang.

---

## 📊 Insight Utama

- **37,1% pemesanan dibatalkan**, dengan nilai pemesanan batal sekitar €16,7 juta. City Hotel lebih sering dibatalkan (41,8%) dibanding Resort Hotel (27,8%).
- **Lead time** punya pola paling jelas. Tingkat batal naik dari ±10% untuk pemesanan 0-7 hari sampai ±68% untuk lebih dari setahun.
- **Deposit Non Refund justru 99,4% batal**, karena didominasi pemesanan rombongan dan agen offline asal Portugal.
- **Tamu berulang** jauh lebih jarang membatalkan (14,7%) dibanding tamu baru (37,8%).
- **City Hotel** ramai dari Maret sampai Oktober dengan puncak di Mei. **ADR Resort Hotel** di Agustus (±€181) hampir 4 kali lipat Januari (±€49). November sampai Februari adalah musim sepi.
- Tamu musim ramai memesan jauh lebih awal. Tamu City Hotel untuk Juli memesan sekitar 122 hari sebelumnya, sedangkan untuk Januari hanya 15 hari.
- **Online TA** menyumbang 52,7% pendapatan. Segmen **Direct** punya harga setara (±€114) dengan tingkat batal jauh lebih rendah (15,4% dibanding 36,8%).
- **Random Forest** mendeteksi 81% pembatalan dengan ROC-AUC 0,86. Fitur terpentingnya adalah negara asal, lead time, dan segmen pasar, konsisten dengan temuan EDA.

---

## ⚙️ Setup Environment

🔹 Menggunakan Anaconda
```bash
conda create --name main-ds python=3.11
conda activate main-ds
pip install -r requirements.txt
```

🔹 Menggunakan Shell / Terminal (pipenv)
```bash
mkdir proyek_analisis_data
cd proyek_analisis_data
pipenv install
pipenv shell
pip install -r requirements.txt
```

---

## 📓 Menjalankan Notebook

Notebook dijalankan di **Google Colab**.
1. Upload `hotel_bookings.csv` ke Google Drive.
2. Buka `ML_Helen-Patricia.ipynb` di Colab.
3. Sesuaikan `BASE_DIR` pada bagian Import dengan lokasi folder dataset di Google Drive.
4. Jalankan semua sel (**Runtime → Run all**). Notebook akan menyimpan `main_data.csv` dan `feature_importance.csv` ke folder `dashboard/`.

---

## ▶️ Menjalankan Dashboard Streamlit

Pastikan Anda berada di direktori utama proyek, lalu jalankan perintah berikut:
```bash
streamlit run dashboard/dashboard.py
```

Dashboard dapat diakses melalui browser pada alamat: http://localhost:8501

---

## 🛠️ Teknologi yang Digunakan

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Plotly
- Streamlit

---

## 📌 Catatan

- Machine learning digunakan sebagai pendukung insight, bukan fokus utama analisis.
- Seluruh analisis dan dashboard menggunakan `main_data.csv` sebagai single source of truth.
- Notebook telah dijalankan dan berisi output analisis lengkap.
