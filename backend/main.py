from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

def get_db():
    conn = sqlite3.connect("circles.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
                 CREATE TABLE IF NOT EXISTS circles(
                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                     name TEXT,
                     category TEXT,
                     description TEXT
                     )
                 """)
    count = conn.execute("SELECT COUNT(*) FROM circles").fetchone()[0]
    if count == 0:
        conn.executemany(
                "INSERT INTO circles (name, category) VALUES (?, ?)",
                [
                    ("ロンロック", "音楽"),
                    ("クラッシックギター部", "音楽"),
                    ("サッカー部","スポーツ"),
                    ],
                )
        conn.commit()
        conn.close()

init_db()

class CircleCreate(BaseModel):
    name: str
    category: str
    description: str = ""

app = FastAPI()

circles_data = [
        {"id": 1, "name": "ロンロック", "category": "音楽"},
        {"id": 2, "name": "クラッシックギター部", "category": "音楽"},
        {"id": 3, "name": "サッカー部", "category": "スポーツ"},
        ]

@app.post("/api/circles", status_code=201)
def create_circle(data: CircleCreate):
    conn = get_db()
    cursor = conn.execute(
            "INSERT INTO circles (name, category, description) VALUES (?, ?, ?)",
            (data.name, data.category, data.description),
            )
    new_id = cursor.lastrowid
    conn.commit()
    row = conn.execute(
            "SELECT * FROM circles WHERE id = ?",(new_id,)
            ).fetchone()
    conn.close()
    return dict()

@app.put("/api/circles/{circle_id}")
def update_circle(circle_id: int, data: CircleCreate):
    conn = get_db()
    cursor = conn.execute(
            "UPDATE circles SET name = ?, category = ?, description = ? WHERE id = ?",
            (data.name, data.category, data.description, circle_id),
            )
    updated = cursor.rowcount
    conn.commit()
    if updated == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="見つかりません")
    row = conn.execute("SELECT * FROM circles WHERE id = ?", (circle_id,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/api/circles/{circle_id}")
def delete_circle(circle_id: int):
    conn = get_db()
    cursor = conn.execute(
            "DELETE FROM circles WHERE id = ?",
            (circle_id,),
            )
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="見つかりません")
    return {"message": "削除しました"}


@app.get("/api/circles/{circle_id}")
def get_circle(circle_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM circles WHERE id = ?",(circle_id,),).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="見つかりません")
    return row


@app.get("/api/circles")
def circles(keyword: str = None):
    conn = get_db()
    if keyword is None:
        rows = conn.execute("SELECT * FROM circles").fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM circles WHERE name LIKE ?",
            ("%" + keyword + "%",),
        ).fetchall()
    conn.close()
    return [dict(row) for row in rows]

