import uvicorn
from fastapi import FastAPI

import admin_router, auth_router, courier_router, tracking_router, user_router, warehouse_router
from database.db import Base, engine
from order_router import router as order_router


app = FastAPI(title="Projekt Backend API")

# Routerek becsatolása
app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(order_router)
app.include_router(courier_router.router)
app.include_router(warehouse_router.router)
app.include_router(admin_router.router)
app.include_router(tracking_router.router)

@app.get("/")
def root():
    return {"status": "ok", "message": "API fut!"}

def run():
    # Itt is fontos a "src.main:app", különben az uvicorn nem találja meg a main.py-t!
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    run()