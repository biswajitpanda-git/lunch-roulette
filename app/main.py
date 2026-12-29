import os
import uuid
import psycopg
import redis
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()
DATABASE_URL = os.environ["DATABASE_URL"]
REDIS_URL = os.environ["REDIS_URL"]
INSTANCE_ID = os.environ.get("INSTANCE_ID", "api")

r = redis.from_url(REDIS_URL, decode_responses=True)

class LoginRequest(BaseModel):
    user_id: int

class VoteRequest(BaseModel):
    user_id: int
    restaurant_name: str

@app.get("/health")
def health():
    return {"status": "ok", "instance": INSTANCE_ID}

@app.post("/auth/login")
def login(body: LoginRequest):
    session_id = uuid.uuid4().hex
    r.setex(f"session:{session_id}", 86400, str(body.user_id))
    return {"session_id": session_id, "user_id": body.user_id}

@app.get("/auth/me")
def me(x_session_id: str | None = Header(default=None)):
    if not x_session_id:
        raise HTTPException(status_code=401, detail="Missing X-Session-Id header")
    user_id = r.get(f"session:{x_session_id}")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return {"user_id": int(user_id), "served_by": INSTANCE_ID}

@app.put("/rounds/{round_id}/vote")
def vote(round_id: int, body: VoteRequest):
    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute("SELECT status FROM rounds WHERE id = %s", (round_id,)).fetchone()
        if not row or row[0] != "open":
            raise HTTPException(status_code=409, detail="Round is closed")

        conn.execute(
            """
            INSERT INTO votes (round_id, user_id, restaurant_name)
            VALUES (%s, %s, %s)
            ON CONFLICT (round_id, user_id)
            DO UPDATE SET restaurant_name = EXCLUDED.restaurant_name
            """,
            (round_id, body.user_id, body.restaurant_name),
        )
        conn.commit()

    return {
        "saved": True,
        "user_id": body.user_id,
        "restaurant": body.restaurant_name,
        "served_by": INSTANCE_ID,
    }

@app.get("/rounds/{round_id}/results")
def results(round_id: int):
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            """
            SELECT restaurant_name, COUNT(*) AS total
            FROM votes
            WHERE round_id = %s
            GROUP BY restaurant_name
            ORDER BY total DESC
            """,
            (round_id,),
        ).fetchall()

    return [{"restaurant": r[0], "votes": r[1]} for r in rows]