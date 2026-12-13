"""Seed departments, collections, and demo accounts for the access-control layer.

Run from the host after the metadata has been imported (Mongo in Docker on localhost):

    $env:MONGO_SEARCH_URI="mongodb://<user>:<password>@localhost:27017/?authSource=admin&directConnection=true"
    python backendAIC2025/scripts/seed_access.py

What it does (idempotent):
1. creates the departments of the evaluation archive;
2. registers every collection found in the metadata store and publishes it to the
   department in COLLECTION_DEPARTMENT;
3. creates four demo accounts (one per role / scope) with random passwords, written to
   ``scripts/demo_accounts.local.json`` (git-ignored). Existing accounts are kept.
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
from pathlib import Path

from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.auth import store  # noqa: E402
from app.auth.security import hash_password  # noqa: E402
from app.services import collection_service as cs  # noqa: E402

DEPARTMENTS = {
    "news": ("News", "Daily news bulletins and social reports"),
    "sports": ("Sports", "Sports coverage and commentary"),
    "education": ("Education", "Educational and exam-revision programmes"),
    "lifestyle": ("Lifestyle & Entertainment", "Cooking, culture, and festival programmes"),
    "documentary": ("Documentary", "Nature, travel, and regional documentaries"),
}

COLLECTION_DEPARTMENT = {
    "L21": "news", "L22": "news", "L30": "news",
    "L23": "sports",
    "L25": "education",
    "L24": "lifestyle", "L26": "lifestyle",
    "L27": "documentary", "L28": "documentary", "L29": "documentary",
}

COLLECTION_MODELS: dict[str, list[str]] = {}

DEMO_ACCOUNTS = [
    # username, display name, role, departments
    ("admin", "System Administrator", "administrator", []),
    ("archive.manager", "Archive Manager", "archive_manager", ["news", "sports", "documentary"]),
    ("news.editor", "News Editor", "department_user", ["news"]),
    ("sports.editor", "Sports Editor", "department_user", ["sports"]),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--uri", default=os.getenv("MONGO_SEARCH_URI"))
    parser.add_argument("--db", default=os.getenv("MONGO_SEARCH_DB", "aic2026"))
    parser.add_argument("--accounts-file", default=str(ROOT / "scripts" / "demo_accounts.local.json"))
    args = parser.parse_args()
    if not args.uri:
        sys.exit("MONGO_SEARCH_URI is not set")

    db = MongoClient(args.uri, serverSelectionTimeoutMS=5000)[args.db]
    store.ensure_indexes(db)

    for dep_id, (name, description) in DEPARTMENTS.items():
        db[store.DEPARTMENTS].update_one(
            {"_id": dep_id},
            {"$set": {"name": name, "description": description}, "$setOnInsert": {"created_at": store.now()}},
            upsert=True,
        )
    print(f"[departments] {len(DEPARTMENTS)} ensured")

    found = sorted({v.split("_")[0].split("-")[0] for v in db["ocr_metadata"].distinct("video_id")})
    for col_id in found:
        dep = COLLECTION_DEPARTMENT.get(col_id)
        try:
            info = cs.register_existing(db, col_id, "seed", COLLECTION_MODELS.get(col_id))
        except cs.PackageError as exc:
            print(f"[collection] {col_id}: skipped ({exc})")
            continue
        if dep:
            cs.publish(db, col_id, dep, "seed")
            print(f"[collection] {col_id}: {info['videos']} videos, modes={info['modes']} -> {dep}")
        else:
            print(f"[collection] {col_id}: registered but not published (no department mapping)")

    created = {}
    for username, display, role, departments in DEMO_ACCOUNTS:
        if store.find_user(db, username):
            print(f"[user] {username}: exists, unchanged")
            continue
        password = secrets.token_urlsafe(12)
        db[store.USERS].insert_one({
            "username": username, "display_name": display, "password_hash": hash_password(password),
            "role": role, "status": store.ACTIVE, "created_at": store.now(), "created_by": "seed",
        })
        store.set_grants(db, username, departments, "seed")
        created[username] = {"password": password, "role": role, "departments": departments}
        print(f"[user] {username}: created ({role}, {departments or 'no departments'})")

    if created:
        path = Path(args.accounts_file)
        previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        previous.update(created)
        path.write_text(json.dumps(previous, indent=2), encoding="utf-8")
        print(f"[user] demo credentials written to {path} (git-ignored; do not commit)")


if __name__ == "__main__":
    main()
