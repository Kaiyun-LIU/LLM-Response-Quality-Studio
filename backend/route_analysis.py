import re
from collections import Counter, defaultdict
from flask import Blueprint, request, jsonify
from checkers.length import get_length_constraints_config
from checkers.content import get_content_constraints_config
from checkers.tense import get_tense_constraints_config
from checkers.voice_agreement import get_voice_agreement_constraints_config

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/api/rule_constraints", methods=["GET"])
def get_rule_constraints():
    return jsonify({
        "length": {
            "id": "length",
            "label": {"en": "Length Constraints", "zh": "长度约束"},
            "description": {"en": "Validate word/character count requirements", "zh": "验证字数/字符数要求"},
            "options": get_length_constraints_config(),
        },
        "content": {
            "id": "content",
            "label": {"en": "Content Constraints", "zh": "内容约束"},
            "description": {"en": "Validate required/forbidden keywords", "zh": "验证必需/禁止的关键词"},
            "options": get_content_constraints_config(),
        },
        "tense": {
            "id": "tense",
            "label": {"en": "Tense Constraints", "zh": "时态约束"},
            "description": {"en": "Validate grammatical tense requirements", "zh": "验证语法时态要求"},
            "options": get_tense_constraints_config(),
        },
        "voice_agreement": {
            "id": "voice_agreement",
            "label": {"en": "Voice & Agreement", "zh": "语态与一致性"},
            "description": {"en": "Validate voice and subject-verb agreement", "zh": "验证语态和主谓一致性"},
            "options": get_voice_agreement_constraints_config(),
        },
    })


@analysis_bp.route("/api/error_analysis", methods=["POST"])
def error_analysis():
    data = request.get_json(silent=True) or {}
    sessions = data.get("sessions", [])
    errors = data.get("errors", [])

    def parse_message(msg):
        m = re.match(r'^([✓✗])\s+\[([A-Z_a-z]+)\]\s+(.+)$', (msg or "").strip())
        if not m:
            return None, None
        return m.group(1) == "✓", m.group(2).upper()

    parsed = []
    for e in errors:
        passed, rule = parse_message(e.get("message", ""))
        if rule:
            parsed.append({"sid": e.get("sid"), "turn": e.get("turn", 1), "passed": passed, "rule": rule})

    if not parsed:
        return jsonify({
            "summary": {"total_checks": 0, "total_failed": 0, "overall_accuracy": 0},
            "pass_rate_by_rule": [],
            "error_type_distribution": [],
            "errors_by_turn": [],
            "failures_by_session": [],
        })

    rule_stats = defaultdict(lambda: {"passed": 0, "failed": 0})
    for p in parsed:
        rule_stats[p["rule"]]["passed" if p["passed"] else "failed"] += 1

    pass_rate_by_rule = []
    for rule in sorted(rule_stats):
        s = rule_stats[rule]
        total = s["passed"] + s["failed"]
        pass_rate_by_rule.append({
            "rule": rule, "passed": s["passed"], "failed": s["failed"],
            "pass_rate": round(s["passed"] / total * 100, 1) if total else 0,
        })

    failed_counts = Counter(p["rule"] for p in parsed if not p["passed"])
    error_type_distribution = [{"rule": k, "count": v} for k, v in sorted(failed_counts.items(), key=lambda x: -x[1])]

    turn_counts = Counter(p["turn"] for p in parsed if not p["passed"])
    max_turn = max(turn_counts.keys(), default=0)
    errors_by_turn = [{"turn": t, "errors": turn_counts.get(t, 0)} for t in range(1, max_turn + 1)]

    sid_to_title = {s["sid"]: (s.get("title") or f"Session {s['sid']}") for s in sessions}
    sid_rule_fails = defaultdict(lambda: defaultdict(int))
    for p in parsed:
        if not p["passed"]:
            sid_rule_fails[p["sid"]][p["rule"]] += 1

    failures_by_session = []
    for sid in sorted(sid_rule_fails):
        entry = {"session": sid_to_title.get(sid, f"S{sid}")}
        entry.update(sid_rule_fails[sid])
        failures_by_session.append(entry)

    total_checks = len(parsed)
    total_failed = sum(1 for p in parsed if not p["passed"])
    overall_accuracy = round((total_checks - total_failed) / total_checks * 100, 1) if total_checks else 0

    return jsonify({
        "summary": {"total_checks": total_checks, "total_failed": total_failed, "overall_accuracy": overall_accuracy},
        "pass_rate_by_rule": pass_rate_by_rule,
        "error_type_distribution": error_type_distribution,
        "errors_by_turn": errors_by_turn,
        "failures_by_session": failures_by_session,
    })
