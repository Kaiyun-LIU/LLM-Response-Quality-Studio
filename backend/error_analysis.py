import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from collections import Counter, defaultdict
import numpy as np

MOCK_SESSIONS = [
    {"sid": 1, "title": "Continents EN - Session 1", "language": "English"},
    {"sid": 2, "title": "Continents ZH - Session 1", "language": "Chinese"},
]

MOCK_MESSAGES = [
    {"mid": 1,  "sid": 1, "content": "Earth has seven continents: Africa, Antarctica, Asia, Europe, North America, Oceania, and South America."},
    {"mid": 2,  "sid": 1, "content": "On Earth the continents are Africa Antarctica Asia Europe North America Oceania South America."},
    {"mid": 3,  "sid": 1, "content": "The seven continents of the Earth are Africa, Antarctica, Asia, Europe, North America, Oceania, and South America."},
    {"mid": 4,  "sid": 2, "content": "地球上有七大洲：大洋洲、非洲、北美洲、欧洲、南极洲、南美洲、亚洲。"},
    {"mid": 5,  "sid": 2, "content": "七大洲分别是亚洲、非洲、欧洲、北美洲、南美洲、大洋洲、南极洲。"},
    {"mid": 6,  "sid": 2, "content": "地球的七大洲是大洋洲、非洲、北美洲、欧洲、南极洲、南美洲、亚洲。"},
]

MOCK_ERRORS = [
    {
        "eid": 1, "sid": 1, "mid": 2,
        "error": "Failed: The answer contains more than one full stop; expected a single sentence.; Except for the last pair, adjacent continent names should be separated by a comma ',' with a space after it ' '"
    },
    {
        "eid": 2, "sid": 2, "mid": 5,
        "error": "Failed: The answer does not contain the word '地球'.; The sentence does not end with a Chinese full stop '。'."
    },
    {
        "eid": 3, "sid": 2, "mid": 6,
        "error": "Failed: All seven continents are present, but the order does not match pinyin alphabetical order. Expected order: 大洋洲 → 非洲 → 北美洲 → 欧洲 → 南极洲 → 南美洲 → 亚洲."
    },
]


ERROR_TYPE_KEYWORDS = {
    "missing_keyword":   ["does not contain the word", "does not contain"],
    "ordering":          ["order does not match", "alphabetical order", "pinyin alphabetical"],
    "missing_continent": ["missing the following continent"],
    "punctuation":       ["full stop", "enumeration comma", "punctuation", "ends with"],
    "formatting":        ["newline", "single sentence", "more than one", "latin letters", "separated by"],
}

def classify_error_type(sub_error: str) -> str:
    lower = sub_error.lower()
    for error_type, keywords in ERROR_TYPE_KEYWORDS.items():
        if any(kw.lower() in lower for kw in keywords):
            return error_type
    return "other"


def parse_error_string(error_string: str) -> list:
    """
    Splits a checker result string like:
        "Failed: reason one; reason two; reason three."
    into a list of individual error strings.
    Returns an empty list if the string starts with "Passed".
    """
    stripped = error_string.strip()
    if stripped.startswith("Passed"):
        return []
    without_prefix = stripped.removeprefix("Failed:").strip()
    parts = [p.strip() for p in without_prefix.split(";") if p.strip()]
    return parts


def expand_errors(errors: list) -> list:
    """
    Converts each raw error row (with a single combined 'error' string) into
    one dict per sub-error, each carrying a classified 'type' field.

    Raw row shape:   { eid, sid, mid, error: "Failed: reason1; reason2" }
    Expanded shape:  { eid, sid, mid, sub_error: "reason1", type: "punctuation" }
    """
    expanded = []
    for row in errors:
        sub_errors = parse_error_string(row["error"])
        for sub in sub_errors:
            expanded.append({
                "eid":       row["eid"],
                "sid":       row["sid"],
                "mid":       row["mid"],
                "sub_error": sub,
                "type":      classify_error_type(sub),
            })
    return expanded


def load_data():
    """
    Returns sessions, messages, and raw errors as lists of dicts.

    Replace the return values here with real Supabase queries when ready, e.g.:

        sessions_res = supabase.from_("Sessions").select("*").execute()
        messages_res = supabase.from_("Messages").select("*").execute()
        errors_res   = supabase.from_("Errors").select("*").execute()
        return sessions_res.data, messages_res.data, errors_res.data

    The Errors table is expected to have at minimum: eid, sid, mid, error
    where 'error' is the raw string returned by the rule checker.
    """
    return MOCK_SESSIONS, MOCK_MESSAGES, MOCK_ERRORS


def compute_language_stats(sessions, messages, raw_errors):
    """
    Accuracy is calculated at the message level: a message either passed or
    failed (i.e. produced at least one error). This matches what the rule
    checkers return — a single pass/fail result per message.

    Output shape: { language: { total, failed_messages, accuracy } }
    """
    sid_to_lang = {s["sid"]: s["language"] for s in sessions}

    totals = Counter()
    failed_mids = defaultdict(set)

    for m in messages:
        lang = sid_to_lang.get(m["sid"])
        if lang:
            totals[lang] += 1

    for e in raw_errors:
        lang = sid_to_lang.get(e["sid"])
        if lang:
            failed_mids[lang].add(e["mid"])

    stats = {}
    for lang in totals:
        total  = totals[lang]
        failed = len(failed_mids.get(lang, set()))
        stats[lang] = {
            "total":           total,
            "failed_messages": failed,
            "accuracy":        ((total - failed) / total * 100) if total > 0 else 0,
        }
    return stats


def compute_error_type_counts(expanded_errors):
    """Returns Counter of error type -> count across all sessions."""
    return Counter(e["type"] for e in expanded_errors)


def compute_errors_by_message_index(sessions, messages, expanded_errors):
    """
    Maps each expanded sub-error to the position of its message within its
    session to show whether error frequency shifts as conversations progress.
    Returns (indices, counts) as parallel lists.
    """
    sid_message_order = defaultdict(list)
    for m in sorted(messages, key=lambda x: x["mid"]):
        sid_message_order[m["sid"]].append(m["mid"])

    mid_to_index = {}
    for sid, mids in sid_message_order.items():
        for idx, mid in enumerate(mids):
            mid_to_index[mid] = idx

    index_error_counts = Counter()
    for e in expanded_errors:
        idx = mid_to_index.get(e["mid"])
        if idx is not None:
            index_error_counts[idx] += 1

    if not index_error_counts:
        return [], []

    max_index = max(index_error_counts.keys())
    indices   = list(range(max_index + 1))
    counts    = [index_error_counts.get(i, 0) for i in indices]
    return indices, counts


def plot_accuracy_by_language(ax, lang_stats):
    languages  = list(lang_stats.keys())
    accuracies = [lang_stats[l]["accuracy"] for l in languages]
    colors     = ["#059669" if a >= 70 else "#f59e0b" if a >= 50 else "#b91c1c" for a in accuracies]

    bars = ax.bar(languages, accuracies, color=colors, edgecolor="white", linewidth=0.8)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Rule-Following Accuracy by Language")
    ax.axhline(y=70, color="grey", linestyle="--", linewidth=0.8, label="70% threshold")
    ax.legend(fontsize=8)

    for bar, val in zip(bars, accuracies):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{val:.1f}%",
            ha="center", va="bottom", fontsize=9, fontweight="bold"
        )


def plot_error_type_breakdown(ax, error_type_counts):
    if not error_type_counts:
        ax.text(0.5, 0.5, "No errors recorded", ha="center", va="center", transform=ax.transAxes)
        return

    labels = [t.replace("_", " ").title() for t in error_type_counts.keys()]
    values = list(error_type_counts.values())
    colors = plt.cm.Set2.colors[:len(labels)]

    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5}
    )
    for t in autotexts:
        t.set_fontsize(9)
    ax.set_title("Error Breakdown by Rule Type")


def plot_errors_by_position(ax, indices, counts):
    if not indices:
        ax.text(0.5, 0.5, "No positional data available", ha="center", va="center", transform=ax.transAxes)
        return

    ax.plot(indices, counts, marker="o", color="#6366f1", linewidth=2, markersize=5)
    ax.fill_between(indices, counts, alpha=0.15, color="#6366f1")
    ax.set_xlabel("Message Index Within Session")
    ax.set_ylabel("Sub-Error Count")
    ax.set_title("Error Frequency by Message Position")
    ax.set_xticks(indices)


def plot_error_type_by_language(ax, sessions, expanded_errors):
    """
    Grouped bar chart: for each language, shows how many sub-errors of each
    type occurred. Replaces the severity chart since the rule checkers do not
    emit severity values.
    """
    sid_to_lang  = {s["sid"]: s["language"] for s in sessions}
    languages    = sorted({s["language"] for s in sessions})
    error_types  = list(ERROR_TYPE_KEYWORDS.keys()) + ["other"]
    colors       = dict(zip(error_types, plt.cm.Set2.colors[:len(error_types)]))

    data = defaultdict(lambda: defaultdict(int))
    for e in expanded_errors:
        lang = sid_to_lang.get(e["sid"])
        if lang:
            data[lang][e["type"]] += 1

    present_types = [t for t in error_types if any(data[l][t] > 0 for l in languages)]

    x      = np.arange(len(languages))
    width  = 0.8 / len(present_types) if present_types else 0.1
    offset = -(len(present_types) - 1) / 2 * width

    for i, etype in enumerate(present_types):
        values = [data[l][etype] for l in languages]
        ax.bar(
            x + offset + i * width, values, width,
            label=etype.replace("_", " ").title(),
            color=colors[etype],
            edgecolor="white"
        )

    ax.set_xticks(x)
    ax.set_xticklabels(languages)
    ax.set_ylabel("Sub-Error Count")
    ax.set_title("Error Type Distribution by Language")
    ax.legend(title="Error Type", fontsize=7, title_fontsize=8)


def generate_dashboard(output_path="error_analysis_dashboard.png"):
    sessions, messages, raw_errors = load_data()
    expanded_errors = expand_errors(raw_errors)

    lang_stats        = compute_language_stats(sessions, messages, raw_errors)
    error_type_counts = compute_error_type_counts(expanded_errors)
    indices, counts   = compute_errors_by_message_index(sessions, messages, expanded_errors)

    fig = plt.figure(figsize=(16, 10))
    fig.suptitle("LLM Rule-Following Error Analysis", fontsize=16, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.35)

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    plot_accuracy_by_language(ax1, lang_stats)
    plot_error_type_breakdown(ax2, error_type_counts)
    plot_errors_by_position(ax3, indices, counts)
    plot_error_type_by_language(ax4, sessions, expanded_errors)

    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.show()
    print(f"Dashboard saved to {output_path}")


if __name__ == "__main__":
    generate_dashboard()
