# 📊 SEC Financial Data Scraper & Analyzer

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red)](https://streamlit.io/)
[![SEC EDGAR](https://img.shields.io/badge/SEC-EDGAR-green)](https://www.sec.gov/edgar)

## 📋 Deskripsi
Aplikasi untuk melakukan **web scraping** data keuangan dari laporan 10-K perusahaan publik (Apple, Microsoft, Tesla) yang tersedia di database SEC EDGAR. Data yang diekstrak kemudian diproses, dianalisis, dan disajikan dalam dashboard interaktif. Hasilnya dapat diekspor dalam format CSV/JSON yang siap digunakan untuk **Tugas 2: Financial Chatbot**.

## 🎯 Fitur Utama
- ✅ **Scrape otomatis** laporan 10-K dari SEC EDGAR
- ✅ **Ekstraksi metrik keuangan** (Revenue, Net Income, Profit Margin, dll)
- ✅ **Data cleaning & processing** dengan Pandas
- ✅ **Perhitungan rasio keuangan** (growth, margin)
- ✅ **Dashboard interaktif** dengan Streamlit + Plotly
- ✅ **Export data** ke CSV dan JSON (chatbot-ready)
- ✅ **Rate limiting** sesuai ketentuan SEC

## 🏗️ Struktur Proyek
SEC-Financial-Scraper/ ├── src/ │ ├── app.py # Main Streamlit app │ ├── sec_scraper.py # SEC EDGAR scraper │ ├── financial_extractor.py # Financial metrics extraction │ ├── data_processor.py # Data cleaning & processing │ └── visualizer.py # Plotly visualizations ├── data/ │ ├── raw/ # Raw HTML filings │ └── processed/ # Cleaned CSV/JSON ├── requirements.txt └── README.md


## 🚀 Cara Install & Jalankan

### Prasyarat
- Python 3.11
- Internet connection (untuk akses SEC EDGAR)

### Langkah Instalasi
```bash
# 1. Clone repository
git clone https://github.com/burhanudinera2018/SEC-Financial-Scraper.git
cd SEC-Financial-Scraper

# 2. Buat virtual environment
python3.11 -m venv venv_scraper
source venv_scraper/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run src/app.py --server.port 8504
5. Buka browser
http://localhost:8504
📊 Cara Penggunaan
Mode 1: Scrape Data Baru
Pilih tahun yang ingin di-scrape (2021-2023)
Klik "Start Scraping"
Tunggu proses scraping (beberapa menit, ada delay untuk menghormati rate limit SEC)
Data akan otomatis tersimpan dan ditampilkan
Mode 2: Load Data Existing
Pilih "Load Existing Data"
Klik "Load Data" (jika sudah pernah scrape sebelumnya)
Data langsung ditampilkan
Fitur Dashboard
Filter perusahaan dan tahun
4 tab visualisasi (Revenue, Net Income, Profit Margin, Growth)
Tabel data mentah
Export ke CSV dan JSON (format chatbot)
📈 Metrik yang Diekstrak
Metrik	Deskripsi	Sumber di 10-K
Revenue	Total pendapatan	Income Statement
Net Income	Laba bersih	Income Statement
Profit Margin	Net Income / Revenue	Calculated
Revenue Growth	YoY growth %	Calculated
Total Assets	Total aset (opsional)	Balance Sheet
Total Liabilities	Total kewajiban (opsional)	Balance Sheet
🔧 Troubleshooting
Error 403 saat scraping
Update User-Agent di sec_scraper.py dengan email Anda:

self.headers = {
    'User-Agent': 'Your Name your.email@example.com',
    ...
}
Rate Limiting
SEC membatasi 10 requests per detik. Script sudah include delay:

time.sleep(0.1)  # 100ms delay
File Tidak Ditemukan
Pastikan folder data/raw dan data/processed ada:

mkdir -p data/raw data/processed
📝 Output untuk Tugas 2 (Chatbot)
Setelah scraping, file berikut siap digunakan untuk chatbot:

data/processed/financial_data.csv - Untuk analisis di Python
data/processed/financial_data.json - Format JSON untuk chatbot
data/processed/chatbot_data.json - Format khusus yang sudah disederhanakan
Contoh struktur JSON untuk chatbot:

[
  {
    "ticker": "AAPL",
    "company": "Apple Inc.",
    "financials": {
      "revenue": {"2023": 383285000000, "2022": 394328000000},
      "net_income": {"2023": 96995000000, "2022": 99803000000},
      "profit_margin": {"2023": 25.3, "2022": 25.3}
    }
  }
]
⚠️ Catatan Penting
Rate Limiting: Script mengikuti aturan SEC (10 requests/detik)
User-Agent: Wajib menggunakan email valid
Data Accuracy: Ekstraksi menggunakan pattern matching, mungkin perlu validasi manual
Storage: File HTML asli disimpan di data/raw/ untuk referensi
👨‍💻 Author
Burhanudin Badiuzaman - Data Analyst

📄 Lisensi
Proyek ini untuk keperluan tugas BCG GenAI Consulting Virtual Internship.


---

## 🚀 **Cara Menjalankan**

### **1. Setup Environment**
```bash
# Buat folder project
mkdir -p ~/projects/SEC-Financial-Scraper
cd ~/projects/SEC-Financial-Scraper

# Buat virtual environment
python3.11 -m venv venv_scraper
source venv_scraper/bin/activate

# Install dependencies
pip install -r requirements.txt

# Buat folder data
mkdir -p data/raw data/processed
2. Update User-Agent
Edit file src/sec_scraper.py baris 16:

self.headers = {
    'User-Agent': 'Burhanudin Badiuzaman burhanudin.era@email.com',  # Ganti dengan email Anda
    ...
}
3. Jalankan Aplikasi
streamlit run src/app.py --server.port 8504
4. Buka Browser
http://localhost:8504