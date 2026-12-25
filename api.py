import os
from datetime import datetime, timedelta, timezone

import duckdb
import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

app = FastAPI(title="Malaysia CPI API")

SECRET_KEY = os.environ.get("JWT_SECRET", "dev-secret-tukar-dalam-production")
ALGO = "HS256"
USERS = {"danish": "rahsia123"}  # demo sahaja: projek sebenar guna database + password di-hash
oauth2 = OAuth2PasswordBearer(tokenUrl="login")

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

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if USERS.get(form.username) != form.password:
        raise HTTPException(status_code=401, detail="Username atau password salah")
    exp = datetime.now(timezone.utc) + timedelta(minutes=30)
    token = jwt.encode({"sub": form.username, "exp": exp}, SECRET_KEY, algorithm=ALGO)
    return {"access_token": token, "token_type": "bearer"}

def current_user(token: str = Depends(oauth2)):
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGO])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token tak sah atau dah luput")
    return data["sub"]

@app.get("/secret")
def secret(user: str = Depends(current_user)):
    return {"mesej": f"Hai {user}, kau dah log masuk!"}

# --- ML: ramalan bulan depan ---
import joblib
import pandas as pd

MODEL_PATH = "ml/model.joblib"

@app.get("/predict/{state}")
def predict(state: str):
    if state not in states():
        raise HTTPException(status_code=404, detail=f"Negeri '{state}' tak dijumpai. Guna /states untuk senarai.")
    if not os.path.exists(MODEL_PATH):
        raise HTTPException(status_code=503, detail="Model belum dilatih. Jalankan: python ml/train.py")
    model = joblib.load(MODEL_PATH)
    rows = query(
        "SELECT CAST(date AS DATE), \"index\" FROM cpi "
        "WHERE state = ? AND division = 'overall' ORDER BY date",
        [state],
    )
    v = [r[1] for r in rows]
    X = pd.DataFrame([{"lag1": v[-1], "lag2": v[-2], "lag3": v[-3], "lag12": v[-12]}])
    bulan_terkini = pd.Timestamp(rows[-1][0])
    return {
        "state": state,
        "bulan_terkini": str(bulan_terkini.date()),
        "index_terkini": v[-1],
        "bulan_ramalan": str((bulan_terkini + pd.offsets.MonthBegin(1)).date()),
        "ramalan": round(float(model.predict(X)[0]), 1),
        "model": "LinearRegression (lag 1, 2, 3, 12 bulan)",
    }
