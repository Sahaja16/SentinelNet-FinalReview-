"""
SentinelNet Persistence Layer — MongoDB Connection via PyMongo
"""
import pymongo
from pymongo.collection import Collection
from pymongo.database import Database
from typing import Optional

from app.config import MONGODB_URI, MONGODB_DATABASE
from app.utils.logger import logger

_mongo_client: Optional[pymongo.MongoClient] = None

def get_client() -> pymongo.MongoClient:
    """Returns a singleton PyMongo MongoClient."""
    global _mongo_client
    if _mongo_client is None:
        logger.info(f"Connecting to MongoDB at {MONGODB_URI.split('@')[-1] if '@' in MONGODB_URI else MONGODB_URI}...")
        _mongo_client = pymongo.MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000
        )
    return _mongo_client

def get_db() -> Database:
    """Returns the threat_investigator Database object."""
    client = get_client()
    return client[MONGODB_DATABASE]

def get_investigations_collection() -> Collection:
    """Returns the 'investigations' collection."""
    db = get_db()
    return db["investigations"]

def get_url_cache_collection() -> Collection:
    """Returns the 'url_scan_cache' collection."""
    db = get_db()
    return db["url_scan_cache"]

def init_db():
    """Ensures collections and indexes exist in MongoDB."""
    try:
        col = get_investigations_collection()
        col.create_index([("scan_id", pymongo.ASCENDING)], unique=True)
        col.create_index([("created_at", pymongo.DESCENDING)])
        col.create_index([("status", pymongo.ASCENDING)])
        col.create_index([("decision_agent.final_decision", pymongo.ASCENDING)])

        # URL Scan Cache collection indexes
        cache_col = get_url_cache_collection()
        cache_col.create_index([("url_hash", pymongo.ASCENDING)], unique=True)
        cache_col.create_index([("expires_at", pymongo.ASCENDING)], expireAfterSeconds=0)
        cache_col.create_index([("normalized_url", pymongo.ASCENDING)])
        cache_col.create_index([("scanned_at", pymongo.DESCENDING)])

        logger.info(f"MongoDB initialized: database '{MONGODB_DATABASE}', collections 'investigations' & 'url_scan_cache' indexed.")
    except Exception as e:
        logger.warning(f"MongoDB init_db encountered an issue: {e}")

def check_db_health() -> bool:
    """Performs a lightweight ping check to verify database connectivity."""
    try:
        db = get_db()
        db.command("ping")
        return True
    except Exception as e:
        logger.error(f"MongoDB health check failed: {e}")
        return False

