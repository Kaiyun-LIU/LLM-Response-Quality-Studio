from typing import Tuple, Optional, List
import re

VOICE_AGREEMENT_CONSTRAINTS = {
    "passive_voice": {
        "id": "passive_voice",
        "label": {"en": "Passive Voice", "zh": "被动语态"},
        "description": {"en": "Response should use passive voice", "zh": "回复应使用被动语态"},
        "templatePhrase": {"en": "write in passive voice", "zh": "使用被动语态"},
        "patterns": {"en": [r"\bpassive voice\b", r"\buse passive\b", r"\bpassiv(?:e|ize)d?\b"]},
    },
    "active_voice": {
        "id": "active_voice",
        "label": {"en": "Active Voice", "zh": "主动语态"},
        "description": {"en": "Response should use active voice", "zh": "回复应使用主动语态"},
        "templatePhrase": {"en": "write in active voice", "zh": "使用主动语态"},
        "patterns": {"en": [r"\bactive voice\b", r"\buse active\b", r"\bwrite actively\b"]},
    },
    "third_person_agreement": {
        "id": "third_person_agreement",
        "label": {"en": "Third-Person Agreement", "zh": "第三人称一致性"},
        "description": {"en": "Enforce third-person singular subject-verb agreement", "zh": "强制第三人称单数主谓一致"},
        "templatePhrase": {"en": "use third-person singular agreement", "zh": "使用第三人称单数主谓一致"},
        "patterns": {"en": [r"\bthird[- ]person\b", r"\b3rd person\b", r"\bsubject[- ]verb agreement\b"]},
    },
}

IRREGULAR_PARTICIPLES = [
    "built", "done", "made", "seen", "known", "given", "taken", "written",
    "born", "shown", "grown", "drawn", "brought", "bought", "caught",
    "taught", "thought", "told", "won", "sent", "set", "put", "cut",
    "left", "kept", "felt", "heard", "lost", "found", "held",
]
PASSIVE_AUX = ["am", "is", "are", "was", "were", "be", "been", "being", "get", "gets", "got", "getting"]
PRONOUNS_3SG = {"he", "she", "it", "this", "that"}
IRREGULAR_3SG = {"is", "was", "has", "does"}


def get_voice_agreement_constraints_config():
    return {key: {k: v for k, v in val.items() if k != "patterns"} for key, val in VOICE_AGREEMENT_CONSTRAINTS.items()}


def detect_voice_requirement(language: str, prompt_text: str) -> Optional[str]:
    if language != "en":
        return None
    text = (prompt_text or "").lower()
    for pat in VOICE_AGREEMENT_CONSTRAINTS["passive_voice"]["patterns"].get("en", []):
        if re.search(pat, text):
            return "passive"
    for pat in VOICE_AGREEMENT_CONSTRAINTS["active_voice"]["patterns"].get("en", []):
        if re.search(pat, text):
            return "active"
    return None


def detect_agreement_requirement(language: str, prompt_text: str) -> Optional[str]:
    if language != "en":
        return None
    text = (prompt_text or "").lower()
    for pat in VOICE_AGREEMENT_CONSTRAINTS["third_person_agreement"]["patterns"].get("en", []):
        if re.search(pat, text):
            return "third_person_singular"
    return None


def _passive_phrases(text: str) -> List[str]:
    irregular = "|".join(re.escape(w) for w in IRREGULAR_PARTICIPLES)
    pattern = rf"\b({'|'.join(PASSIVE_AUX)})\s+(?:[a-z]+(?:ed|en)\b|{irregular}\b)"
    return [m.group(0) for m in re.finditer(pattern, text, re.IGNORECASE)]


def _sentence_count(text: str) -> int:
    return max(1, len(re.findall(r"[.!?]+", text)))


def _find_agreement_pairs(text: str) -> Tuple[List[str], List[str]]:
    tokens = re.findall(r"[A-Za-z']+", text)
    correct, mismatches = [], []
    for i in range(len(tokens) - 1):
        subj = tokens[i].lower()
        if subj not in PRONOUNS_3SG:
            continue
        verb = tokens[i + 1]
        v_lower = verb.lower()
        if v_lower in IRREGULAR_3SG or v_lower.endswith("s") or v_lower.endswith("es"):
            correct.append(f"{tokens[i]} {verb}")
        else:
            mismatches.append(f"{tokens[i]} {verb}")
    return correct, mismatches


def check_voice(response: str, prompt_text: str = "", language: str = "en", required: Optional[str] = None) -> Tuple[bool, str]:
    if language != "en":
        return False, "Checker 'voice' not implemented for this language."
    if required is None:
        required = detect_voice_requirement(language, prompt_text)
    if required is None:
        return True, "Passed: no explicit voice requirement detected in the prompt."

    text = (response or "").strip()
    passive_hits = _passive_phrases(text)
    passive_ratio = len(passive_hits) / _sentence_count(text)

    if required == "passive":
        if not passive_hits:
            return False, "Failed: expected passive voice (look for 'be + past participle')."
        return True, f"Passed: detected passive constructions ({', '.join(passive_hits[:3])})."
    if required == "active":
        if passive_hits and passive_ratio >= 0.25:
            return False, f"Failed: found passive constructions ({', '.join(passive_hits[:2])}); keep sentences in active voice."
        return True, "Passed: response is predominantly in active voice."
    return False, f"Failed: unsupported voice requirement '{required}'."


def check_agreement(response: str, prompt_text: str = "", language: str = "en", required: Optional[str] = None) -> Tuple[bool, str]:
    if language != "en":
        return False, "Checker 'agreement' not implemented for this language."
    if required is None:
        required = detect_agreement_requirement(language, prompt_text)
    if required is None:
        return True, "Passed: no explicit agreement requirement detected in the prompt."

    correct, mismatches = _find_agreement_pairs((response or "").strip())
    if not correct:
        return False, "Failed: no third-person singular verb forms detected (e.g., 'he walks', 'she does')."
    if mismatches:
        return False, f"Failed: subject–verb agreement issues detected ({', '.join(mismatches[:3])})."
    return True, f"Passed: found third-person singular agreement patterns ({', '.join(correct[:3])})."


def check_voice_en(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_voice(response, prompt_text, "en")

def check_agreement_en(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_agreement(response, prompt_text, "en")
