"""
M7 - History Storage Module
history_store.py

Saves every "identify" result (uploaded photo + OCR text + matched
medicine + translated text + audio) to a simple JSON file, so the
second page ("History") can show everything that was ever scanned.

No database server needed -- just a JSON file (history.json) sitting
next to app.py. Good enough for a college project; can be swapped for
SQLite later without changing the routes in app.py.
"""

import json
import os
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_PATH = os.path.join(BASE_DIR, "history.json")

_lock = threading.Lock()


def _read_all():
    if not os.path.exists(HISTORY_PATH):
        return []
    try:
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def add_record(record):
    """Append a new record to history.json (newest first)."""
    with _lock:
        records = _read_all()
        records.insert(0, record)
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    return record


def get_all():
    """Return all saved records, newest first."""
    with _lock:
        return _read_all()


def get_by_id(record_id):
    for r in get_all():
        if r.get("id") == record_id:
            return r
    return None
