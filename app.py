import os
import duckdb
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Malaysia CPI Dashboard", layout="wide")
st.title("Malaysia CPI Dashboard (OpenDOSM)")

if not os.path.exists("cpi.duckdb"):
    try:
        import etl
        etl.load(etl.transform(etl.extract()), etl.extract_lookup())
    except Exception as e:
        st.error(f"Data DOSM tak dapat dimuat sekarang. Sila cuba lagi sebentar. ({e})")
        st.stop()

@st.cache_data
def load():
    con = duckdb.connect("cpi.duckdb", read_only=True)
    return con.execute("""
        SELECT c.*, COALESCE(m.desc_bm, c.division) AS nama_division
        FROM cpi c
        LEFT JOIN mcoicop m
          ON c.division = m.division AND m.digits <= 2
    """).df()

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

st.plotly_chart(px.line(f, x="date", y="index", color="state", title="Trend CPI"), use_container_width=True)
st.plotly_chart(px.bar(latest.reset_index(), x="state", y="index", title="CPI terkini"), use_container_width=True)
st.subheader("Inflasi tahunan (YoY) ikut negeri")
con = duckdb.connect("cpi.duckdb", read_only=True)
yoy = con.execute("""
WITH m AS (SELECT MAX(date) AS d FROM cpi)
SELECT c.state, ROUND((c."index" / p."index" - 1) * 100, 2) AS yoy_pct
FROM cpi c CROSS JOIN m
JOIN cpi p ON p.state = c.state AND p.division = c.division AND p.date = m.d - INTERVAL 12 MONTH
WHERE c.date = m.d AND c.division = ?
ORDER BY yoy_pct DESC
""", [div]).df()
st.plotly_chart(px.bar(yoy, x="state", y="yoy_pct", title="Kenaikan CPI 12 bulan terakhir (%)"), use_container_width=True)
st.dataframe(yoy)