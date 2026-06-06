from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from database import SessionLocal, engine, create_tables, Meal, Weight
from schemas import MealCreate, MealResponse, WeightCreate, WeightResponse

# テーブル作成
create_tables()

app = FastAPI(title="カロリー記録API", version="1.0.0")

# CORS設定（ブラウザのHTMLアプリから叩けるようにする）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# DBセッション取得
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =====================
#   食事エンドポイント
# =====================

@app.post("/meals", response_model=MealResponse, summary="食事を記録する")
def create_meal(meal: MealCreate, db: Session = Depends(get_db)):
    db_meal = Meal(**meal.model_dump())
    db.add(db_meal)
    db.commit()
    db.refresh(db_meal)
    return db_meal


@app.get("/meals", response_model=List[MealResponse], summary="食事一覧を取得する")
def get_meals(date: str = None, db: Session = Depends(get_db)):
    query = db.query(Meal)
    if date:
        query = query.filter(Meal.date == date)
    return query.order_by(Meal.id.desc()).all()


@app.get("/meals/{meal_id}", response_model=MealResponse, summary="食事を1件取得する")
def get_meal(meal_id: int, db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == meal_id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="記録が見つかりません")
    return meal


@app.delete("/meals/{meal_id}", summary="食事を削除する")
def delete_meal(meal_id: int, db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == meal_id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="記録が見つかりません")
    db.delete(meal)
    db.commit()
    return {"message": f"id={meal_id} を削除しました"}


@app.get("/meals/summary/{date}", summary="指定日の合計カロリーを取得する")
def get_daily_summary(date: str, db: Session = Depends(get_db)):
    meals = db.query(Meal).filter(Meal.date == date).all()
    total = sum(m.calories for m in meals)
    return {
        "date": date,
        "total_calories": round(total, 1),
        "meal_count": len(meals)
    }


# =====================
#   体重エンドポイント
# =====================

@app.post("/weight", response_model=WeightResponse, summary="体重を記録する")
def create_weight(weight: WeightCreate, db: Session = Depends(get_db)):
    # 同じ日付があれば上書き
    existing = db.query(Weight).filter(Weight.date == weight.date).first()
    if existing:
        existing.weight_kg = weight.weight_kg
        db.commit()
        db.refresh(existing)
        return existing
    db_weight = Weight(**weight.model_dump())
    db.add(db_weight)
    db.commit()
    db.refresh(db_weight)
    return db_weight


@app.get("/weight", response_model=List[WeightResponse], summary="体重一覧を取得する")
def get_weights(db: Session = Depends(get_db)):
    return db.query(Weight).order_by(Weight.date.desc()).all()


@app.delete("/weight/{weight_id}", summary="体重記録を削除する")
def delete_weight(weight_id: int, db: Session = Depends(get_db)):
    weight = db.query(Weight).filter(Weight.id == weight_id).first()
    if not weight:
        raise HTTPException(status_code=404, detail="記録が見つかりません")
    db.delete(weight)
    db.commit()
    return {"message": f"id={weight_id} を削除しました"}


# =====================
#   ヘルスチェック
# =====================

@app.get("/", summary="動作確認")
def root():
    return {"status": "ok", "message": "カロリー記録API 稼働中🍱"}
