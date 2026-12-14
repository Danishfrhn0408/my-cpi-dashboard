import sys
import duckdb
import pandas as pd
import requests

URL = "https://api.data.gov.my/opendosm"
DB = "cpi.duckdb"
LOOKUP_URL = "https://storage.dosm.gov.my/dictionaries/mcoicop.parquet"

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

def extract_lookup():
    return pd.read_parquet(LOOKUP_URL)

def mock_lookup():
    return pd.DataFrame({
        "digits":   [1, 2, 2],
        "division": ["overall", "01", "04"],
        "desc_en":  ["All items", "Food & Beverages", "Housing"],
        "desc_bm":  ["Semua item", "Makanan & Minuman", "Perumahan"],
    })

def transform(df):
    print("Kolum diterima:", list(df.columns))
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["index"] = pd.to_numeric(df["index"], errors="coerce")
    return df.dropna(subset=["date", "index"]).drop_duplicates()

def load(df, lookup):
    con = duckdb.connect(DB)
    con.execute("CREATE OR REPLACE TABLE cpi AS SELECT * FROM df")
    con.execute("CREATE OR REPLACE TABLE mcoicop AS SELECT * FROM lookup")
    print("Baris dimuat:", con.execute("SELECT COUNT(*) FROM cpi").fetchone()[0])
    print("Baris lookup:", con.execute("SELECT COUNT(*) FROM mcoicop").fetchone()[0])
    con.close()

if __name__ == "__main__":
    is_mock = "--mock" in sys.argv
    raw = mock() if is_mock else extract()
    lookup = mock_lookup() if is_mock else extract_lookup()
    load(transform(raw), lookup)