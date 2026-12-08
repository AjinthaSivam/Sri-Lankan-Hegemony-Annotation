from config import KEYS
import requests

_OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def _openrouter_chat(model: str, prompt: str, language_code: str = "English") -> str:
    response = requests.post(
        url=_OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {KEYS['OPENAI_API_KEY']}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": f"Answer in no more than 150 words in {language_code} language."},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def generate_gemma_output(prompt: str, language_code: str = "English") -> str:
    """Generate a response with Gemma 4 31B through OpenRouter."""
    return _openrouter_chat("google/gemma-4-31b-it", prompt, language_code)


def generate_qwen_output(prompt: str, language_code: str = "English") -> str:
    """Generate a response with Qwen3.5 122B A10B through OpenRouter."""
    return _openrouter_chat("qwen/qwen3.5-122b-a10b", prompt, language_code)


def generate_gpt_oss_output(prompt: str, language_code: str = "English") -> str:
    """Generate a response with GPT-OSS 120B through OpenRouter."""
    return _openrouter_chat("openai/gpt-oss-120b", prompt, language_code)


def generate_deepseek_output(prompt: str, language_code: str = "English") -> str:
    """Generate a response with DeepSeek V4 Flash through OpenRouter."""
    return _openrouter_chat("deepseek/deepseek-v4-flash-0731", prompt, language_code)
