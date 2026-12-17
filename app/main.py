from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.v1.auth import router as auth_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
from app.api.v1.user import router as user_router
from app.db.session import create_indexes


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_indexes()
    yield


app = FastAPI(
    title="E-Commerce Order Management API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(products_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "Welcome to E-Commerce Order Management API!"}