from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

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
    new_circle = {
            "id": circles_data[-1]["id"] + 1,
            "name": data.name,
            "category": data.category,
            }
    circles_data.append(new_circle)
    return new_circle

@app.put("/api/circles/{circle_id}")
def update_circle(circle_id: int, data: CircleCreate):
    for circle in circles_data:
        if circle["id"] == circle_id:
            circle["name"] = data.name
            circle["category"] = data.category
            return circle
    raise HTTPException(status_code=404, detail="見つかりません")

@app.delete("/api/circles/{circle_id}")
def delete_circle(circle_id: int):
    for circle in circles_data:
        if circle["id"] == circle_id:
            circles_data.remove(circle)
            return circles_data
    raise HTTPException(status_code=404, detail="見つかりません")

@app.get("/api/hello")
def hello():
    return {"message": "こんにちは"}

@app.get("/api/circles")
def circles(keyword: str = None):
    if keyword is None:
        return circles_data
    result = []
    for circle in circles_data:
        if keyword in circle["name"]:
            result.append(circle)
    return result

@app.get("/api/circles/{circle_id}")
def get_circle(circle_id: int):
    for circle in circles_data:
        if circle["id"] == circle_id:
            return circle
    raise HTTPException(status_code=404, detail="見つかりません")

