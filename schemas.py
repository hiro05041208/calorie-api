from pydantic import BaseModel
from typing import Optional


# --- 食事 ---
class MealCreate(BaseModel):
    date: str           # "2024-06-07"
    meal_type: str      # 朝食 / 昼食 / 夕食 / 間食
    food_name: str
    amount: float
    unit: str
    calories: float


class MealResponse(MealCreate):
    id: int

    class Config:
        from_attributes = True


# --- 体重 ---
class WeightCreate(BaseModel):
    date: str       # "2024-06-07"
    weight_kg: float


class WeightResponse(WeightCreate):
    id: int

    class Config:
        from_attributes = True
