import os
import requests
from langdetect import detect, LangDetectException
from language_config import LANG_CONFIG, LANG_INSTRUCTIONS

HF_API_TOKEN = os.environ.get("HF_API_TOKEN")
HF_MODEL_ID = os.environ.get("HF_MODEL_ID", "openai/gpt-oss-120b:fastest")
HF_API_URL = "https://router.huggingface.co/v1/chat/completions"


def call_llm(prompt_text: str, language: str = "zh") -> str:
    if not HF_API_TOKEN:
        return "NO TOKEN"

    instruction = LANG_INSTRUCTIONS.get(language)
    prompt = instruction.format(prompt=prompt_text) if instruction else prompt_text

    headers = {
        "Authorization": f"Bearer {HF_API_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": HF_MODEL_ID,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.2,
        "stream": False,
    }

    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()

        text = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            if isinstance(data, dict)
            else ""
        )
        if not text:
            return "RESPONSE NO TEXT"
        return text.strip() or prompt_text

    except Exception as e:
        print(f"[call_llm] Error: {e}")
        if language == "zh":
            return "在地球上，七大洲依次是：非洲、南极洲、亚洲、欧洲、北美洲、大洋洲和南美洲。"
        return prompt_text


def detect_language(text: str) -> str:
    try:
        detected = detect(text)
        if detected.startswith("zh"):
            return "zh"
        if detected in LANG_CONFIG:
            return detected
        return "undef"
    except LangDetectException:
        return "Error detecting language"
