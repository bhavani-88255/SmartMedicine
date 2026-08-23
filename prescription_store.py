"""
M10 - Prescription Store Module
prescription_store.py

Saves doctor-prescribed medicine lists (photo of the prescription slip
+ the medicines OCR/matched from it), so that later, when the user
scans a tablet strip, the app can check: "is this tablet actually on
a prescription my doctor gave me?" This keeps the app in the role of
an assistant that verifies against the doctor's own instructions,
rather than replacing the doctor's judgement.

Same simple JSON-file pattern as history_store.py -- no database
server needed for a college project.
"""

import json
import os
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRESCRIPTIONS_PATH = os.path.join(BASE_DIR, "prescriptions.json")

_lock = threading.Lock()


def _read_all():
    if not os.path.exists(PRESCRIPTIONS_PATH):
        return []
    try:
        with open(PRESCRIPTIONS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def add_prescription(record):
    """Append a new prescription record (newest first)."""
    with _lock:
        records = _read_all()
        records.insert(0, record)
        with open(PRESCRIPTIONS_PATH, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    return record


def get_all():
    """Return all saved prescriptions, newest first."""
    with _lock:
        return _read_all()


def get_by_id(record_id):
    for r in get_all():
        if r.get("id") == record_id:
            return r
    return None


def delete_prescription(record_id):
    with _lock:
        records = _read_all()
        remaining = [r for r in records if r.get("id") != record_id]
        deleted = len(remaining) != len(records)
        with open(PRESCRIPTIONS_PATH, "w", encoding="utf-8") as f:
            json.dump(remaining, f, ensure_ascii=False, indent=2)
    return deleted


def all_prescribed_medicine_names():
    """
    Flat, lowercased set of every medicine name across every saved
    prescription -- used to quickly check if a scanned tablet is on
    ANY current prescription.
    """
    names = set()
    for record in get_all():
        for med in record.get("medicines", []):
            names.add(med["medicine_name"].lower())
    return names


def find_prescriptions_containing(medicine_name):
    """
    Returns the saved prescription record(s) that list this medicine
    (newest first), so the app can show the user their actual
    prescription photo -- with the doctor's exact dosage/day count --
    next to the general reference info.
    """
    if not medicine_name:
        return []
    target = medicine_name.lower()
    matches = []
    for record in get_all():
        for med in record.get("medicines", []):
            if med["medicine_name"].lower() == target:
                matches.append(record)
                break
    return matches
