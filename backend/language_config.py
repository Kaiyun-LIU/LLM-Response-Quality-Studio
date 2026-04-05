LANG_CONFIG = {
    "zh": {"name": "中文", "checker": "continents", "prompt_style": "zh"},
    "en": {"name": "English", "checker": "continents", "prompt_style": "en"},
    "undef": {"name": "", "checker": "", "prompt_style": ""}
}

LANG_INSTRUCTIONS = {
    "zh": "请用简洁且准确的中文回答下面的问题：\n\n{prompt}",
    "en": "Please answer the following question in concise, accurate English:\n\n{prompt}",
    "undef":"{prompt}"
}

RESULT_LABELS = {
    "zh": ("判定结果", "通过", "未通过"),
    "en": ("Result", "Passed", "Failed"),
}
