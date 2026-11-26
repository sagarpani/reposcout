import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from pymongo.database import Database
from pymongo.collection import Collection

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI')

if not MONGODB_URI:
    raise ValueError("MONGODB_URI is missing from environment variables.")

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS = 5000)

def get_database(db_name: str = 'reposcout') -> Database:
    return client[db_name]

def get_collection(
    db: Database,
    collection_name: str
) -> Collection:
    return db[collection_name]

def check_connection() -> None:
    try:
        client.admin.command("ping")
        print("Successfully connected to MongoDB Atlas!")

    except PyMongoError:
        client.close()
        raise

if __name__ == "__main__":
    check_connection()
    db = get_database()
    print(f"Connected to database: {db.name}")

