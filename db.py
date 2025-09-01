import os
from pymongo import MongoClient
import certifi

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

if not MONGO_URI or not DB_NAME:
    raise RuntimeError("MONGO_URI and DB_NAME must be set as env vars/secrets")

client = MongoClient(
    MONGO_URI,
    tls = True,
    tlsCAFile = certifi.where(),
)

db = client["DB_NAME"]