#IMPORTS
from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.database import create_db_and_tables
from src.routes.product_routes import product_router
from src.seed import seed_initial_data

#APP STARTUP LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    seed_initial_data()
    yield

#FASTAPI APP & ROUTER REGISTRATION
app = FastAPI(
    title="Shop Inventory & Sales Manager",
    description="FastAPI + SQLModel backend for products, stock tracking, and orders",
    lifespan=lifespan
)

#ATTACH ALL PRODUCT
app.include_router(product_router)

#BASIC ROOT ROUTE
@app.get("/")
def home():
    return {"message":"Shop Inventory API is running"}