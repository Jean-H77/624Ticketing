from fastapi import APIRouter
from . import users, auth, analytics, orders

api_router = APIRouter()

api_router.include_router(users.router)
api_router.include_router(auth.router)
api_router.include_router(analytics.router)
api_router.include_router(orders.router)