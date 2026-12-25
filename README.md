# Malaysia Inflation Tracker

**[English](#english) | [Bahasa Melayu](#bahasa-melayu)**

**Live demo:** https://my-cpi-dashboard-vha8vrhypbqtezkusdyoek.streamlit.app/

![Dashboard](docs/dashboard.png)

![Actual vs forecast](docs/ramalan.png)

```mermaid
flowchart LR
    A[OpenDOSM API] -->|etl.py + Prefect| B[(DuckDB)]
    L[MCOICOP lookup] --> B
    B --> C[dbt models + tests]
    B --> D[Streamlit dashboard]
    B --> E[FastAPI + JWT]
    B --> F[ML: forecast + anomaly]
    F --> D
    F --> E
    B -->|Parquet| G[PySpark]
    B -->|Parquet| H[S3 / Azure Blob / GCS]
```

---

## English

An end-to-end data project on Malaysia's official Consumer Price Index (CPI): 16 states, 14 divisions, January 2010 to November 2026 (45,472 rows). It covers data engineering, SQL analytics, machine learning, an API, containers and cloud storage.

### Features

- **Dashboard (Streamlit):** filter by state, division and date; CPI trend, latest values, 12-month inflation, and actual vs forecast chart. Division names shown in Malay via a LEFT JOIN on the MCOICOP lookup.
- **Automated ETL (Prefect):** downloads OpenDOSM data, retries on failure, runs both downloads in parallel, retrains the ML model, and is scheduled daily at 6:00 AM Malaysia time.
- **Data models and tests (dbt):** `stg_cpi` and `mart_mom`, with `not_null` tests and a custom duplicate-row test.
- **REST API (FastAPI):** `/states`, `/cpi/{state}`, `/predict/{state}`, JWT login and a protected route. Clear 404, 422 and 503 errors.
- **Machine learning (scikit-learn):** next-month CPI forecast and Isolation Forest anomaly detection.
- **Big data (PySpark in Docker):** reads the data from Parquet and aggregates by state.
- **Cloud storage:** the same Parquet file uploaded to AWS S3, Azure Blob Storage and Google Cloud Storage through their Python SDKs (tested on local emulators), plus an AWS Lambda function. Credentials come from environment variables, never from code.

### Key findings

- **Forecasting:** Linear Regression (MAE 0.196) beat the naive "next month = this month" baseline (MAE 0.23). Random Forest lost (MAE 0.523) because CPI keeps rising and tree models cannot predict values above their training range.
- **Data anomaly:** Kedah's Food & Beverages index fell 6.16% in January 2018 and recovered in April 2018, while other states moved between -0.17% and +1.23%. Both a per-group z-score (|z| > 8) and an Isolation Forest flagged it, so it is most likely an issue in the source data. The raw data was kept unchanged.
- **Production bug fixed:** the live app failed after waking up because two sessions opened DuckDB with different configurations. Fixed with `st.cache_resource` and connections that are always closed.

### Tech stack

| Area | Tools |
| --- | --- |
| Language | Python, SQL |
| Data | pandas, DuckDB, Parquet, dbt, PySpark |
| Orchestration | Prefect |
| App and API | Streamlit, Plotly, FastAPI, JWT |
| ML | scikit-learn |
| DevOps | Git, GitHub pull requests, Docker, venv |
| Cloud | AWS S3, Lambda; Azure Blob Storage; Google Cloud Storage (local emulators: Floci, Azurite, fake-gcs-server) |

### Run locally (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python etl.py                       # download data into cpi.duckdb
python ml\train.py                  # train and save the forecast model
python -m streamlit run app.py      # dashboard
python -m uvicorn api:app --reload  # API docs at localhost:8000/docs
```

dbt: `cd dbt` then `dbt run --profiles-dir .` and `dbt test --profiles-dir .`

### Project structure

| Path | Purpose |
| --- | --- |
| `etl.py`, `flow.py` | ETL and Prefect flow |
| `app.py` | Streamlit dashboard |
| `api.py` | FastAPI service |
| `sql/` | SQL analyses (joins, window functions, anomaly checks) |
| `dbt/` | dbt models and tests |
| `ml/` | Forecast and anomaly models |
| `spark/`, `export_parquet.py` | PySpark job and Parquet export |
| `s3_*.py`, `azure_upload.py`, `gcp_upload.py`, `lambda/` | Cloud storage and Lambda |
| `Dockerfile` | Container for the dashboard |

### Limitations

- Monthly data gives about 200 points per state, so the forecast follows recent values and reacts one month late to sudden changes.
- Cloud work was tested on local emulators, not on paid cloud accounts.
- The Prefect schedule only runs while the machine is on.

---

## Bahasa Melayu

Projek data hujung ke hujung menggunakan Indeks Harga Pengguna (IHP/CPI) rasmi Malaysia: 16 negeri, 14 kumpulan barang, Januari 2010 hingga November 2026 (45,472 baris). Ia meliputi kejuruteraan data, analitik SQL, pembelajaran mesin, API, container dan storan cloud.

### Ciri-ciri

- **Dashboard (Streamlit):** tapis ikut negeri, kumpulan dan tarikh; trend CPI, nilai terkini, inflasi 12 bulan, dan carta sebenar vs ramalan. Nama kumpulan dipaparkan dalam BM melalui LEFT JOIN dengan jadual MCOICOP.
- **ETL automatik (Prefect):** muat turun data OpenDOSM, cuba semula bila gagal, jalankan dua muat turun serentak, latih semula model ML, dan dijadualkan setiap hari pukul 6 pagi waktu Malaysia.
- **Model data dan ujian (dbt):** `stg_cpi` dan `mart_mom`, dengan ujian `not_null` dan ujian baris berganda sendiri.
- **REST API (FastAPI):** `/states`, `/cpi/{state}`, `/predict/{state}`, log masuk JWT dan laluan dilindungi. Ralat 404, 422 dan 503 yang jelas.
- **Pembelajaran mesin (scikit-learn):** ramalan CPI bulan depan dan pengesanan anomali Isolation Forest.
- **Big data (PySpark dalam Docker):** baca data dari Parquet dan kira purata ikut negeri.
- **Storan cloud:** fail Parquet yang sama dimuat naik ke AWS S3, Azure Blob Storage dan Google Cloud Storage menggunakan SDK Python masing-masing (diuji atas emulator tempatan), serta satu fungsi AWS Lambda. Kunci diambil dari environment variable, bukan dari kod.

### Dapatan utama

- **Ramalan:** Linear Regression (MAE 0.196) mengalahkan baseline "bulan depan = bulan ni" (MAE 0.23). Random Forest kalah (MAE 0.523) kerana CPI sentiasa naik dan model berasaskan pokok tidak boleh meramal nilai melebihi julat data latihan.
- **Anomali data:** indeks Makanan & Minuman Kedah jatuh 6.16% pada Januari 2018 dan pulih pada April 2018, sedangkan negeri lain hanya bergerak antara -0.17% dan +1.23%. Z-score ikut kumpulan (|z| > 8) dan Isolation Forest kedua-duanya mengesannya, jadi kemungkinan besar ia isu dalam data sumber. Data asal tidak diubah.
- **Bug production dibetulkan:** app live gagal selepas bangun dari tidur kerana dua sesi membuka DuckDB dengan konfigurasi berbeza. Dibetulkan dengan `st.cache_resource` dan sambungan yang sentiasa ditutup.

### Teknologi

| Bidang | Alat |
| --- | --- |
| Bahasa | Python, SQL |
| Data | pandas, DuckDB, Parquet, dbt, PySpark |
| Orkestrasi | Prefect |
| App dan API | Streamlit, Plotly, FastAPI, JWT |
| ML | scikit-learn |
| DevOps | Git, pull request GitHub, Docker, venv |
| Cloud | AWS S3, Lambda; Azure Blob Storage; Google Cloud Storage (emulator tempatan: Floci, Azurite, fake-gcs-server) |

### Cara jalankan (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python etl.py                       # muat turun data ke cpi.duckdb
python ml\train.py                  # latih dan simpan model ramalan
python -m streamlit run app.py      # dashboard
python -m uvicorn api:app --reload  # dokumentasi API di localhost:8000/docs
```

dbt: `cd dbt` kemudian `dbt run --profiles-dir .` dan `dbt test --profiles-dir .`

### Had

- Data bulanan cuma ada sekitar 200 titik bagi setiap negeri, jadi ramalan banyak bergantung pada nilai terkini dan lambat sebulan bila ada perubahan mengejut.
- Kerja cloud diuji atas emulator tempatan, bukan akaun cloud berbayar.
- Jadual Prefect hanya jalan selagi komputer hidup.

---

Data: [OpenDOSM](https://open.dosm.gov.my) (Department of Statistics Malaysia), CC BY 4.0.
