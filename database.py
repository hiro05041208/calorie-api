from sqlalchemy import create_engine, Column, Integer, Float, String, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import date

DATABASE_URL = "sqlite:///./calorie.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True)       # 例: "2024-06-07"
    meal_type = Column(String)              # 朝食 / 昼食 / 夕食 / 間食
    food_name = Column(String)              # 食品名
    amount = Column(Float)                  # 量
    unit = Column(String)                   # g / ml など
    calories = Column(Float)                # カロリー


class Weight(Base):
    __tablename__ = "weights"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, unique=True, index=True)  # 1日1件
    weight_kg = Column(Float)                        # 体重 (kg)


def create_tables():
    Base.metadata.create_all(bind=engine)
