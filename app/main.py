from fastapi import FastAPI, HTTPException

from app.db import get_conn

app = FastAPI(title="Widget Platform API", version="0.1")


@app.get("/health", tags=["meta"], summary="Liveness and database check")
def health():
    try:
        conn = get_conn()
        try:
            conn.execute("SELECT 1")
        finally:
            conn.close()
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "ok", "database": "up"}