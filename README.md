# Smart Medicine Identification & Multilingual Voice Assistant

Using OCR, Medicine Database and Text-to-Speech Technology.

## What it does
This is a 3-page website:

**Page 1 — Scan Medicine (`/`)**
1. Upload a photo of a tablet strip and pick a language.
2. `capture_image.py` preprocesses the image (denoise, contrast, threshold).
3. `ocr_extract.py` reads the text off the strip using Tesseract OCR.
4. `match_medicine.py` fuzzy-matches the text against `medicine_db.csv`
   to find the medicine, dosage, food timing, and usage instructions.
5. The scanned medicine is checked against your saved doctor
   prescriptions (see Page 2) — ✅ match, ⚠️ not on any prescription,
   or ℹ️ no prescriptions saved yet.
6. `generate_voice.py` translates everything (info + prescription check
   + caution) and speaks it out loud in Tamil, Hindi, English, Telugu,
   Kannada, or Malayalam using gTTS. The translated **text** is also
   shown on screen (not just audio), so it works for people who can
   read their own language even if they can't read the tablet's
   printed name.
7. The result is saved automatically (see Page 3).
8. You can change the language on the same result and it re-translates
   + re-speaks instantly, without re-uploading the photo.

**Page 2 — My Prescriptions (`/prescriptions`)**
- Upload a photo of the prescription your doctor actually gave you.
- `match_medicine.py`'s `find_all_matches()` reads every medicine name
  off the prescription (there are usually several) and saves them.
- Every future scan on Page 1 is checked against this list — the app
  verifies against what the doctor prescribed, instead of replacing
  the doctor's judgement.
- Backed by `prescription_store.py` → `prescriptions.json`.
- **Important:** the medicine database only has *general* reference
  dosage (e.g. "1 tablet twice a day"). Every person's body is
  different, and a doctor may prescribe a different amount or number
  of days for a specific patient. So when a scan matches a saved
  prescription, the app shows the **actual prescription photo**
  alongside the result and tells the user to follow the exact dosage
  written on it — not just the general database value.
- **Doctor's handwriting is not OCR'd for dosage.** Handwriting OCR is
  unreliable, and speaking back a wrongly-read dosage would be unsafe.
  Instead, when uploading a prescription you can optionally:
  - **Type** the exact instructions (a pharmacist or family member
    reads the handwriting once and types it in), or
  - **Record a short voice note** (🎤 button, browser microphone) —
    useful for someone who also can't type, or wants to literally
    repeat what the doctor said.
  - Typed instructions get translated and spoken automatically like
    the rest of the result. Recorded instructions are played back
    exactly as recorded (no translation, since it's already a human
    voice). If neither is added, the app tells the user to confirm
    the exact dosage with a pharmacist.

**Page 3 — History (`/history`)**
- Shows every tablet ever scanned: photo, medicine name, confidence,
  translated details, prescription-match status, and an audio player.
- Each saved entry also has its own language switcher, so a family
  member can revisit an old scan and hear it in a *different*
  language later (e.g. scanned in Tamil, replay in Hindi).
- Backed by `history_store.py`, which saves records to `history.json`
  (a simple JSON file — no database setup needed).

**Doctor-consultation caution (`caution_notes.py`)**
- Every result — spoken, translated, and shown on screen — ends with a
  caution line reminding the user this is *general reference info, not
  a doctor's prescription*.
- On Page 1 you can optionally tick boxes (pregnant/breastfeeding,
  child, elderly, existing condition). If ticked, the caution becomes
  specific to that: *"Dosage and safety can be different for you,
  please consult a doctor."*
- A **"Find a Doctor Near You"** button (opens Google Maps) sits right
  next to the caution box.

**Tap-to-listen for people who can't read (`ui_speech.py`)**
- The people this app is for often can't read tablet names *or*
  on-screen instructions. So every checkbox and the instructions text
  also have a 🔊 speaker icon next to them.
- Tapping 🔊 plays that label spoken out loud in whichever language is
  currently selected (using the same translate + `generate_voice`
  pipeline as the medicine results).
- Audio is generated once per phrase-per-language and cached in
  `static/audio/ui/`, so repeat taps are instant.

`app.py` (Flask) + `templates/base.html`, `templates/app.html`,
`templates/prescriptions.html`, `templates/history.html` tie it all
together with a shared nav bar across all three pages.

## Setup (run these once)

### 1. Install Tesseract OCR (system-level, required by pytesseract)

**Windows:** download and install from
https://github.com/UB-Mannheim/tesseract/wiki, then add the install
folder to your PATH (or set `pytesseract.pytesseract.tesseract_cmd`
in `ocr_extract.py` to the full path of `tesseract.exe`).

**Mac:**
```
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```
sudo apt-get install tesseract-ocr
```

### 2. Create a virtual environment and install Python packages
```
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

## Run the project
```
python app.py
```
Then open your browser at: **http://127.0.0.1:5000**

- **Scan Medicine** (home page): upload a tablet strip photo, choose a
  language, and click "Identify Medicine". You'll see the translated
  details on screen plus a play button for the spoken audio.
- **My Prescriptions** (nav bar link, or **http://127.0.0.1:5000/prescriptions**):
  upload a photo of your doctor's prescription first, so scans on the
  home page can be checked against it.
- **History** (nav bar link, or **http://127.0.0.1:5000/history**):
  every past scan, with its own language switcher and audio player.

> Note: `gTTS` and `deep-translator` need an active internet connection
> at runtime (they call Google's translate/TTS services). OCR, matching,
> and the web app itself work fully offline once Tesseract is installed.

## Project Structure
```
smart_medicine_project/
├── app.py                 # Flask app - routes for all pages
├── capture_image.py       # M1 - Image preprocessing
├── ocr_extract.py         # M2 - OCR text extraction
├── medicine_db.csv        # M3 - Medicine database
├── match_medicine.py      # M4 - Fuzzy matching & retrieval (single + multi-medicine)
├── generate_voice.py      # M5 - Multilingual TTS
├── history_store.py       # M7 - Saves each scan to history.json
├── history.json           # auto-created on first scan
├── prescription_store.py  # M10 - Saves doctor prescriptions to prescriptions.json
├── prescriptions.json     # auto-created on first prescription upload
├── caution_notes.py       # M8 - Doctor-consultation + prescription-match notes
├── ui_speech.py            # M9 - Tap-to-listen UI audio cache
├── templates/
│   ├── base.html          # M6 - Shared layout + nav bar
│   ├── app.html           # Page 1 - Scan Medicine
│   ├── prescriptions.html # Page 2 - My Prescriptions
│   └── history.html       # Page 3 - History
├── static/
│   ├── uploads/           # uploaded tablet + prescription photos (auto-created)
│   └── audio/
│       ├── (medicine result audio, auto-created)
│       └── ui/             # cached tap-to-listen audio (auto-created)
├── requirements.txt
└── README.md
```

## Adding more medicines
Just add new rows to `medicine_db.csv` in the same format:
```
medicine_name,dosage,food_timing,usage_instructions
```

## Troubleshooting
- **"tesseract is not installed or it's not in your PATH"** → install
  Tesseract using the steps above, and on Windows point
  `pytesseract.pytesseract.tesseract_cmd` to `tesseract.exe`.
- **Low OCR accuracy** → use a clear, well-lit, close-up photo of the
  tablet strip; avoid blur and glare.
- **No audio generated** → check your internet connection (gTTS needs it).
