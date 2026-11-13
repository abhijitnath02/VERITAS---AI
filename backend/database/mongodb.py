import os

import certifi
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "veritas_ai")

if not MONGO_URI:
    raise ValueError("MONGO_URI is not configured in .env")

client = MongoClient(
    MONGO_URI,
    tls=True,
    tlsCAFile=certifi.where()
)

db = client[DATABASE_NAME]

responses_collection = db["responses"]
claims_collection = db["claims"]
evidence_collection = db["evidence"]
reports_collection = db["reports"]


def test_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connected successfully!")
        return True

    except Exception as e:
        print("MongoDB connection failed:", e)
        return False