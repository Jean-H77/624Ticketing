from fastapi import APIRouter
from . import (
    admin,
    users,
    auth,
    analytics,
    orders,
    content,
    events,
    trending,
    performance,
)

api_router = APIRouter()

api_router.include_router(users.router)
api_router.include_router(auth.router)
api_router.include_router(admin.router)
api_router.include_router(analytics.router)
api_router.include_router(orders.router)
api_router.include_router(events.router)
api_router.include_router(content.router)
api_router.include_router(trending.router)
api_router.include_router(performance.router)