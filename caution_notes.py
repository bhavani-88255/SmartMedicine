"""
M8 - Doctor Caution Module
caution_notes.py

The app gives GENERAL reference information from a medicine database.
It is not a doctor and cannot know a person's full medical history.
This module builds a short caution sentence that gets appended to the
info text (so it is translated + spoken too), reminding the user to
confirm with a doctor -- especially when they flag something about
their own body/condition that could change the right dosage.
"""

FLAG_LABELS = {
    "pregnant": "you mentioned you are pregnant or breastfeeding",
    "child": "this medicine is for a child",
    "elderly": "you mentioned this is for an elderly person",
    "condition": "you mentioned an existing health condition (like BP, sugar, kidney or liver issues)",
}

GENERAL_CAUTION = (
    "Note: This is general reference information, not a doctor's "
    "prescription. Please confirm with a doctor before taking this medicine."
)


def build_caution_text(flags):
    """
    flags: list of strings from FLAG_LABELS keys (can be empty/None).
    Returns a caution sentence to append to the spoken/displayed info.
    """
    flags = [f for f in (flags or []) if f in FLAG_LABELS]

    if not flags:
        return GENERAL_CAUTION

    reasons = ", and ".join(FLAG_LABELS[f] for f in flags)
    return (
        f"Extra caution: {reasons}. Dosage and safety can be different "
        f"for you, so please consult a doctor before taking this medicine."
    )


def build_prescription_note(matched_medicine, prescribed_names):
    """
    Checks a scanned medicine against the set of medicines the user has
    saved from their doctor's prescriptions (see prescription_store.py),
    and returns (status, note_text).

    status is one of: "match", "not_found", "no_prescriptions", "unidentified"
    """
    if not matched_medicine:
        return "unidentified", ""

    if not prescribed_names:
        return (
            "no_prescriptions",
            "You haven't saved any doctor prescriptions yet. Upload one on "
            "the Prescriptions page so this app can confirm your medicines "
            "against what your doctor actually prescribed."
        )

    if matched_medicine.lower() in prescribed_names:
        return (
            "match",
            f"Good news: {matched_medicine} matches a medicine from your "
            f"saved doctor's prescription. Note: the dosage and days shown "
            f"here are general reference values, not your exact prescription "
            f"-- every person's body is different, so please follow the "
            f"exact amount and number of days your doctor wrote on your "
            f"prescription, shown in the photo below."
        )

    return (
        "not_found",
        f"Warning: {matched_medicine} was not found in any of your saved "
        f"doctor prescriptions. Please confirm with your doctor before "
        f"taking it."
    )
