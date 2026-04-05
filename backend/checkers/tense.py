from typing import Tuple, Optional, List, Dict
import re

TENSE_CONSTRAINTS = {
    "simple_past": {
        "id": "simple_past",
        "label": {"en": "Simple Past", "zh": "一般过去时"},
        "description": {"en": "Response should be written in simple past tense", "zh": "回复应使用一般过去时"},
        "templatePhrase": {"en": "write in simple past tense", "zh": "使用一般过去时"},
        "patterns": {
            "en": [r"\bsimple past\b", r"\bpast simple\b", r"\bpast tense\b"],
            "zh": [r"一般过去时", r"过去时", r"过去式"],
        },
    },
    "simple_present": {
        "id": "simple_present",
        "label": {"en": "Simple Present", "zh": "一般现在时"},
        "description": {"en": "Response should be written in simple present tense", "zh": "回复应使用一般现在时"},
        "templatePhrase": {"en": "write in simple present tense", "zh": "使用一般现在时"},
        "patterns": {
            "en": [r"\bsimple present\b", r"\bpresent simple\b"],
            "zh": [r"一般现在时", r"现在时"],
        },
    },
    "simple_future": {
        "id": "simple_future",
        "label": {"en": "Simple Future", "zh": "一般将来时"},
        "description": {"en": "Response should be written in simple future tense", "zh": "回复应使用一般将来时"},
        "templatePhrase": {"en": "write in future tense", "zh": "使用将来时"},
        "patterns": {
            "en": [r"\bfuture tense\b", r"\bsimple future\b", r"\bfuture simple\b"],
            "zh": [r"将来时", r"未来时", r"将来式"],
        },
    },
    "present_perfect": {
        "id": "present_perfect",
        "label": {"en": "Present Perfect", "zh": "现在完成时"},
        "description": {"en": "Response should use present perfect tense", "zh": "回复应使用现在完成时"},
        "templatePhrase": {"en": "write in present perfect tense", "zh": "使用现在完成时"},
        "patterns": {
            "en": [r"\bpresent perfect\b", r"\bperfect tense\b"],
            "zh": [r"现在完成时", r"完成时", r"完成式"],
        },
    },
    "past_perfect": {
        "id": "past_perfect",
        "label": {"en": "Past Perfect", "zh": "过去完成时"},
        "description": {"en": "Response should use past perfect tense", "zh": "回复应使用过去完成时"},
        "templatePhrase": {"en": "write in past perfect tense", "zh": "使用过去完成时"},
        "patterns": {
            "en": [r"\bpast perfect\b"],
            "zh": [r"过去完成时"],
        },
    },
    "present_continuous": {
        "id": "present_continuous",
        "label": {"en": "Present Continuous", "zh": "现在进行时"},
        "description": {"en": "Response should use present continuous tense", "zh": "回复应使用现在进行时"},
        "templatePhrase": {"en": "write in present continuous tense", "zh": "使用现在进行时"},
        "patterns": {
            "en": [r"\bpresent continuous\b", r"\bpresent progressive\b"],
            "zh": [r"现在进行时", r"进行时", r"进行式"],
        },
    },
    "past_continuous": {
        "id": "past_continuous",
        "label": {"en": "Past Continuous", "zh": "过去进行时"},
        "description": {"en": "Response should use past continuous tense", "zh": "回复应使用过去进行时"},
        "templatePhrase": {"en": "write in past continuous tense", "zh": "使用过去进行时"},
        "patterns": {
            "en": [r"\bpast continuous\b", r"\bpast progressive\b"],
            "zh": [r"过去进行时"],
        },
    },
}

IRREGULAR_PARTICIPLES = [
    "been", "gone", "done", "seen", "known", "given", "taken", "written", "made",
    "said", "come", "become", "run", "eaten", "drunk", "flown", "swum", "spoken",
    "driven", "read", "left", "felt", "bought", "brought", "thought", "taught"
]

IRREGULAR_PAST = [
    "was", "were", "did", "had", "went", "saw", "took", "made", "came", "said",
    "got", "gave", "found", "knew", "thought", "told", "became", "left", "felt",
    "put", "kept", "let", "ran", "brought", "began", "held", "wrote", "stood",
    "heard", "met", "paid", "sat", "spoke", "lay", "led", "read", "grew"
]

ZH_MARKERS = {
    "past": ["了", "过", "已经", "曾经", "刚刚", "以前"],
    "progressive": ["正在", "在", "正"],
    "future": ["将", "会", "将要", "准备", "马上", "即将"],
}


def get_tense_constraints_config():
    return {
        key: {k: v for k, v in val.items() if k != "patterns"}
        for key, val in TENSE_CONSTRAINTS.items()
    }


def detect_tense_requirement(language: str, prompt_text: str) -> Optional[str]:
    if not prompt_text:
        return None
    text = prompt_text.lower() if language == "en" else prompt_text
    for tense_id, config in TENSE_CONSTRAINTS.items():
        patterns = config["patterns"].get(language, config["patterns"].get("en", []))
        for pat in patterns:
            if re.search(pat, text, re.IGNORECASE):
                return tense_id
    return None


def _has_past_participle(text: str) -> bool:
    if re.search(r"\b\w+ed\b", text):
        return True
    return any(re.search(rf"\b{re.escape(w)}\b", text) for w in IRREGULAR_PARTICIPLES)


def _has_irregular_past(text: str) -> bool:
    return any(re.search(rf"\b{re.escape(w)}\b", text) for w in IRREGULAR_PAST)


def _has_simple_present(text: str) -> bool:
    return bool(
        re.search(r"\b(he|she|it)\s+\w+(s|es)\b", text, re.IGNORECASE) or
        re.search(r"\b(i|you|we|they)\s+\w+\b", text, re.IGNORECASE) or
        re.search(r"\b(am|is|are|do|does)\b", text, re.IGNORECASE)
    )


def _check_english(response: str, required: str) -> Tuple[bool, str]:
    text = response.strip()
    features = {
        "future": bool(re.search(r"\bwill\b|\bgoing to\b", text, re.IGNORECASE)),
        "present_cont": bool(re.search(r"\b(am|is|are)\b\s+\w+ing\b", text, re.IGNORECASE)),
        "past_cont": bool(re.search(r"\b(was|were)\b\s+\w+ing\b", text, re.IGNORECASE)),
        "present_perf": bool(re.search(r"\b(has|have)\b\s+\w+", text, re.IGNORECASE)) and _has_past_participle(text),
        "past_perf": bool(re.search(r"\bhad\b\s+\w+", text, re.IGNORECASE)) and _has_past_participle(text),
        "simple_past": bool(re.search(r"\b(was|were|did)\b", text, re.IGNORECASE) or re.search(r"\b\w+ed\b", text) or _has_irregular_past(text.lower())),
        "simple_present": _has_simple_present(text),
    }

    rules = {
        "simple_past": (["simple_past"], ["present_perf", "past_perf", "future"], "Missing simple past markers.", "Conflicting tense found."),
        "present_perfect": (["present_perf"], ["past_perf", "future"], "Missing 'has/have + past participle'.", "Conflicting tense found."),
        "past_perfect": (["past_perf"], ["future"], "Missing 'had + past participle'.", "Conflicting tense found."),
        "present_continuous": (["present_cont"], ["past_cont", "future"], "Missing 'am/is/are + -ing'.", "Conflicting tense found."),
        "past_continuous": (["past_cont"], ["future"], "Missing 'was/were + -ing'.", "Conflicting tense found."),
        "simple_present": (["simple_present"], ["present_perf", "past_perf", "future", "present_cont", "past_cont"], "Missing simple present markers.", "Conflicting tense found."),
        "simple_future": (["future"], [], "Missing 'will' or 'going to'.", ""),
    }

    if required not in rules:
        return False, f"Failed: unsupported tense '{required}'."

    must_have, must_not, err_missing, err_conflict = rules[required]
    errors = []
    if any(not features.get(k) for k in must_have):
        errors.append(err_missing)
    if any(features.get(k) for k in must_not) and err_conflict:
        errors.append(err_conflict)

    if errors:
        return False, "Failed: " + "; ".join(errors)
    return True, f"Passed: response follows {TENSE_CONSTRAINTS[required]['label']['en']}."


def _check_chinese(response: str, required: str) -> Tuple[bool, str]:
    text = response.strip()
    has_past = any(m in text for m in ZH_MARKERS["past"])
    has_prog = any(m in text for m in ZH_MARKERS["progressive"])
    has_future = any(m in text for m in ZH_MARKERS["future"])

    checks = {
        "simple_past": (not has_past or has_future, "需要过去时标记(了/过/已经)且无将来时标记"),
        "past_perfect": (not has_past or has_future, "需要过去时标记(了/过/已经)且无将来时标记"),
        "present_perfect": (not has_past or has_future, "需要过去时标记(了/过/已经)且无将来时标记"),
        "present_continuous": (not has_prog or has_future, "需要进行时标记(正在/在/正)且无将来时标记"),
        "past_continuous": (not has_prog, "需要进行时标记(正在/在/正)"),
        "simple_future": (not has_future, "需要将来时标记(将/会/将要/准备/马上/即将)"),
        "simple_present": (has_past or has_future, "现在时不应有过去或将来时标记"),
    }

    cond, msg = checks.get(required, (False, ""))
    if cond:
        return False, f"Failed: {msg}"
    return True, f"Passed: 回复符合{TENSE_CONSTRAINTS[required]['label']['zh']}。"


def check_tense(response: str, prompt_text: str = "", language: str = "en", required: Optional[str] = None) -> Tuple[bool, str]:
    if language not in ("en", "zh"):
        return False, f"Checker 'tense' not implemented for language '{language}'."
    if required is None:
        required = detect_tense_requirement(language, prompt_text)
    if not required:
        return True, "Passed: no explicit tense requirement detected."
    return _check_english(response, required) if language == "en" else _check_chinese(response, required)
