"""
M9 - UI Speech Cache Module
ui_speech.py

The people this app is built for often cannot read -- so buttons,
checkboxes, and instructions can't rely on text alone. This module
pre-defines the app's instructions and checkbox labels in English,
translates + speaks them (via generate_voice, same as the medicine
results) into whichever language the user has selected, and caches
the audio on disk so a tap-to-listen speaker icon is instant after
the first time.
"""

import os
from generate_voice import generate_voice

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_AUDIO_DIR = os.path.join(BASE_DIR, "static", "audio", "ui")
os.makedirs(UI_AUDIO_DIR, exist_ok=True)

# Fixed English source text for every "tap the speaker to listen" phrase
# in the UI. Add new entries here if you add more speaker icons.
PHRASES = {
    "instructions": (
        "Welcome to Smart Medicine Assistant. Take a clear photo of your "
        "tablet strip. Choose your language. Then press Identify Medicine. "
        "You will hear the medicine name, dosage, and when to take it, "
        "spoken out loud in your language."
    ),
    "flag_pregnant": "Tap this if you are pregnant or breastfeeding.",
    "flag_child": "Tap this if this medicine is for a child.",
    "flag_elderly": "Tap this if this medicine is for an elderly person.",
    "flag_condition": (
        "Tap this if you have an existing health condition, like blood "
        "pressure, sugar, kidney or liver problems."
    ),
}


def get_ui_audio_path(phrase_key, language):
    """
    Returns (audio_path, was_cached) for the given UI phrase in the given
    language. Generates + caches it on first request; every request after
    that just reuses the cached file (fast, and doesn't waste TTS calls).
    """
    if phrase_key not in PHRASES:
        raise ValueError(f"Unknown phrase_key: {phrase_key}")

    filename = f"{phrase_key}_{language}.mp3"
    audio_path = os.path.join(UI_AUDIO_DIR, filename)

    if os.path.exists(audio_path):
        return audio_path, True

    generate_voice(PHRASES[phrase_key], language, output_path=audio_path)
    return audio_path, False
