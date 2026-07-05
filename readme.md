# 🎯 ATS Resume & Portfolio Optimizer

> Aplikasi web berbasis AI untuk menganalisis kecocokan resume dengan deskripsi lowongan kerja secara otomatis — lengkap dengan visualisasi heatmap, skor ATS, dan saran perbaikan kalimat secara _live_.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-5.2-green?style=flat-square&logo=django)
![Gemini](https://img.shields.io/badge/Gemini-2.5--flash-orange?style=flat-square&logo=google)
![License](https://img.shields.io/badge/License-MIT-purple?style=flat-square)

---

## 📋 Daftar Isi

- [Fitur Utama](#-fitur-utama)
- [Tampilan Aplikasi](#-tampilan-aplikasi)
- [Teknologi](#-teknologi)
- [Struktur Proyek](#-struktur-proyek)
- [Prasyarat](#-prasyarat)
- [Instalasi & Menjalankan](#-instalasi--menjalankan)
- [Cara Penggunaan](#-cara-penggunaan)
- [Konfigurasi .env](#-konfigurasi-env)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|-------|-----------|
| 📄 **Baca Resume PDF** | Ekstraksi teks otomatis dari file PDF menggunakan PDFMiner |
| 🔍 **Analisis ATS** | Perbandingan keyword antara resume dan deskripsi lowongan via Gemini AI |
| 🎯 **Skor Kecocokan** | Skor 0–100 beserta verdict: Sangat Cocok / Cukup Cocok / Kurang Cocok / Tidak Cocok |
| 🔥 **Resume Heatmap** | Visualisasi warna langsung pada teks resume — hijau untuk keyword kuat, merah untuk bagian lemah |
| 📊 **Analisis Per Bagian** | Skor terpisah untuk Pengalaman, Pendidikan, Skills, dan Bahasa |
| 💪 **Kekuatan & Kelemahan** | Ringkasan kekuatan dan kelemahan resume terhadap lowongan |
| ✨ **Perbaiki dengan AI** | Tombol "Perbaiki Kalimat Custom" untuk mengupgrade kalimat resume secara langsung |
| 🔑 **Keyword Gap Analysis** | Daftar keyword yang sudah ada dan keyword penting yang masih kurang |

---

## 🖥️ Tampilan Aplikasi

### Halaman Upload
Pengguna memasukkan file PDF resume dan menempelkan teks deskripsi lowongan kerja.

### Halaman Hasil
- **Skor Bulat (0–100)** dengan warna dinamis sesuai tingkat kecocokan
- **Keyword Cocok & Kurang** ditampilkan dalam chip berwarna
- **Progress bar** per bagian resume
- **Heatmap teks resume** dengan highlight warna otomatis
- **Kartu saran perbaikan** dengan kalimat asli → versi diperbaiki → alasan

---

## 🛠️ Teknologi

- **Backend:** Python 3.10+, Django 5.2, SQLite
- **AI:** Google Gemini 2.5 Flash (`google-genai`)
- **PDF Processing:** PDFMiner (`pdfminer.six`)
- **Frontend:** HTML5, CSS3 Vanilla (dark theme custom), JavaScript ES6
- **Font:** Syne + DM Sans (Google Fonts)
- **Environment:** `python-dotenv`

---

## 📁 Struktur Proyek

```
ats_optimizer/
├── manage.py
├── db.sqlite3              # database lokal (auto-generated)
├── .env                    # konfigurasi API key 
├── requirements.txt
│
├── ats_optimizer/          # konfigurasi Django project
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── analyzer/               # aplikasi utama
    ├── views.py            # logika controller
    ├── forms.py            # validasi form upload
    ├── urls.py             # routing URL
    ├── utils/
    │   ├── pdf_reader.py   # ekstraksi teks dari PDF
    │   └── ai_analyzer.py  # integrasi Gemini AI
    └── templates/
        └── analyzer/
            ├── index.html  # halaman upload
            └── result.html # halaman hasil analisis
```

---

## ✅ Prasyarat

- Python **3.10** atau lebih baru
- **Gemini API Key** — dapatkan gratis di [Google AI Studio](https://aistudio.google.com/app/apikey)
- Koneksi internet (untuk pemanggilan Gemini API)

---

## 🚀 Instalasi & Menjalankan

### 1. Clone / Download proyek

```bash
# Jika menggunakan git
git clone <url-repo-kamu>
cd ats_optimizer

# Atau langsung masuk ke folder proyek
cd ats_optimizer
```

### 2. Buat dan aktifkan virtual environment

```bash
# Buat venv
python -m venv venv

# Aktifkan — Windows
venv\Scripts\activate

# Aktifkan — Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install django python-dotenv pdfminer.six google-genai Pillow
```

Atau jika tersedia `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Buat file `.env`

Buat file `.env` di root folder (sejajar dengan `manage.py`):

```env
SECRET_KEY=django-insecure-ganti-dengan-random-string-panjang
DEBUG=True
GEMINI_API_KEY=AIzaSy_ISI_DENGAN_API_KEY_KAMU_DISINI
```

> ⚠️ Jangan commit file `.env` ke Git. Tambahkan ke `.gitignore`.

### 5. Inisialisasi database

```bash
python manage.py migrate
```

### 6. Jalankan server

```bash
python manage.py runserver
```

Buka browser dan akses: **http://127.0.0.1:8000**

---

## 📖 Cara Penggunaan

1. **Buka** `http://127.0.0.1:8000` di browser
2. **Upload** file resume dalam format PDF (maks. 5MB)
3. **Paste** teks lengkap deskripsi lowongan kerja yang dituju
4. Klik **"Analisis Resume Saya"**
5. Tunggu beberapa detik — AI sedang menganalisis
6. Lihat hasil analisis lengkap:
   - Skor kecocokan dan verdict
   - Keyword yang cocok dan yang kurang
   - Heatmap resume dengan highlight warna
   - Saran perbaikan kalimat per bagian
7. Gunakan tombol **"+ Perbaiki Kalimat Custom"** untuk mengupgrade kalimat tertentu secara manual

---

## 🔧 Konfigurasi `.env`

| Variabel | Keterangan | Contoh |
|----------|------------|--------|
| `SECRET_KEY` | Django secret key (wajib) | `django-insecure-abc123...` |
| `DEBUG` | Mode debug Django | `True` atau `False` |
| `GEMINI_API_KEY` | API key Google Gemini | `AIzaSy...` |

---

## 🐛 Troubleshooting

### `No API_KEY or ADC found`
→ File `.env` tidak terbaca. Pastikan letaknya sejajar dengan `manage.py` dan tidak ada spasi di sekitar tanda `=`.

### `404 models/gemini-X is not found`
→ Nama model tidak valid. Jalankan perintah berikut untuk melihat model yang tersedia:
```bash
python -c "
from google import genai; import os; from dotenv import load_dotenv
load_dotenv()
c = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
for m in c.models.list():
    print(m.name)
"
```

### `429 Quota Exceeded`
→ Kuota free tier habis. Solusi: buat API key baru di project Google Cloud yang berbeda, atau tunggu reset kuota (setiap 24 jam UTC).

### `(cid:127)` muncul di heatmap
→ Font PDF menggunakan encoding non-standar. Sudah ditangani otomatis oleh `pdf_reader.py` dengan regex cleaner. Untuk hasil terbaik, gunakan PDF yang diekspor langsung dari Microsoft Word atau Google Docs.

### `TemplateDoesNotExist`
→ File `result.html` atau `index.html` tidak ditemukan. Pastikan struktur folder template sudah benar: `analyzer/templates/analyzer/`.

### `settings.DATABASES is improperly configured`
→ Tambahkan blok `DATABASES` di `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```
Lalu jalankan `python manage.py migrate`.

---

## 📝 Catatan Pengembangan

- Aplikasi ini dirancang untuk **dijalankan secara lokal** (`localhost`) dan belum dikonfigurasi untuk deployment production.
- Resume PDF yang dapat dibaca dengan baik adalah PDF berbasis teks (bukan hasil scan/foto).
- Analisis AI menggunakan maksimal **4000 karakter** dari resume dan **2000 karakter** dari deskripsi lowongan untuk efisiensi token.
- Model AI yang digunakan: `gemini-2.5-flash` dengan retry otomatis 3x jika terjadi rate limit.

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan pembelajaran dan pengembangan pribadi.

---

<div align="center">
  Dibuat dengan ❤️ menggunakan Django + Google Gemini AI
</div>