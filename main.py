from fastapi import FastAPI

from api.v1.router import api_router
from core.database import Base, engine
from seed import seed_database

seed_database(reset=True)
#Base.metadata.drop_all(engine)
#Base.metadata.create_all(engine)

app = FastAPI(
    title="624Ticketing API",
    version="1.0.0"
)

app.include_router(
    api_router,
    prefix="/api/v1"
)

