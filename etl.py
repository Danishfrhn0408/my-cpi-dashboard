import sys
import duckdb
import pandas as pd
import requests

URL = "https://api.data.gov.my/opendosm"
DB = "cpi.duckdb"

def extract(limit=100000):
    r = requests.get(URL, params={"id": "cpi_state", "limit": limit}, timeout=60)
    r.raise_for_status()
    return pd.DataFrame(r.json())

def mock():
    rows = []
    for s in ["Selangor", "Johor", "Sabah"]:
        for d in pd.date_range("2023-01-01", periods=24, freq="MS"):
            for dv in ["01", "04"]:
                rows.append({"date": d.strftime("%Y-%m-%d"), "state": s, "division": dv, "index": 100 + len(rows) * 0.05})
    return pd.DataFrame(rows)

def transform(df):
    print("Kolum diterima:", list(df.columns))
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["index"] = pd.to_numeric(df["index"], errors="coerce")
    return df.dropna(subset=["date", "index"]).drop_duplicates()

def load(df):
    con = duckdb.connect(DB)
    con.execute("CREATE OR REPLACE TABLE cpi AS SELECT * FROM df")
    print("Baris dimuat:", con.execute("SELECT COUNT(*) FROM cpi").fetchone()[0])
    con.close()

if __name__ == "__main__":
    raw = mock() if "--mock" in sys.argv else extract()
    load(transform(raw))
