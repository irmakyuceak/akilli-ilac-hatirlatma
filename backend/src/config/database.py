from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ServerSelectionTimeoutError
import os
from pathlib import Path
from dotenv import load_dotenv

# Always load backend/.env explicitly (works reliably with uvicorn --reload on Windows)
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"  # src/config/database.py -> backend/.env
load_dotenv(dotenv_path=ENV_PATH, override=True)

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "med_reminder_db")

class MongoDB:
    client: AsyncIOMotorClient | None = None
    db = None

mongodb = MongoDB()

async def connect_to_mongo():
    try:
        # Optional: fail fast if env is missing/misread
        if not MONGO_URL:
            raise RuntimeError("MONGO_URL is empty. Check backend/.env file.")

        mongodb.client = AsyncIOMotorClient(MONGO_URL)
        mongodb.db = mongodb.client[DB_NAME]

        # ping to verify connectivity
        await mongodb.client.admin.command("ping")
        print(f"✅ Connected to MongoDB: {DB_NAME}")

    except ServerSelectionTimeoutError as e:
        print(f"❌ Could not connect to MongoDB. URL startswith: {str(MONGO_URL)[:25]}... Error: {e}")
        raise
    except Exception as e:
        print(f"❌ MongoDB startup error: {e}")
        raise

async def close_mongo_connection():
    if mongodb.client:
        mongodb.client.close()
        print("✅ MongoDB connection closed")

async def get_database():
    return mongodb.db
    