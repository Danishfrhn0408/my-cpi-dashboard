import duckdb
import pandas as pd

con = duckdb.connect("cpi.duckdb", read_only=True)
df = con.execute("""
    SELECT date, state, "index" AS idx
    FROM cpi
    WHERE division = 'overall'
    ORDER BY state, date
""").df()
con.close()
df["date"] = pd.to_datetime(df["date"])

# Petunjuk (features): index bulan-bulan lepas, untuk setiap negeri
for n in [1, 2, 3, 12]:
    df[f"lag{n}"] = df.groupby("state")["idx"].shift(n)
df = df.dropna()

train = df[df["date"] < "2025-01-01"]
test = df[df["date"] >= "2025-01-01"]
print("Baris train:", len(train), "| Baris test:", len(test))

# Baseline: "bulan depan = bulan ni"
mae_baseline = (test["idx"] - test["lag1"]).abs().mean()
print("MAE baseline:", round(mae_baseline, 3))

# Model ML
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

FEATURES = ["lag1", "lag2", "lag3", "lag12"]
models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=200, random_state=42),
}
for name, model in models.items():
    model.fit(train[FEATURES], train["idx"])
    pred = model.predict(test[FEATURES])
    mae = mean_absolute_error(test["idx"], pred)
    status = "MENANG" if mae < mae_baseline else "KALAH"
    print(f"MAE {name}: {mae:.3f} ({status} lawan baseline)")

# Latih semula Linear Regression guna SEMUA data, kemudian ramal bulan depan
import joblib

final = LinearRegression().fit(df[FEATURES], df["idx"])
joblib.dump(final, "ml/model.joblib")
print("Model disimpan: ml/model.joblib")

con = duckdb.connect("cpi.duckdb", read_only=True)
full = con.execute("""
    SELECT date, state, "index" AS idx FROM cpi
    WHERE division = 'overall' ORDER BY state, date
""").df()
con.close()

rows = []
for state, g in full.groupby("state"):
    v = g["idx"].tolist()
    rows.append({"state": state, "lag1": v[-1], "lag2": v[-2], "lag3": v[-3], "lag12": v[-12]})
nxt = pd.DataFrame(rows)
nxt["ramalan"] = final.predict(nxt[FEATURES]).round(1)
print(nxt[["state", "lag1", "ramalan"]].sort_values("ramalan", ascending=False).to_string(index=False))
