from typing import Tuple, Dict, Any, List
import re

LENGTH_CONSTRAINTS = {
    "word_count": {
        "id": "word_count",
        "label": {"en": "Word Count", "zh": "字数限制"},
        "description": {"en": "Specify approximate word count", "zh": "指定大约字数"},
        "templatePhrase": {"en": "in approximately {count} words", "zh": "大约{count}字"},
        "hasInput": True,
        "inputType": "number",
        "inputLabel": {"en": "Word count", "zh": "字数"},
        "defaultValue": 50,
        "patterns": {
            "en": {
                "approx": [r"\babout\s+(\d+)\s+words?\b", r"\baround\s+(\d+)\s+words?\b", r"\bapproximately\s+(\d+)\s+words?\b"],
                "exact": [r"\b(?:exactly|in|use)\s+(\d+)\s+words?\b", r"\b(\d+)\s+words?\b"],
                "range": [r"\b(\d+)\s*(?:-|~|–|—|to)\s*(\d+)\s+words?\b", r"\bbetween\s+(\d+)\s+and\s+(\d+)\s+words?\b"],
            },
            "zh": {
                "approx": [r"(\d+)\s*字左右", r"大约\s*(\d+)\s*字", r"约\s*(\d+)\s*字"],
                "range": [r"(\d+)\s*(?:-|~|～|—|–|到)\s*(\d+)\s*字", r"(\d+)\s*至\s*(\d+)\s*字"],
            },
        },
    },
    "sentence_count": {
        "id": "sentence_count",
        "label": {"en": "Sentence Count", "zh": "句子数量"},
        "description": {"en": "Specify exact number of sentences", "zh": "指定句子数量"},
        "templatePhrase": {"en": "in exactly {count} sentences", "zh": "用{count}句话"},
        "hasInput": True,
        "inputType": "number",
        "inputLabel": {"en": "Sentences", "zh": "句数"},
        "defaultValue": 3,
        "patterns": {
            "en": {
                "exact": [r"\b(?:exactly|in|use)\s+(\d+)\s+sentences?\b", r"\b(\d+)\s+sentences?\b"],
                "range": [r"\b(\d+)\s*(?:-|~|–|—|to)\s*(\d+)\s+sentences?\b"],
            },
            "zh": {
                "exact": [r"(\d+)\s*句话", r"(\d+)\s*句"],
            },
        },
    },
    "paragraph_count": {
        "id": "paragraph_count",
        "label": {"en": "Paragraph Count", "zh": "段落数量"},
        "description": {"en": "Specify exact number of paragraphs", "zh": "指定段落数量"},
        "templatePhrase": {"en": "in {count} paragraphs", "zh": "分{count}段"},
        "hasInput": True,
        "inputType": "number",
        "inputLabel": {"en": "Paragraphs", "zh": "段数"},
        "defaultValue": 2,
        "patterns": {
            "en": {
                "exact": [r"\b(?:exactly|in|use)\s+(\d+)\s+paragraphs?\b", r"\b(\d+)\s+paragraphs?\b"],
                "range": [r"\b(\d+)\s*(?:-|~|–|—|to)\s*(\d+)\s+paragraphs?\b"],
            },
            "zh": {
                "exact": [r"(\d+)\s*段落", r"(\d+)\s*段"],
            },
        },
    },
    "min_words": {
        "id": "min_words",
        "label": {"en": "Minimum Words", "zh": "最少字数"},
        "description": {"en": "Set minimum word count", "zh": "设置最少字数"},
        "templatePhrase": {"en": "with at least {count} words", "zh": "至少{count}字"},
        "hasInput": True,
        "inputType": "number",
        "inputLabel": {"en": "Min words", "zh": "最少字数"},
        "defaultValue": 20,
        "patterns": {
            "en": {"min": [r"\b(?:at\s+least|no\s+less\s+than)\s+(\d+)\s+words?\b", r"\bminimum\s+(?:of\s+)?(\d+)\s+words?\b"]},
            "zh": {"min": [r"至少\s*(\d+)\s*字", r"不少于\s*(\d+)\s*字"]},
        },
    },
    "max_words": {
        "id": "max_words",
        "label": {"en": "Maximum Words", "zh": "最多字数"},
        "description": {"en": "Set maximum word count", "zh": "设置最多字数"},
        "templatePhrase": {"en": "with no more than {count} words", "zh": "不超过{count}字"},
        "hasInput": True,
        "inputType": "number",
        "inputLabel": {"en": "Max words", "zh": "最多字数"},
        "defaultValue": 100,
        "patterns": {
            "en": {"max": [r"\b(?:at\s+most|no\s+more\s+than|within)\s+(\d+)\s+words?\b", r"\bup\s+to\s+(\d+)\s+words?\b"]},
            "zh": {"max": [r"最多\s*(\d+)\s*字", r"不超过\s*(\d+)\s*字", r"(\d+)\s*字以内"]},
        },
    },
}


def get_length_constraints_config():
    return {
        key: {k: v for k, v in val.items() if k != "patterns"}
        for key, val in LENGTH_CONSTRAINTS.items()
    }


def _count_words_en(text: str) -> int:
    return len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text))

def _count_chars_zh(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))

def _count_sentences_en(text: str) -> int:
    return len(re.findall(r"[.!?]+", text))

def _count_sentences_zh(text: str) -> int:
    return len(re.findall(r"[。！？]+", text))

def _count_paragraphs(text: str) -> int:
    blocks = [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    return max(1, len(blocks)) if text.strip() else 0


def _match_pattern(text: str, patterns: List[str]) -> tuple:
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m, m.groups()
    return None, None


def parse_length_constraints(prompt_text: str, language: str = "en") -> Tuple[Dict[str, Any], bool]:
    constraints: Dict[str, Any] = {}
    has_constraints = False

    if not prompt_text:
        return constraints, False

    text = prompt_text.lower() if language == "en" else prompt_text

    wc = LENGTH_CONSTRAINTS["word_count"]["patterns"].get(language, {})
    if "range" in wc:
        m, groups = _match_pattern(text, wc["range"])
        if m and len(groups) >= 2:
            constraints["min_words" if language == "en" else "min_chars"] = int(groups[0])
            constraints["max_words" if language == "en" else "max_chars"] = int(groups[1])
            has_constraints = True
    if not has_constraints and "approx" in wc:
        m, groups = _match_pattern(text, wc["approx"])
        if m:
            val = int(groups[0])
            delta = max(10, int(val * 0.15))
            key = "words" if language == "en" else "chars"
            constraints[f"min_{key}"] = max(1, val - delta)
            constraints[f"max_{key}"] = val + delta
            has_constraints = True
    if not has_constraints and "exact" in wc:
        m, groups = _match_pattern(text, wc["exact"])
        if m:
            val = int(groups[0])
            key = "words" if language == "en" else "chars"
            constraints[f"min_{key}"] = val
            constraints[f"max_{key}"] = val
            has_constraints = True

    mw = LENGTH_CONSTRAINTS["min_words"]["patterns"].get(language, {})
    if "min" in mw:
        m, groups = _match_pattern(text, mw["min"])
        if m:
            constraints["min_words" if language == "en" else "min_chars"] = int(groups[0])
            has_constraints = True

    xw = LENGTH_CONSTRAINTS["max_words"]["patterns"].get(language, {})
    if "max" in xw:
        m, groups = _match_pattern(text, xw["max"])
        if m:
            constraints["max_words" if language == "en" else "max_chars"] = int(groups[0])
            has_constraints = True

    sc = LENGTH_CONSTRAINTS["sentence_count"]["patterns"].get(language, {})
    if "range" in sc:
        m, groups = _match_pattern(text, sc["range"])
        if m and len(groups) >= 2:
            constraints["min_sentences"] = int(groups[0])
            constraints["max_sentences"] = int(groups[1])
            has_constraints = True
    if "min_sentences" not in constraints and "exact" in sc:
        m, groups = _match_pattern(text, sc["exact"])
        if m:
            val = int(groups[0])
            constraints["min_sentences"] = val
            constraints["max_sentences"] = val
            has_constraints = True

    pc = LENGTH_CONSTRAINTS["paragraph_count"]["patterns"].get(language, {})
    if "range" in pc:
        m, groups = _match_pattern(text, pc["range"])
        if m and len(groups) >= 2:
            constraints["min_paragraphs"] = int(groups[0])
            constraints["max_paragraphs"] = int(groups[1])
            has_constraints = True
    if "min_paragraphs" not in constraints and "exact" in pc:
        m, groups = _match_pattern(text, pc["exact"])
        if m:
            val = int(groups[0])
            constraints["min_paragraphs"] = val
            constraints["max_paragraphs"] = val
            has_constraints = True

    return constraints, has_constraints


def check_length(response: str, prompt_text: str = "", language: str = "en", constraints: Dict[str, Any] = None) -> Tuple[bool, str]:
    text = (response or "").strip()
    if not text:
        return False, "Failed: response is empty."

    if constraints is None:
        constraints, _ = parse_length_constraints(prompt_text, language)

    errors: List[str] = []

    if language == "zh":
        char_count = _count_chars_zh(text)
        sentence_count = _count_sentences_zh(text)
        if "min_chars" in constraints and char_count < constraints["min_chars"]:
            errors.append(f"字数({char_count})低于最少要求({constraints['min_chars']})")
        if "max_chars" in constraints and char_count > constraints["max_chars"]:
            errors.append(f"字数({char_count})超过最多限制({constraints['max_chars']})")
    else:
        word_count = _count_words_en(text)
        sentence_count = _count_sentences_en(text)
        if "min_words" in constraints and word_count < constraints["min_words"]:
            errors.append(f"Word count ({word_count}) below minimum ({constraints['min_words']})")
        if "max_words" in constraints and word_count > constraints["max_words"]:
            errors.append(f"Word count ({word_count}) exceeds maximum ({constraints['max_words']})")

    paragraph_count = _count_paragraphs(text)

    if "min_sentences" in constraints and sentence_count < constraints["min_sentences"]:
        errors.append(f"Sentence count ({sentence_count}) below minimum ({constraints['min_sentences']})" if language == "en"
                      else f"句子数({sentence_count})低于最少要求({constraints['min_sentences']})")
    if "max_sentences" in constraints and sentence_count > constraints["max_sentences"]:
        errors.append(f"Sentence count ({sentence_count}) exceeds maximum ({constraints['max_sentences']})" if language == "en"
                      else f"句子数({sentence_count})超过最多限制({constraints['max_sentences']})")

    if "min_paragraphs" in constraints and paragraph_count < constraints["min_paragraphs"]:
        errors.append(f"Paragraph count ({paragraph_count}) below minimum ({constraints['min_paragraphs']})" if language == "en"
                      else f"段落数({paragraph_count})低于最少要求({constraints['min_paragraphs']})")
    if "max_paragraphs" in constraints and paragraph_count > constraints["max_paragraphs"]:
        errors.append(f"Paragraph count ({paragraph_count}) exceeds maximum ({constraints['max_paragraphs']})" if language == "en"
                      else f"段落数({paragraph_count})超过最多限制({constraints['max_paragraphs']})")

    if errors:
        return False, "Failed: " + "; ".join(errors)
    return True, "Passed: response satisfies length constraints."


def check_length_en(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_length(response, prompt_text, "en")

def check_length_zh(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    return check_length(response, prompt_text, "zh")
