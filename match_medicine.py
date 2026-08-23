"""
M4 - Matching & Retrieval Module
match_medicine.py

Fuzzy-matches OCR-extracted text against the medicine database
(medicine_db.csv) and retrieves dosage, food timing, and usage info.
"""

import csv
from rapidfuzz import fuzz, process, utils


def load_database(csv_path="medicine_db.csv"):
    """Load the medicine database into a list of dicts."""
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def find_best_match(ocr_text, db_path="medicine_db.csv", score_cutoff=60):
    """
    Compare OCR text against every medicine name in the database using
    fuzzy string matching, and return the best matching record plus a
    confidence score.
    """
    db = load_database(db_path)
    names = [row["medicine_name"] for row in db]

    match = process.extractOne(
        ocr_text, names,
        scorer=fuzz.partial_ratio,
        processor=utils.default_process,
        score_cutoff=score_cutoff
    )

    if match is None:
        return None, 0

    matched_name, score, index = match
    return db[index], score


def find_all_matches(text, db_path="medicine_db.csv", score_cutoff=75):
    """
    Prescriptions usually list several medicines. Scan the OCR'd
    prescription text against every medicine in the database and
    return every medicine whose name appears (fuzzy match) in the
    text, above score_cutoff. Used to build a doctor's "approved list"
    for a given prescription.
    """
    db = load_database(db_path)
    found = []
    seen_names = set()

    for row in db:
        name = row["medicine_name"]
        score = fuzz.partial_ratio(name, text, processor=utils.default_process)
        if score >= score_cutoff and name.lower() not in seen_names:
            found.append({"medicine_name": name, "confidence": round(score)})
            seen_names.add(name.lower())

    return found


def build_info_text(record):
    """Turn a matched medicine record into a readable sentence for TTS."""
    if record is None:
        return "Sorry, the medicine could not be identified. Please try a clearer photo."

    return (
        f"Medicine identified: {record['medicine_name']}. "
        f"Dosage: {record['dosage']}. "
        f"Take {record['food_timing'].lower()}. "
        f"{record['usage_instructions']}"
    )


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python match_medicine.py '<ocr text>'")
    else:
        ocr_text = " ".join(sys.argv[1:])
        record, score = find_best_match(ocr_text)
        print(f"Confidence: {score}")
        print(build_info_text(record))
