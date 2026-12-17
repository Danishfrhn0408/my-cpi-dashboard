\# Malaysia CPI Dashboard
# new dashboard cpi malaysia(l)



Dashboard interaktif untuk lihat Indeks Harga Pengguna (CPI) ikut negeri dan kumpulan barang, guna data terbuka OpenDOSM.



**Live demo:** https://my-cpi-dashboard-vha8vrhypbqtezkusdyoek.streamlit.app/



![Dashboard](screenshots/dashboard1.png)

![YoY](screenshots/dashboard2.png)



\## Tech stack

Python, pandas, DuckDB, Streamlit, Plotly



\## Cara jalankan

&#x20;   pip install -r requirements.txt

&#x20;   python etl.py

&#x20;   streamlit run app.py



\## Data

CPI bulanan 16 negeri x 14 kumpulan, 2010 hingga 2026. Sumber: OpenDOSM (data.gov.my).



\## Apa yang saya belajar

1\. [cth: ETL ringkas: API ke pandas ke DuckDB]

2\. [cth: guna SQL window/join untuk kira inflasi YoY]

3\. [cth: deploy Streamlit dan elak commit fail data besar]

