import os
import duckdb
import plotly.express as px
import streamlit as st

DB = "cpi.duckdb"

st.set_page_config(page_title="Malaysia CPI Dashboard", layout="wide")
st.title("Malaysia CPI Dashboard (OpenDOSM)")


@st.cache_resource
def ensure_data():
    # Jalan SEKALI sahaja untuk semua pengguna (Streamlit kunci fungsi ni)
    if not os.path.exists(DB):
        import etl
        etl.load(etl.transform(etl.extract()), etl.extract_lookup())
    return True


def q(sql, params=None):
    # Buka, guna, terus tutup sambungan supaya tak bertembung
    con = duckdb.connect(DB, read_only=True)
    try:
        return con.execute(sql, params or []).df()
    finally:
        con.close()


try:
    ensure_data()
except Exception as e:
    st.error(f"Data DOSM tak dapat dimuat sekarang. Sila cuba lagi sebentar. ({e})")
    st.stop()


@st.cache_data
def load():
    return q("""
        SELECT c.*, COALESCE(m.desc_bm, c.division) AS nama_division
        FROM cpi c
        LEFT JOIN mcoicop m
          ON c.division = m.division AND m.digits <= 2
    """)


df = load()
all_states = sorted(df.state.unique())
states = st.sidebar.multiselect("Negeri", all_states, default=all_states[:3])
nama = dict(zip(df.division, df.nama_division))
div = st.sidebar.selectbox("Kumpulan (division)", sorted(df.division.unique()), format_func=lambda k: nama[k])
mn, mx = df.date.min().date(), df.date.max().date()
rng = st.sidebar.date_input("Tarikh", (mn, mx), min_value=mn, max_value=mx)
d0, d1 = rng if len(rng) == 2 else (mn, mx)
f = df[df.state.isin(states) & (df.division == div) & df.date.between(str(d0), str(d1))]
latest = f[f.date == f.date.max()].groupby("state")["index"].mean()
cols = st.columns(max(len(latest), 1))
for c, (s, v) in zip(cols, latest.items()):
    c.metric(s, f"{v:.1f}")

st.plotly_chart(px.line(f, x="date", y="index", color="state", title="Trend CPI"), width="stretch")
st.plotly_chart(px.bar(latest.reset_index(), x="state", y="index", title="CPI terkini"), width="stretch")
st.subheader("Inflasi tahunan (YoY) ikut negeri")
yoy = q("""
WITH m AS (SELECT MAX(date) AS d FROM cpi)
SELECT c.state, ROUND((c."index" / p."index" - 1) * 100, 2) AS yoy_pct
FROM cpi c CROSS JOIN m
JOIN cpi p ON p.state = c.state AND p.division = c.division AND p.date = m.d - INTERVAL 12 MONTH
WHERE c.date = m.d AND c.division = ?
ORDER BY yoy_pct DESC
""", [div])
st.plotly_chart(px.bar(yoy, x="state", y="yoy_pct", title="Kenaikan CPI 12 bulan terakhir (%)"), width="stretch")
st.dataframe(yoy)

# --- ML: sebenar vs ramalan ---
from sklearn.linear_model import LinearRegression

st.subheader("Ramalan ML: sebenar vs ramalan (CPI overall)")
FEATURES = ["lag1", "lag2", "lag3", "lag12"]
ov = df[df.division == "overall"][["date", "state", "index"]].sort_values(["state", "date"]).copy()
for n in [1, 2, 3, 12]:
    ov[f"lag{n}"] = ov.groupby("state")["index"].shift(n)
ov = ov.dropna()
latih = ov[ov.date < "2025-01-01"]
model = LinearRegression().fit(latih[FEATURES], latih["index"])
ov["ramalan"] = model.predict(ov[FEATURES])
uji = ov[ov.state.isin(states) & (ov.date >= "2025-01-01")]
panjang = uji.melt(id_vars=["date", "state"], value_vars=["index", "ramalan"], var_name="jenis", value_name="nilai")
st.plotly_chart(
    px.line(panjang, x="date", y="nilai", color="state", line_dash="jenis",
            title="Garis penuh = sebenar, garis putus = ramalan model"),
    width="stretch",
)
mae = (uji["index"] - uji["ramalan"]).abs().mean()
st.caption(f"Model dilatih atas data 2010-2024 sahaja, kemudian diuji atas 2025-2026. "
           f"MAE untuk negeri dipilih: {mae:.2f} mata index.")
