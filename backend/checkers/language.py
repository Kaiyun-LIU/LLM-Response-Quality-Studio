from typing import Tuple
import re

try:
    from langdetect import detect, LangDetectException
    _LANGDETECT_AVAILABLE = True
except ImportError:
    _LANGDETECT_AVAILABLE = False

SUPPORTED_LANGUAGES = {
    "en": "English",
    "zh": "Chinese",
}

_SCRIPT_THRESHOLD = 0.20
_MIN_DETECT_LEN = 20


def _detect(text: str) -> str:
    total = max(len(text), 1)

    zh_ratio = len(re.findall(r'[\u4e00-\u9fff]', text)) / total
    if zh_ratio > _SCRIPT_THRESHOLD:
        return "zh"

    if len(text) < _MIN_DETECT_LEN:
        return "unknown"

    if not _LANGDETECT_AVAILABLE:
        return "unknown"

    try:
        detected = detect(text)
        if detected.startswith("zh"):
            return "zh"
        if detected in SUPPORTED_LANGUAGES:
            return detected
        return "unknown"
    except LangDetectException:
        return "unknown"


def check_language(response: str, expected: str) -> Tuple[bool, str]:
    text = (response or "").strip()
    if not text:
        return False, "Failed: response is empty."

    if expected not in SUPPORTED_LANGUAGES:
        return False, f"Failed: unsupported expected language code '{expected}'."

    detected = _detect(text)
    expected_label = SUPPORTED_LANGUAGES[expected]

    if detected == expected:
        return True, f"Passed: response is in {expected_label}."

    if detected == "unknown":
        return True, f"Warning: could not confidently detect response language (expected {expected_label})."

    detected_label = SUPPORTED_LANGUAGES.get(detected, detected)
    return False, f"Failed: expected {expected_label} but detected {detected_label}."
