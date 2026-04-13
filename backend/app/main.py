from fastapi import FastAPI

from app.api.router import api_router
from app.core.database import check_database_connection, init_database


app = FastAPI(title="注意力管理助手后端", version="1.0.0")

app.include_router(api_router, prefix="/api")


@app.on_event("startup")
def startup_event():
    check_database_connection()
    init_database()


@app.get("/")
def read_root():
    return {"message": "注意力管理助手后端API"}
