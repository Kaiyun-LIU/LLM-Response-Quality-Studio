from typing import List, Tuple
from .continents import check_continents_en, check_continents_zh
from .tense import check_tense, detect_tense_requirement
from .length import check_length, check_length_en, check_length_zh, parse_length_constraints
from .content import check_content, check_content_en, check_content_zh, parse_content_constraints
from .voice_agreement import check_voice, check_agreement
from .language import check_language

def _tense_en(response, prompt_text=""):
    return check_tense(response, prompt_text, "en")

def _tense_zh(response, prompt_text=""):
    return check_tense(response, prompt_text, "zh")

CHECKERS = {
    "continents": {"en": check_continents_en, "zh": check_continents_zh},
    "tense": {"en": _tense_en, "zh": _tense_zh},
    "length": {"en": check_length_en, "zh": check_length_zh},
    "content": {"en": check_content_en, "zh": check_content_zh},
}


def get_checker(task: str, language: str):
    if language == "undef":
        return None
    return CHECKERS.get(task, {}).get(language)


def run_required_rules(
    prompt_text: str,
    language: str,
    response: str,
    structured_constraints: dict = None,
) -> List[Tuple[str, bool, str]]:
    results: List[Tuple[str, bool, str]] = []

    if structured_constraints:
        if "tense" in structured_constraints:
            passed, message = check_tense(response, "", language, required=structured_constraints["tense"])
            results.append(("tense", passed, message))

        if "length" in structured_constraints:
            passed, message = check_length(response, "", language, constraints=structured_constraints["length"])
            results.append(("length", passed, message))

        if "content" in structured_constraints:
            passed, message = check_content(response, "", language, constraints=structured_constraints["content"])
            results.append(("content", passed, message))

        if "voice_agreement" in structured_constraints:
            va = structured_constraints["voice_agreement"]
            if "voice" in va:
                passed, message = check_voice(response, "", language, required=va["voice"])
                results.append(("voice", passed, message))
            if "agreement" in va:
                passed, message = check_agreement(response, "", language, required=va["agreement"])
                results.append(("agreement", passed, message))

        if "language" in structured_constraints:
            passed, message = check_language(response, structured_constraints["language"])
            results.append(("language", passed, message))

        return results

    constraints, has_constraints = parse_length_constraints(prompt_text, language)
    content_constraints, has_content = parse_content_constraints(prompt_text, language)

    rules = []
    if detect_tense_requirement(language, prompt_text):
        rules.append("tense")
    if has_constraints:
        rules.append("length")
    if has_content:
        rules.append("content")

    for rule in rules:
        if rule == "tense":
            required = detect_tense_requirement(language, prompt_text)
            passed, message = check_tense(response, prompt_text, language, required=required)
        elif rule == "length":
            passed, message = check_length(response, prompt_text, language, constraints=constraints)
        elif rule == "content":
            passed, message = check_content(response, prompt_text, language, constraints=content_constraints)
        else:
            checker = get_checker(rule, language)
            if checker is None:
                passed, message = False, f"Checker '{rule}' not available for language '{language}'."
            else:
                passed, message = checker(response, prompt_text)
        results.append((rule, passed, message))

    return results
