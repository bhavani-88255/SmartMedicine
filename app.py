"""
app.py

Main Flask application for the Smart Medicine Identification &
Multilingual Voice Assistant.

Flow:
  1. User uploads a photo of the tablet strip and picks a language.
  2. capture_image.py preprocesses the image.
  3. ocr_extract.py extracts text from the image.
  4. match_medicine.py fuzzy-matches the text against medicine_db.csv.
  5. generate_voice.py converts the result into speech in the chosen language.
  6. The result (text + audio) is sent back and played in the browser.
"""

import os
import uuid
from datetime import datetime

from flask import Flask, request, jsonify, render_template

from capture_image import preprocess_image
from ocr_extract import extract_medicine_text
from match_medicine import find_best_match, find_all_matches, build_info_text
from generate_voice import generate_voice, LANGUAGE_CODES
import history_store
import prescription_store
from caution_notes import build_caution_text, build_prescription_note
from ui_speech import get_ui_audio_path, PHRASES

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
AUDIO_DIR = os.path.join(BASE_DIR, "static", "audio")
DB_PATH = os.path.join(BASE_DIR, "medicine_db.csv")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("app.html", languages=list(LANGUAGE_CODES.keys()))


@app.route("/history")
def history_page():
    records = history_store.get_all()
    return render_template(
        "history.html",
        records=records,
        languages=list(LANGUAGE_CODES.keys())
    )


@app.route("/prescriptions")
def prescriptions_page():
    records = prescription_store.get_all()
    return render_template("prescriptions.html", records=records)


@app.route("/prescriptions/upload", methods=["POST"])
def upload_prescription():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]
    ext = os.path.splitext(image_file.filename)[1] or ".jpg"
    unique_id = uuid.uuid4().hex
    raw_path = os.path.join(UPLOAD_DIR, f"presc_{unique_id}{ext}")
    image_file.save(raw_path)

    # Doctor's exact dosage/days, given by a pharmacist/family member --
    # NOT read off the handwriting by OCR (handwriting OCR is unreliable
    # and could speak back a wrong dosage, which is unsafe).
    instructions_text = (request.form.get("instructions_text") or "").strip()

    instructions_audio_url = None
    if "instructions_audio" in request.files and request.files["instructions_audio"].filename:
        audio_file = request.files["instructions_audio"]
        audio_ext = os.path.splitext(audio_file.filename)[1] or ".webm"
        audio_filename = f"instructions_{unique_id}{audio_ext}"
        audio_save_path = os.path.join(AUDIO_DIR, audio_filename)
        audio_file.save(audio_save_path)
        instructions_audio_url = f"/static/audio/{audio_filename}"

    try:
        processed_path = preprocess_image(raw_path)
        ocr_text = extract_medicine_text(processed_path)
        medicines = find_all_matches(ocr_text, db_path=DB_PATH)

        record = {
            "id": unique_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "image_url": f"/static/uploads/{os.path.basename(raw_path)}",
            "ocr_text": ocr_text,
            "medicines": medicines,
            "instructions_text": instructions_text,
            "instructions_audio_url": instructions_audio_url,
        }
        prescription_store.add_prescription(record)
        return jsonify(record)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/prescriptions/<record_id>/delete", methods=["POST"])
def delete_prescription(record_id):
    deleted = prescription_store.delete_prescription(record_id)
    if not deleted:
        return jsonify({"error": "Record not found"}), 404
    return jsonify({"deleted": True})


@app.route("/ui-audio/<phrase_key>/<language>")
def ui_audio(phrase_key, language):
    """
    Tap-to-listen endpoint: returns a cached (or freshly generated) audio
    URL for a fixed UI phrase (instructions / checkbox labels) spoken in
    the requested language, for users who can't read the on-screen text.
    """
    if phrase_key not in PHRASES:
        return jsonify({"error": "Unknown phrase"}), 404
    try:
        audio_path, _ = get_ui_audio_path(phrase_key, language)
        filename = os.path.basename(audio_path)
        return jsonify({"audio_url": f"/static/audio/ui/{filename}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/identify", methods=["POST"])
def identify():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]
    language = request.form.get("language", "english")
    risk_flags = request.form.getlist("risk_flags")

    # Save uploaded image with a unique name
    ext = os.path.splitext(image_file.filename)[1] or ".jpg"
    unique_id = uuid.uuid4().hex
    raw_path = os.path.join(UPLOAD_DIR, f"{unique_id}{ext}")
    image_file.save(raw_path)

    try:
        # 1. Preprocess
        processed_path = preprocess_image(raw_path)

        # 2. OCR
        ocr_text = extract_medicine_text(processed_path)

        # 3. Match against database
        record, score = find_best_match(ocr_text, db_path=DB_PATH)
        info_text = build_info_text(record)
        matched_medicine = record["medicine_name"] if record else None

        # 3a. Check against the user's saved doctor prescriptions
        prescribed_names = prescription_store.all_prescribed_medicine_names()
        prescription_status, prescription_note = build_prescription_note(
            matched_medicine, prescribed_names
        )

        # 3a-ii. If it matched, find the actual prescription photo(s) so the
        # user can see the doctor's exact dosage/day count written on it
        # (the database only has general reference dosage, not the
        # doctor's specific instructions for this person)
        matching_prescriptions = []
        instructions_note = ""
        if prescription_status == "match":
            for p in prescription_store.find_prescriptions_containing(matched_medicine):
                matching_prescriptions.append({
                    "id": p["id"],
                    "image_url": p["image_url"],
                    "timestamp": p["timestamp"],
                    "instructions_text": p.get("instructions_text") or "",
                    "instructions_audio_url": p.get("instructions_audio_url"),
                })
            # Typed instructions are reliable (a person read the prescription
            # and wrote it out) -- so speak them, unlike handwriting OCR
            # which is unreliable and unsafe to read aloud automatically.
            typed_notes = [p["instructions_text"] for p in matching_prescriptions if p["instructions_text"]]
            if typed_notes:
                instructions_note = "Your doctor's instructions: " + " ".join(typed_notes)
            elif not any(p["instructions_audio_url"] for p in matching_prescriptions):
                instructions_note = (
                    "No exact dosage instructions were added for this prescription yet. "
                    "Please ask a pharmacist to confirm the exact dosage."
                )

        # 3b. Doctor-consultation caution note (general, or personalized
        # if the user flagged pregnancy/child/elderly/existing condition)
        caution_text = build_caution_text(risk_flags)
        full_text = f"{info_text} {prescription_note} {instructions_note} {caution_text}".strip()

        # 4. Text-to-speech in selected language (info + prescription check
        # + caution together, so the spoken/translated output includes all)
        audio_filename = f"{unique_id}.mp3"
        audio_path = os.path.join(AUDIO_DIR, audio_filename)
        _, spoken_text = generate_voice(full_text, language, output_path=audio_path)

        result = {
            "id": unique_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "image_url": f"/static/uploads/{os.path.basename(raw_path)}",
            "language": language,
            "risk_flags": risk_flags,
            "ocr_text": ocr_text,
            "matched_medicine": matched_medicine,
            "confidence": score,
            "info_text": full_text,
            "caution_text": caution_text,
            "prescription_status": prescription_status,
            "prescription_note": prescription_note,
            "matching_prescriptions": matching_prescriptions,
            "spoken_text": spoken_text,
            "audio_url": f"/static/audio/{audio_filename}"
        }

        # 5. Save this scan to history.json so it shows up on the History page
        history_store.add_record(result)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history/<record_id>/speak", methods=["POST"])
def speak_in_language(record_id):
    """
    Re-translate + re-speak a previously saved record in a new language,
    without re-running OCR. Used by the History page's language switcher.
    """
    record = history_store.get_by_id(record_id)
    if record is None:
        return jsonify({"error": "Record not found"}), 404

    language = request.form.get("language", "english")
    audio_filename = f"{record_id}_{language}.mp3"
    audio_path = os.path.join(AUDIO_DIR, audio_filename)

    try:
        _, spoken_text = generate_voice(record["info_text"], language, output_path=audio_path)
        return jsonify({
            "spoken_text": spoken_text,
            "audio_url": f"/static/audio/{audio_filename}"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
