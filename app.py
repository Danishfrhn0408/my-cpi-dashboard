import duckdb
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Malaysia CPI Dashboard", layout="wide")
st.title("Malaysia CPI Dashboard (OpenDOSM)")

@st.cache_data
def load():
    con = duckdb.connect("cpi.duckdb", read_only=True)
    return con.execute("SELECT * FROM cpi").df()

df = load()
all_states = sorted(df.state.unique())
states = st.sidebar.multiselect("Negeri", all_states, default=all_states[:3])
div = st.sidebar.selectbox("Kumpulan (division)", sorted(df.division.unique()))
d0, d1 = st.sidebar.date_input("Tarikh", (df.date.min(), df.date.max()))
f = df[df.state.isin(states) & (df.division == div) & df.date.between(str(d0), str(d1))]

latest = f[f.date == f.date.max()].groupby("state")["index"].mean()
cols = st.columns(max(len(latest), 1))
for c, (s, v) in zip(cols, latest.items()):
    c.metric(s, f"{v:.1f}")

st.plotly_chart(px.line(f, x="date", y="index", color="state", title="Trend CPI"), use_container_width=True)
st.plotly_chart(px.bar(latest.reset_index(), x="state", y="index", title="CPI terkini"), use_container_width=True)
