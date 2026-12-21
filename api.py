import duckdb
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Malaysia CPI API")

def query(sql, params=None):
    con = duckdb.connect("cpi.duckdb", read_only=True)
    rows = con.execute(sql, params or []).fetchall()
    con.close()
    return rows

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/states")
def states():
    return [r[0] for r in query("SELECT DISTINCT state FROM cpi ORDER BY state")]

@app.get("/cpi/{state}")
def cpi_state(state: str, division: str = "overall", limit: int = 12):
    if state not in states():
        raise HTTPException(status_code=404, detail=f"Negeri '{state}' tak dijumpai. Guna /states untuk senarai.")
    rows = query(
        "SELECT CAST(date AS DATE), \"index\" FROM cpi "
        "WHERE state = ? AND division = ? ORDER BY date DESC LIMIT ?",
        [state, division, limit],
    )
    return [{"date": str(d), "index": i} for d, i in rows]
