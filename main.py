import os
import secrets
from typing import Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

import db

load_dotenv()

app = FastAPI(title="Lead Tracker API")
db.init_db()


def check_key(x_api_key: str = Header(default="")):
    expected = os.environ.get("API_KEY", "")
    if not expected or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")

class LeadIn(BaseModel):
    name: str = Field(min_length=1)
    message: str = Field(min_length=3)
    classification: Literal["hot", "warm", "cold"]

class StatusIn(BaseModel):
    status: Literal["new", "contacted", "closed"]

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/leads", status_code=201, dependencies=[Depends(check_key)])
def create_lead(lead: LeadIn):
    conn = db.connect()
    cur = conn.execute(
        "INSERT INTO leads (name, message, classification) VALUES (?, ?, ?)",
        (lead.name, lead.message, lead.classification),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/leads", dependencies=[Depends(check_key)])
def list_leads(
    classification: Literal["hot", "warm", "cold"] | None = None,
    status: Literal["new", "contacted", "closed"] | None = None,
    limit: int = Query(20, ge=1, le=100),
):
    sql = "SELECT * FROM leads WHERE 1=1"
    params = []
    if classification:
        sql += " AND classification = ?"
        params.append(classification)
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    conn = db.connect()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/leads/{lead_id}", dependencies=[Depends(check_key)])
def get_lead(lead_id: int):
    conn = db.connect()
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return dict(row)


@app.patch("/leads/{lead_id}", dependencies=[Depends(check_key)])
def update_status(lead_id: int, body: StatusIn):
    conn = db.connect()
    cur = conn.execute("UPDATE leads SET status = ? WHERE id = ?", (body.status, lead_id))
    conn.commit()
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Lead not found")
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/stats", dependencies=[Depends(check_key)])
def stats():
    counts = {"hot": 0, "warm": 0, "cold": 0}
    conn = db.connect()
    for row in conn.execute("SELECT classification, COUNT(*) AS n FROM leads GROUP BY classification"):
        counts[row["classification"]] = row["n"]
    conn.close()
    return {"total": sum(counts.values()), **counts}