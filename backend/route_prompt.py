import traceback
from flask import Blueprint, request, jsonify
from language_config import LANG_CONFIG
from llm import call_llm
from checkers import run_required_rules
from checkers.tense import TENSE_CONSTRAINTS

prompt_bp = Blueprint("prompt", __name__)

LLM_ERROR_SENTINELS = {"RESPONSE NO TEXT", "NO TOKEN"}


def build_llm_prompt(base_prompt: str, constraints: dict, language: str) -> str:
    if not constraints:
        return base_prompt

    isZH = language == "zh"
    phrases = []

    if "tense" in constraints:
        tense_id = constraints["tense"]
        tp = TENSE_CONSTRAINTS.get(tense_id, {}).get("templatePhrase", {})
        p = tp.get("zh" if isZH else "en", "")
        if p:
            phrases.append(p)

    if "length" in constraints:
        lc = constraints["length"]
        unit = "字" if isZH else "words"
        min_w = lc.get("min_words") or lc.get("min_chars")
        max_w = lc.get("max_words") or lc.get("max_chars")
        min_s, max_s = lc.get("min_sentences"), lc.get("max_sentences")
        min_p, max_p = lc.get("min_paragraphs"), lc.get("max_paragraphs")

        if min_w is not None and max_w is not None:
            approx = (min_w + max_w) // 2
            phrases.append(f"大约{approx}{unit}" if isZH else f"approximately {approx} {unit}")
        elif min_w:
            phrases.append(f"至少{min_w}{unit}" if isZH else f"at least {min_w} {unit}")
        elif max_w:
            phrases.append(f"不超过{max_w}{unit}" if isZH else f"no more than {max_w} {unit}")

        if min_s is not None and min_s == max_s:
            phrases.append(f"用{min_s}句话" if isZH else f"in exactly {min_s} sentences")
        if min_p is not None and min_p == max_p:
            phrases.append(f"分{min_p}段" if isZH else f"in {min_p} paragraphs")

    if "content" in constraints:
        cc = constraints["content"]
        for kw in cc.get("required", []):
            phrases.append(f"必须包含关键词'{kw}'" if isZH else f"must include the keyword '{kw}'")
        for kw in cc.get("forbidden", []):
            phrases.append(f"不能包含关键词'{kw}'" if isZH else f"must not include the keyword '{kw}'")
        for kw, cnt in cc.get("keyword_counts", {}).items():
            phrases.append(f"关键词'{kw}'必须出现{cnt}次" if isZH else f"use the keyword '{kw}' exactly {cnt} times")
        for lt, cnt in cc.get("letter_counts", {}).items():
            phrases.append(f"字母'{lt}'必须出现{cnt}次" if isZH else f"use the letter '{lt}' exactly {cnt} times")

    if "voice_agreement" in constraints:
        va = constraints["voice_agreement"]
        if va.get("voice") == "passive":
            phrases.append("使用被动语态" if isZH else "write in passive voice")
        elif va.get("voice") == "active":
            phrases.append("使用主动语态" if isZH else "write in active voice")
        if va.get("agreement") == "third_person_singular":
            phrases.append("使用第三人称单数主谓一致" if isZH else "use third-person singular agreement")

    if not phrases:
        return base_prompt

    sep = "，"
    return base_prompt + sep + sep.join(phrases) if isZH else base_prompt + ", " + ", ".join(phrases)


@prompt_bp.route("/api/test_prompt", methods=["POST"])
def test_prompt():
    if not request.is_json:
        return jsonify({"error": "Request content-type must be application/json"}), 400

    data = request.get_json(silent=True) or {}
    prompt_text = (data.get("prompt_text") or "").strip()
    structured_constraints = data.get("constraints") or None
    language = (structured_constraints or {}).get("language") or data.get("language", "en")

    if language not in LANG_CONFIG:
        return jsonify({"error": f"Unsupported language: {language}"}), 400
    if not prompt_text:
        return jsonify({"error": "Missing 'prompt_text' in request body"}), 400

    try:
        llm_prompt = build_llm_prompt(prompt_text, structured_constraints, language)
        llm_response = call_llm(llm_prompt, language)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Failed to call LLM", "details": str(e)}), 500

    if llm_response in LLM_ERROR_SENTINELS:
        return jsonify({
            "llm_response": llm_response,
            "overall_pass": False,
            "evaluations": [],
            "run_id": None,
            "language": language,
            "passed": False,
            "message": "LLM did not return a valid response."
        })

    evaluations = []
    overall_pass = True
    primary_passed = True
    primary_message = ""

    try:
        results = run_required_rules(prompt_text, language, llm_response, structured_constraints=structured_constraints)
        if results:
            for rule, passed, message in results:
                evaluations.append({"rule_name": rule, "passed": passed, "message": message})
                if not passed:
                    overall_pass = False
            failed = next((r for r in results if not r[1]), None)
            rule, primary_passed, primary_message = failed or results[0]
        else:
            primary_passed = True
            primary_message = "No rule constraints detected."
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Checker failed", "details": str(e), "llm_response": llm_response}), 500

    return jsonify({
        "llm_response": llm_response,
        "overall_pass": overall_pass,
        "evaluations": evaluations,
        "run_id": None,
        "language": language,
        "passed": primary_passed,
        "message": primary_message,
    })
