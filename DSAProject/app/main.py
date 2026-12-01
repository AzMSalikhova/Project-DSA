from fastapi import FastAPI

from app.init_db import init_db
from app.data_state import load_structures
from app.routers import (
    dashboard_routers,
    search_routers,
    analytics_routers,
    advanced_routers
)

app = FastAPI(title="Airlines Analytics")

init_db()

load_structures()

app.include_router(dashboard_routers.router)
app.include_router(search_routers.router)
app.include_router(analytics_routers.router)
app.include_router(advanced_routers.router)