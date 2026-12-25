import duckdb
from sklearn.ensemble import IsolationForest

con = duckdb.connect("cpi.duckdb", read_only=True)
df = con.execute("""
    WITH l AS (
        SELECT date, state, division, "index",
            LAG("index") OVER (PARTITION BY state, division ORDER BY date) AS lepas
        FROM cpi
    )
    SELECT CAST(date AS DATE) AS date, state, division,
        ("index" - lepas) / lepas * 100 AS pct
    FROM l WHERE lepas IS NOT NULL
""").df()
con.close()

model = IsolationForest(contamination=0.01, random_state=42)
df["anomali"] = model.fit_predict(df[["pct"]]) == -1
df["skor"] = model.score_samples(df[["pct"]])

print("Jumlah baris:", len(df), "| Dikesan anomali:", int(df["anomali"].sum()))
print("\n5 paling luar biasa:")
print(df.nsmallest(5, "skor")[["date", "state", "division", "pct"]].round({"pct": 2}).to_string(index=False))

kedah = df[(df["state"] == "Kedah") & (df["division"] == "01") & (df["date"].astype(str).isin(["2018-01-01", "2018-04-01"]))]
print("\nKedah makanan Jan & Apr 2018:")
print(kedah[["date", "pct", "anomali"]].round({"pct": 2}).to_string(index=False))
