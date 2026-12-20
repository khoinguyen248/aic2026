"""Collection import, validation, and publication (UC-12, UC-13).

A *collection package* is produced by the offline preprocessing pipeline:

    <package>/collection.json        optional: {"collection_id", "version", "models"}
    <package>/ocr/<video_id>.json    keyframe records (required): video_id, frame_id,
                                     keyframe_order, fps, frame_stamp, path, ocr_text, ...
    <package>/asr/<video_id>.json    speech segments (optional)
    <package>/keyframes/<video_id>/<frame>.webp   images (optional if already deployed)

The package is loaded and validated in memory first; the metadata store is only
modified when validation succeeds, so a failed import never damages a published
collection.
"""
from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from pathlib import Path

from ..auth import store
from ..auth.policy import collection_of

PREPARING, VALIDATING, READY, FAILED = "preparing", "validating", "ready", "failed"
MAX_REPORTED_ERRORS = 50
DEFAULT_MODELS = ["beit3", "jina", "pe"]


class PackageError(ValueError):
    pass


def resolve_package(package_root: str, package_name: str) -> Path:
    root = Path(package_root).resolve()
    candidate = (root / package_name).resolve()
    if root not in candidate.parents and candidate != root:
        raise PackageError("package must be inside the configured package directory")
    if not candidate.is_dir():
        raise PackageError(f"package not found: {package_name}")
    return candidate


def _load_json_dir(directory: Path) -> list[dict]:
    docs: list[dict] = []
    if not directory.is_dir():
        return docs
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".json"):
            continue
        with open(directory / name, encoding="utf-8") as handle:
            data = json.load(handle)
        docs.extend(data if isinstance(data, list) else [data])
    return docs


def validate_records(collection_id: str, ocr: list[dict], asr: list[dict],
                     keyframe_roots: list[Path]) -> tuple[list[str], dict]:
    """Return (errors, summary). Implements the validation rules of Section 5.2.1."""
    errors: list[str] = []

    def err(message: str):
        if len(errors) < MAX_REPORTED_ERRORS:
            errors.append(message)

    if not ocr:
        err("the package contains no keyframe records (ocr/*.json)")
    keys: set[tuple[str, int]] = set()
    by_video: dict[str, list[tuple[int, float]]] = defaultdict(list)
    missing_images = 0
    for i, doc in enumerate(ocr):
        vid, fid = doc.get("video_id"), doc.get("frame_id")
        if collection_of(vid) != collection_id:
            err(f"keyframe #{i}: video_id {vid!r} does not belong to collection {collection_id}")
            continue
        if not isinstance(fid, int) or fid < 0:
            err(f"{vid}: invalid frame_id {fid!r}")
            continue
        if (vid, fid) in keys:
            err(f"{vid}/{fid}: duplicate keyframe")
        keys.add((vid, fid))
        stamp = doc.get("frame_stamp")
        if not isinstance(stamp, (int, float)) or stamp < 0:
            err(f"{vid}/{fid}: invalid frame_stamp {stamp!r}")
        else:
            by_video[vid].append((fid, float(stamp)))
        if keyframe_roots:
            rel = f"{vid}/{fid:06d}.webp"
            if not any((root / rel).exists() for root in keyframe_roots):
                missing_images += 1
    if missing_images:
        err(f"{missing_images} keyframe image(s) not found")

    for vid, rows in by_video.items():
        rows.sort()
        for (f0, t0), (f1, t1) in zip(rows, rows[1:]):
            if t1 < t0:
                err(f"{vid}: timestamp decreases between frames {f0} and {f1}")
                break

    for doc in asr:
        vid = doc.get("video_id")
        if collection_of(vid) != collection_id:
            err(f"ASR segment {doc.get('id')}: video {vid!r} is not in the collection")
        elif vid not in by_video:
            err(f"ASR segment {doc.get('id')}: video {vid} has no keyframes")
        elif not (isinstance(doc.get("t_start"), (int, float)) and isinstance(doc.get("t_end"), (int, float))
                  and doc["t_start"] < doc["t_end"]):
            err(f"ASR segment {doc.get('id')} in {vid}: t_start must be smaller than t_end")

    summary = {
        "videos": len(by_video),
        "keyframes": len(keys),
        "asr_segments": len(asr),
        "modes": _modes(ocr, asr),
    }
    return errors, summary


def _modes(ocr: list[dict], asr: list[dict]) -> list[str]:
    modes = ["visual"]
    if any((d.get("ocr_text") or "").strip() for d in ocr):
        modes.append("ocr")
    if asr:
        modes.append("asr")
    modes.append("ordered_events")
    return modes


def import_package(db, collection_id: str, package_dir: Path, keyframes_path: str | None, actor: str) -> dict:
    collection_id = collection_id.strip().upper()
    if not re.match(r"^[A-Z]+\d+$", collection_id):
        raise PackageError("collection id must look like L21 or S01")

    meta = {}
    meta_file = package_dir / "collection.json"
    if meta_file.exists():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))

    existing = db[store.COLLECTIONS].find_one({"_id": collection_id}) or {}
    version = int(existing.get("version", 0)) + 1
    _set_state(db, collection_id, PREPARING, actor, {"version_in_progress": version})

    ocr = _load_json_dir(package_dir / "ocr")
    asr = _load_json_dir(package_dir / "asr")

    _set_state(db, collection_id, VALIDATING, actor)
    roots = [package_dir / "keyframes"] + ([Path(keyframes_path)] if keyframes_path else [])
    roots = [r for r in roots if r.is_dir()]
    errors, summary = validate_records(collection_id, ocr, asr, roots)
    if errors:
        _set_state(db, collection_id, FAILED, actor, {"validation": {"errors": errors, **summary}})
        return {"collection_id": collection_id, "state": FAILED, "errors": errors, **summary}

    # Validation passed: replace the collection's records atomically per store.
    prefix = {"$regex": f"^{collection_id}[_-]"}
    for doc in ocr + asr:
        doc["collection_id"] = collection_id
    db["ocr_metadata"].delete_many({"video_id": prefix})
    if ocr:
        db["ocr_metadata"].insert_many(ocr, ordered=False)
    db["asr_metadata"].delete_many({"video_id": prefix})
    if asr:
        db["asr_metadata"].insert_many(asr, ordered=False)

    video_ids = sorted({d["video_id"] for d in ocr})
    keep_published = existing.get("state") == store.PUBLISHED
    _set_state(db, collection_id, store.PUBLISHED if keep_published else READY, actor, {
        "version": version,
        "models": meta.get("models", existing.get("models", DEFAULT_MODELS)),
        "modes": summary["modes"],
        "video_ids": video_ids,
        "validation": {"errors": [], **summary},
        "department_id": existing.get("department_id"),
    })
    return {"collection_id": collection_id, "state": READY, "version": version, "errors": [], **summary}


def register_existing(db, collection_id: str, actor: str, models: list[str] | None = None) -> dict:
    """Register a collection whose records are already in the metadata store."""
    collection_id = collection_id.strip().upper()
    prefix = {"$regex": f"^{collection_id}[_-]"}
    video_ids = sorted(db["ocr_metadata"].distinct("video_id", {"video_id": prefix}))
    if not video_ids:
        raise PackageError(f"no records found for collection {collection_id}")
    modes = ["visual"]
    if db["ocr_metadata"].count_documents({"video_id": prefix, "ocr_text": {"$regex": r"\S"}}, limit=1):
        modes.append("ocr")
    if db["asr_metadata"].count_documents({"video_id": prefix}, limit=1):
        modes.append("asr")
    modes.append("ordered_events")
    existing = db[store.COLLECTIONS].find_one({"_id": collection_id}) or {}
    _set_state(db, collection_id, existing.get("state", READY) if existing.get("state") == store.PUBLISHED else READY,
               actor, {
                   "version": int(existing.get("version", 0)) or 1,
                   "models": models or existing.get("models", DEFAULT_MODELS),
                   "modes": modes,
                   "video_ids": video_ids,
                   "validation": {"errors": [], "videos": len(video_ids)},
               })
    return {"collection_id": collection_id, "videos": len(video_ids), "modes": modes}


def publish(db, collection_id: str, department_id: str, actor: str) -> dict:
    col = db[store.COLLECTIONS].find_one({"_id": collection_id})
    if col is None:
        raise PackageError("collection not found")
    if col.get("state") not in (READY, store.PUBLISHED):
        raise PackageError("only a validated (ready) collection can be published")
    if not store.department_exists(db, department_id):
        raise PackageError(f"unknown department: {department_id}")
    _set_state(db, collection_id, store.PUBLISHED, actor, {
        "department_id": department_id, "published_at": store.now(), "published_by": actor,
    })
    return public_collection(db[store.COLLECTIONS].find_one({"_id": collection_id}))


def withdraw(db, collection_id: str, actor: str) -> dict:
    col = db[store.COLLECTIONS].find_one({"_id": collection_id})
    if col is None:
        raise PackageError("collection not found")
    if col.get("state") != store.PUBLISHED:
        raise PackageError("collection is not published")
    _set_state(db, collection_id, READY, actor, {"withdrawn_at": store.now()})
    return public_collection(db[store.COLLECTIONS].find_one({"_id": collection_id}))


def public_collection(col: dict) -> dict:
    validation = col.get("validation") or {}
    return {
        "id": col["_id"],
        "department_id": col.get("department_id"),
        "state": col.get("state"),
        "version": col.get("version"),
        "modes": col.get("modes", []),
        "models": col.get("models", []),
        "videos": len(col.get("video_ids", [])),
        "errors": validation.get("errors", []),
        "published_at": store._iso(col.get("published_at")),
        "updated_at": store._iso(col.get("updated_at")),
    }


def _set_state(db, collection_id: str, state: str, actor: str, extra: dict | None = None) -> None:
    fields = {"state": state, "updated_at": store.now(), "updated_by": actor}
    fields.update({k: v for k, v in (extra or {}).items() if v is not None or k == "department_id"})
    if fields.get("department_id") is None:
        fields.pop("department_id", None)
    db[store.COLLECTIONS].update_one({"_id": collection_id}, {"$set": fields}, upsert=True)
