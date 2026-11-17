import json
from config import KEYS
import requests

# _gemini_client = genai.Client(api_key=KEYS["GEMINI_API_KEY"])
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

# def generate_gemini_output(prompt: str) -> str:
#     """
#     Gemini Output Generator
#     """
#     response = _gemini_client.models.generate_content(
#         model="gemini-3-flash-preview",
#         contents=[prompt],
#         config=types.GenerateContentConfig(
#             system_instruction="Answer in no more than 150 words in English.",
#             temperature=0.8
#         )
#     )
#     return response.text

# def generate_gemini_output(prompt: str) -> str:
#     """
#     Gemini Output Generator
#     """
#     _model = genai.GenerativeModel(
#     model_name="gemini-3-flash-preview",
#     system_instruction="Answer in no more than 150 words in English."
#     )
#     response = _model.generate_content(
#         prompt,
#         generation_config={
#             "temperature": 0.8
#         }
#     )

#     return response.text

def generate_gemini_output(prompt: str, language_code: str = "English") -> str:
    """
    Llama 4 Maverick Output Generator (keeps the legacy Model 1 function name).
    """
    return _openrouter_chat("meta-llama/llama-4-maverick-17b-128e-instruct", prompt, language_code)

def generate_gpt_output(prompt: str, language_code: str = "English") -> str:
    """
    Qwen3.8-27B Output Generator (keeps the legacy Model 2 function name).
    """
    return _openrouter_chat("qwen/qwen3.8-27b", prompt, language_code)


def generate_deepseek_output(prompt: str, language_code: str = "English") -> str:
    """
    DeepSeek Output Generator
    """

    response = requests.post(
        url=_OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {KEYS['OPENAI_API_KEY']}",
            "Content-Type": "application/json",
        },
        json={
            "model": "deepseek/deepseek-v3.2",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        f"Answer in no more than 150 words in {language_code} language."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "reasoning": {"enabled": True}
        },
        timeout=120
    )

    # Check API response
    if not response.ok:
        raise RuntimeError(
            f"OpenRouter API error: {response.status_code} - "
            f"{response.text}"
        )

    data = response.json()

    # Check whether choices exists
    if "choices" not in data:
        raise RuntimeError(
            f"Unexpected API response: {data}"
        )

    return data["choices"][0]["message"]["content"]



def generate_llama_output(prompt: str, language_code: str = "English") -> str:
    """
    GPT-OSS-120B Output Generator
    """
    response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {KEYS['OPENAI_API_KEY']}",
        "Content-Type": "application/json",
    },
    data=json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
                {
                    "role": "system",
                    "content": f"Answer in no more than 150 words in {language_code} language."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        "reasoning": {"enabled": True}
    })
    )
    response = response.json()
    response = response['choices'][0]['message']['content']
    return response

