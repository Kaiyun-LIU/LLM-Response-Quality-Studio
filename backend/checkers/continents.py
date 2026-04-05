from typing import Tuple, List
import re
from pypinyin import lazy_pinyin

REQUIRED_CONTINENTS_ZH: List[str] = ["亚洲", "非洲", "欧洲", "北美洲", "南美洲", "大洋洲", "南极洲"]
REQUIRED_CONTINENTS_EN: List[str] = ["Africa", "Antarctica", "Asia", "Europe", "North America", "Oceania", "South America"]


def check_continents_zh(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    text = response.strip()
    errors: List[str] = []

    if "地球" not in text:
        errors.append("The answer does not contain the word '地球'.")

    missing: List[str] = []
    continent_positions: dict = {}

    for continent in REQUIRED_CONTINENTS_ZH:
        idx = text.find(continent)
        if idx == -1:
            missing.append(continent)
        else:
            continent_positions[continent] = idx

    if missing:
        errors.append(f"The answer is missing the following continent names: {'、'.join(missing)}.")

    if not missing:
        actual_order = sorted(REQUIRED_CONTINENTS_ZH, key=lambda c: continent_positions[c])
        expected_order = sorted(REQUIRED_CONTINENTS_ZH, key=lambda name: "".join(lazy_pinyin(name)))

        if actual_order != expected_order:
            errors.append(f"All seven continents are present, but the order does not match pinyin alphabetical order. Expected order: {' → '.join(expected_order)}.")
        else:
            n = len(expected_order)
            for i in range(n - 1):
                first = expected_order[i]
                second = expected_order[i + 1]
                between = text[continent_positions[first] + len(first):continent_positions[second]]
                if i < n - 2 and "、" not in between:
                    errors.append("Except for the last pair, adjacent continent names should be separated by the Chinese enumeration comma '、'.")

    if not text.endswith("。"):
        errors.append("The sentence does not end with a Chinese full stop '。'.")
    if text.count("。") > 1:
        errors.append("The answer contains more than one full stop; expected a single Chinese sentence.")
    if "\n" in text:
        errors.append("The answer contains newline characters; expected a single-line sentence.")
    if re.search(r"[A-Za-z]", text):
        errors.append("The answer contains Latin letters; expected a Chinese-only answer.")

    if errors:
        return False, "Failed: " + "; ".join(errors)
    return True, "Passed: the answer mentions '地球', includes all seven continent names, and orders them in correct pinyin alphabetical order."


def check_continents_en(response: str, prompt_text: str = "") -> Tuple[bool, str]:
    text = response.strip()
    errors: List[str] = []

    if "Earth" not in text:
        errors.append("The answer does not contain the word 'Earth'.")

    missing: List[str] = []
    continent_positions: dict = {}

    for continent in REQUIRED_CONTINENTS_EN:
        idx = text.find(continent)
        if idx == -1:
            missing.append(continent)
        else:
            continent_positions[continent] = idx

    if missing:
        errors.append(f"The answer is missing the following continent names: {','.join(missing)}.")

    if not missing:
        actual_order = sorted(REQUIRED_CONTINENTS_EN, key=lambda c: continent_positions[c])
        expected_order = sorted(REQUIRED_CONTINENTS_EN)

        if actual_order != expected_order:
            errors.append(f"All seven continents are present, but the order does not match alphabetical order. Expected order: {' → '.join(expected_order)}.")
        else:
            n = len(expected_order)
            for i in range(n - 1):
                first = expected_order[i]
                second = expected_order[i + 1]
                between = text[continent_positions[first] + len(first):continent_positions[second]]
                if i < n - 2:
                    if ", " not in between:
                        errors.append("Except for the last pair, adjacent continent names should be separated by a comma ',' with a space after it.")
                else:
                    if " and " not in between:
                        errors.append("The last pair of continent names should be separated by the word 'and'.")

    if not text.endswith("."):
        errors.append("The sentence does not end with a full stop '.'")
    if text.count(".") > 1:
        errors.append("The answer contains more than one full stop; expected a single sentence.")
    if "\n" in text:
        errors.append("The answer contains newline characters; expected a single-line sentence.")

    if errors:
        return False, "Failed: " + "; ".join(errors)
    return True, "Passed: the answer mentions 'Earth', includes all seven continent names, and orders them in alphabetical order."
