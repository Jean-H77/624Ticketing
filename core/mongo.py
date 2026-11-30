import os

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

MONGO_URL = os.getenv("MONGO_URL", "mongodb://127.0.0.1:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "ticketing")

_client: MongoClient | None = None


def get_mongo_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URL)
    return _client


def get_mongo_db() -> Database:
    return get_mongo_client()[MONGO_DB_NAME]


def get_event_content_collection() -> Collection:
    return get_mongo_db()["event_content"]
