import os
from motor.motor_asyncio import AsyncIOMotorClient


MONGODB_URI = "mongodb+srv://aabdelgaber0028:Y5dUdc2r2ogEdTyF@cluster0.kkmdorv.mongodb.net/"
DB_NAME = "leaves-poc"

_client: AsyncIOMotorClient | None = None

def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(MONGODB_URI, uuidRepresentation="standard")
    return _client

def get_db():
    return get_client()[DB_NAME]

def get_leaves_col():
    return get_db()["leaves"]
