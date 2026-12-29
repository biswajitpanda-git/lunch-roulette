import os
import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
DATABASE_URL = os.environ["DATABASE_URL"]

class VoteRequest(BaseModel):
    user_id: int
    restaurant_name: str

@app.get("/health")
def health():
    return {"status": "ok"}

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

    return {"saved": True, "user_id": body.user_id, "restaurant": body.restaurant_name}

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