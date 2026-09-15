import os
import hashlib

from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()

# ============================================================
# MONGODB CONFIGURATION
# ============================================================

MONGODB_URI = os.getenv("MONGODB_URI")

MONGODB_DATABASE = os.getenv(
    "MONGODB_DATABASE",
    "threat_investigator"
)


# ============================================================
# CONNECTION
# ============================================================

client = None
db = None
investigations = None


def connect_to_mongodb():

    global client
    global db
    global investigations

    if not MONGODB_URI:
        raise RuntimeError(
            "MONGODB_URI environment variable is not set."
        )

    client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=5000
    )

    # Test connection
    client.admin.command("ping")

    db = client[MONGODB_DATABASE]

    investigations = db["investigations"]

    print("MongoDB connection successful.")

    return investigations
#============================================================
def build_evidence_integrity(evidence_directory):

    evidence_directory = os.path.abspath(evidence_directory)

    files_to_hash = [
        "scan_result.json",
        "network.json",
        "event_timeline.json",
        "screenshot.png",
        "page.html"
    ]

    evidence = {}

    for filename in files_to_hash:

        file_path = os.path.join(
            evidence_directory,
            filename
        )

        if os.path.exists(file_path):

            evidence[filename] = {
                "path": file_path,
                "sha256": calculate_sha256(file_path)
            }

    return evidence
#============================================================
def calculate_sha256(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as f:

        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()

# ============================================================
# SAVE INVESTIGATION
# ============================================================

def save_investigation(result):

    if investigations is None:
        connect_to_mongodb()

    inserted = investigations.insert_one(result)

    print(
        "Investigation saved to MongoDB."
    )

    print(
        "MongoDB document ID:",
        inserted.inserted_id
    )

    return str(inserted.inserted_id)