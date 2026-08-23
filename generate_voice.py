"""
M5 - TTS Module
generate_voice.py

Converts the retrieved medicine info text into speech using gTTS,
supporting Tamil, Hindi, English and other regional languages.
Uses deep-translator to translate the English info text into the
selected language before generating audio.
"""

import os
from gtts import gTTS
from deep_translator import GoogleTranslator

# gTTS language codes for supported languages
LANGUAGE_CODES = {
    "english": "en",
    "tamil": "ta",
    "hindi": "hi",
    "telugu": "te",
    "kannada": "kn",
    "malayalam": "ml",
}


def translate_text(text, target_language="english"):
    """Translate English info text into the target language."""
    lang_code = LANGUAGE_CODES.get(target_language.lower(), "en")
    if lang_code == "en":
        return text
    try:
        return GoogleTranslator(source="en", target=lang_code).translate(text)
    except Exception as e:
        print(f"Translation failed ({e}), falling back to English.")
        return text


def generate_voice(text, language="english", output_path="static/audio/output.mp3"):
    """
    Translate (if needed) and convert text to speech, saving an mp3 file.
    Returns the path to the generated audio file.
    """
    lang_code = LANGUAGE_CODES.get(language.lower(), "en")
    translated_text = translate_text(text, language)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    tts = gTTS(text=translated_text, lang=lang_code)
    tts.save(output_path)

    return output_path, translated_text


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python generate_voice.py '<text>' [language]")
    else:
        text = sys.argv[1]
        lang = sys.argv[2] if len(sys.argv) > 2 else "english"
        path, translated = generate_voice(text, lang)
        print(f"Audio saved to: {path}")
        print(f"Spoken text: {translated}")
