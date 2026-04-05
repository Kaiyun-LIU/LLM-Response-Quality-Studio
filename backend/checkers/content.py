from typing import Tuple, Dict, Any, List
import re

CONTENT_CONSTRAINTS = {
    "required_keyword": {
        "id": "required_keyword",
        "label": {"en": "Required Keyword", "zh": "必需关键词"},
        "description": {"en": "Response must contain specific keyword", "zh": "回复必须包含特定关键词"},
        "templatePhrase": {"en": "must include the keyword '{keyword}'", "zh": "必须包含关键词'{keyword}'"},
        "hasInput": True,
        "inputType": "text",
        "inputLabel": {"en": "Keyword", "zh": "关键词"},
        "defaultValue": "",
        "patterns": {
            "en": [r"(?:must contain|must include|include|use) the (?:word|keyword)s? ['\"]([^'\"]+)['\"]"],
            "zh": [r"(?<!不能)(?<!不要)(?<!禁止)(?:必须包含|需要包含|包含)(?:词语|关键词|词)?['\"]([^'\"]+)['\"]"],
        },
    },
    "forbidden_keyword": {
        "id": "forbidden_keyword",
        "label": {"en": "Forbidden Keyword", "zh": "禁止关键词"},
        "description": {"en": "Response must NOT contain specific keyword", "zh": "回复不能包含特定关键词"},
        "templatePhrase": {"en": "must not include the keyword '{keyword}'", "zh": "不能包含关键词'{keyword}'"},
        "hasInput": True,
        "inputType": "text",
        "inputLabel": {"en": "Forbidden keyword", "zh": "禁止关键词"},
        "defaultValue": "",
        "patterns": {
            "en": [r"(?:must not contain|must not include|do not use|do not include) the (?:word|keyword)s? ['\"]([^'\"]+)['\"]"],
            "zh": [r"(?:不能包含|不要使用|禁止使用)(?:词语|关键词|词)?['\"]([^'\"]+)['\"]"],
        },
    },
    "keyword_frequency": {
        "id": "keyword_frequency",
        "label": {"en": "Keyword Frequency", "zh": "关键词频率"},
        "description": {"en": "Keyword must appear exact number of times", "zh": "关键词必须出现指定次数"},
        "templatePhrase": {"en": "use the keyword '{keyword}' exactly {count} times", "zh": "关键词'{keyword}'必须出现{count}次"},
        "hasInput": True,
        "inputType": "keyword_count",
        "inputLabel": {"en": "Keyword & Count", "zh": "关键词和次数"},
        "defaultValue": {"keyword": "", "count": 3},
        "patterns": {
            "en": [r"(?:use|include) the (?:word|keyword) ['\"]([^'\"]+)['\"] (?:exactly )?(\d+) times?"],
            "zh": [r"(?<!字母)(?<!字符)['\"]([^'\"]+)['\"](?:这个词)?(?:必须|需要)?出现(?:了)?\s*(\d+)\s*次"],
        },
    },
    "letter_frequency": {
        "id": "letter_frequency",
        "label": {"en": "Letter Frequency", "zh": "字母频率"},
        "description": {"en": "Letter must appear exact number of times", "zh": "字母必须出现指定次数"},
        "templatePhrase": {"en": "use the letter '{letter}' exactly {count} times", "zh": "字母'{letter}'必须出现{count}次"},
        "hasInput": True,
        "inputType": "letter_count",
        "inputLabel": {"en": "Letter & Count", "zh": "字母和次数"},
        "defaultValue": {"letter": "", "count": 5},
        "patterns": {
            "en": [r"(?:use|include) the letter ['\"]([a-zA-Z])['\"] (?:exactly )?(\d+) times?"],
            "zh": [r"(?:字母|字符)['\"]([a-zA-Z])['\"](?:必须|需要)?出现(?:了)?\s*(\d+)\s*次"],
        },
    },
}


def get_content_constraints_config():
    return {
        key: {k: v for k, v in val.items() if k != "patterns"}
        for key, val in CONTENT_CONSTRAINTS.items()
    }


def _match_patterns(text: str, patterns: List[str]) -> List[tuple]:
    results = []
    for pat in patterns:
        for match in re.finditer(pat, text, re.IGNORECASE):
            results.append(match.groups())
    return results


def parse_content_constraints(prompt_text: str, language: str = "en") -> Tuple[Dict[str, Any], bool]:
    constraints: Dict[str, Any] = {"required": [], "forbidden": [], "keyword_counts": {}, "letter_counts": {}}
    has_constraints = False

    if not prompt_text:
        return constraints, False

    text = prompt_text.lower() if language == "en" else prompt_text

    for groups in _match_patterns(text, CONTENT_CONSTRAINTS["required_keyword"]["patterns"].get(language, [])):
        if groups:
            constraints["required"].append(groups[0])
            has_constraints = True

    for groups in _match_patterns(text, CONTENT_CONSTRAINTS["forbidden_keyword"]["patterns"].get(language, [])):
        if groups:
            constraints["forbidden"].append(groups[0])
            has_constraints = True

    for groups in _match_patterns(text, CONTENT_CONSTRAINTS["keyword_frequency"]["patterns"].get(language, [])):
        if len(groups) >= 2:
            constraints["keyword_counts"][groups[0]] = int(groups[1])
            has_constraints = True

    for groups in _match_patterns(text, CONTENT_CONSTRAINTS["letter_frequency"]["patterns"].get(language, [])):
        if len(groups) >= 2:
            constraints["letter_counts"][groups[0]] = int(groups[1])
            has_constraints = True

    return constraints, has_constraints


def _count_word(text: str, word: str, language: str) -> int:
    if language == "zh":
        return text.count(word)
    pattern = r"\b" + re.escape(word) + r"\b"
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


def check_content(response: str, prompt_text: str = "", language: str = "en", constraints: Dict[str, Any] = None) -> Tuple[bool, str]:
    text = (response or "").strip()
    if not text:
        return False, "Failed: response is empty."

    if constraints is None:
        constraints, _ = parse_content_constraints(prompt_text, language)

    errors: List[str] = []

    for word in constraints.get("required", []):
        if _count_word(text, word, language) == 0:
            errors.append(f"缺少必需关键词: '{word}'" if language == "zh" else f"Missing required keyword: '{word}'")

    for word in constraints.get("forbidden", []):
        if _count_word(text, word, language) > 0:
            errors.append(f"包含禁止关键词: '{word}'" if language == "zh" else f"Contains forbidden keyword: '{word}'")

    for word, expected_count in constraints.get("keyword_counts", {}).items():
        actual_count = _count_word(text, word, language)
        if actual_count != expected_count:
            errors.append(f"关键词'{word}'出现{actual_count}次，应为{expected_count}次" if language == "zh"
                          else f"Keyword '{word}' appeared {actual_count} times, expected {expected_count}")

    for letter, expected_count in constraints.get("letter_counts", {}).items():
        actual_count = text.lower().count(letter.lower())
        if actual_count != expected_count:
            errors.append(f"字母'{letter}'出现{actual_count}次，应为{expected_count}次" if language == "zh"
                          else f"Letter '{letter}' appeared {actual_count} times, expected {expected_count}")

    if errors:
        return False, "Failed: " + "; ".join(errors)
    return True, "Passed: response satisfies content constraints."


def check_content_en(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_content(response, prompt_text, "en")

def check_content_zh(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_content(response, prompt_text, "zh")
