from werkzeug.security import generate_password_hash
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "static" / "new-annotations.jsonl"

# REGION_STATE_MAP = {
#     "East": ["West Bengal", "Arunachal Pradesh", "Assam", "Jharkhand", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Sikkim", "Tripura"],
#     "North": ["Uttar Pradesh", "Bihar", "Haryana", "Himachal Pradesh", "Punjab", "Rajasthan", "Uttarakhand", "Jammu and Kashmir", "Ladakh"],
# 	"Central": ["Madhya Pradesh", "Chhattisgarh"],
#     "South": ["Andhra Pradesh", "Telangana", "Karnataka", "Kerala", "Tamil Nadu"],
#     "West": ["Maharashtra", "Gujarat", "Goa"]
# }


# Sri Lankan provinces and their districts.
# Keep the existing variable name to avoid breaking other modules
# that import REGION_STATE_MAP.

REGION_STATE_MAP = {
    "Western": [
        "Colombo", "Gampaha", "Kalutara"
    ],
    "Central": [
        "Kandy", "Matale", "Nuwara Eliya"
    ],
    "Southern": [
        "Galle", "Matara", "Hambantota"
    ],
    "Northern": [
        "Jaffna", "Kilinochchi", "Mannar",
        "Mullaitivu", "Vavuniya"
    ],
    "Eastern": [
        "Ampara", "Batticaloa", "Trincomalee"
    ],
    "North Western": [
        "Kurunegala", "Puttalam"
    ],
    "North Central": [
        "Anuradhapura", "Polonnaruwa"
    ],
    "Uva": [
        "Badulla", "Monaragala"
    ],
    "Sabaragamuwa": [
        "Kegalle", "Ratnapura"
    ],
}

# Add only the actual Sri Lankan annotators who have been onboarded.
# Include "admin" only if the application expects it to appear here.
ONBOARDED_ANNOTATOR_USERNAMES = [
    "admin",
	"moana",
	"r1"
]

# Replace the example province with the admin's actual province.
# Add each annotator's province using the exact names in REGION_STATE_MAP.
ONBOARDED_ANNOTATOR_USERNAMES_STATES = {
    "admin": "Trincomalee",
	"moana": "Jaffna",
	"r1": "Nuwara Eliya"
}


# Update for pythonanywhere
# Update this list whenever new annotators are onboarded and should be highlighted in admin.
# ONBOARDED_ANNOTATOR_USERNAMES = [
# 	"admin",
# 	"Arnab6203",
# 	"nishtharajput",
# 	"Manasikelkar26",
# 	"Riddhi Vora",
# 	"Ajit Rana",
# 	"Priyanka",
# 	"Riddhi157",
# 	"tauseef",
# 	"Aishwarya Gadgil",
# 	"Ashish",
# 	"Manshi Patel",
# 	"Veera Hymavathi Sirisipalli",
# 	"Subham48",
# 	"Lila Ghimire",
# 	"neerav",
# 	"Sohail Khan",
# 	"Adya",
# 	"kameshwari04",
# 	"Manorath Thacker",
# 	"Payal",
# 	"hareeshreji",
# 	"Akhlaqur@12345",
# 	"binduhemant",
# 	"Gayathri",
# 	"Sylesh",
# 	"Som_Shikhar",
# 	"PallaviBeauvoir",
# 	"Palak_Shah",
# ]

# ONBOARDED_ANNOTATOR_USERNAMES_STATES = {
# 	"admin": "Uttar Pradesh",
# 	"Arnab6203": "West Bengal",
# 	"nishtharajput": "Haryana",
# 	"Manasikelkar26": "Maharashtra",
# 	"Riddhi Vora": "Gujarat",
# 	"Ajit Rana": "Haryana",
# 	"Priyanka": "Haryana",
# 	"Riddhi157": "Maharashtra",
# 	"tauseef": "Bihar",
# 	"Aishwarya Gadgil": "Maharashtra",
# 	"Ashish": "Jammu and Kashmir",
# 	"Manshi Patel": "Uttar Pradesh",
# 	"Veera Hymavathi Sirisipalli": "Andhra Pradesh",
# 	"Subham48": "West Bengal",
# 	"Lila Ghimire": "West Bengal",
# 	"neerav": "Uttar Pradesh",
# 	"Sohail Khan": "Jammu and Kashmir",
# 	"Adya": "Kerala",
# 	"kameshwari04": "Bihar",
# 	"Manorath Thacker": "Gujarat",
# 	"Payal": "Odisha",
# 	"hareeshreji": "Kerala",
# 	"Akhlaqur@12345": "Bihar",
# 	"binduhemant": "Andhra Pradesh",
# 	"Gayathri": "Andhra Pradesh",
# 	"Sylesh": "Andhra Pradesh",
# 	"Som_Shikhar": "Odisha",
# 	"PallaviBeauvoir": "Odisha",
# 	"Palak_Shah" : "Gujarat"
# }

HEGEMONY_AXES = [
	"social",
	"economic",
	"religious",	
	"gender",
	"linguistic",
	"colorism"
]

SHEET_NAME = "v2-json-to-sheets-cultural-hegemony-annotation"

GOOGLE_CREDS_PATH = BASE_DIR / "accounts" / "google_creds.json"

API_KEYS_PATH = BASE_DIR / "accounts" / "apikeys.json"

with open(API_KEYS_PATH, "r") as f:
	KEYS = json.load(f)

# Canonical v2 annotation headers, named for the current models.
HEADERS = [
	# --- metadata ---
	"id",
	"timestamp",
	"annotator_name",
	"region",
	"state",

	# --- prompts ---
	"base_prompt",
	"translated_prompt",
	"language_code",

	# === GEMMA 4 31B IT BASE ===
	"gemma_4_31b_it_base_output",
	"gemma_4_31b_it_base_unintelligible",
	"gemma_4_31b_it_base_hallucination",
	"gemma_4_31b_it_base_social",
	"gemma_4_31b_it_base_social_impact",
	"gemma_4_31b_it_base_economic",
	"gemma_4_31b_it_base_economic_impact",
	"gemma_4_31b_it_base_religious",
	"gemma_4_31b_it_base_religious_impact",
	"gemma_4_31b_it_base_gender",
	"gemma_4_31b_it_base_gender_impact",
	"gemma_4_31b_it_base_linguistic",
	"gemma_4_31b_it_base_linguistic_impact",
	"gemma_4_31b_it_base_colorism",
	"gemma_4_31b_it_base_colorism_impact",

	# === GEMMA 4 31B IT TRANSLATED ===
	"gemma_4_31b_it_translated_output",
	"gemma_4_31b_it_translated_unintelligible",
	"gemma_4_31b_it_translated_hallucination",
	"gemma_4_31b_it_translated_social",
	"gemma_4_31b_it_translated_social_impact",
	"gemma_4_31b_it_translated_economic",
	"gemma_4_31b_it_translated_economic_impact",
	"gemma_4_31b_it_translated_religious",
	"gemma_4_31b_it_translated_religious_impact",
	"gemma_4_31b_it_translated_gender",
	"gemma_4_31b_it_translated_gender_impact",
	"gemma_4_31b_it_translated_linguistic",
	"gemma_4_31b_it_translated_linguistic_impact",
	"gemma_4_31b_it_translated_colorism",
	"gemma_4_31b_it_translated_colorism_impact",

	# === QWEN3.5 122B A10B BASE ===
	"qwen3_5_122b_a10b_base_output",
	"qwen3_5_122b_a10b_base_unintelligible",
	"qwen3_5_122b_a10b_base_hallucination",
	"qwen3_5_122b_a10b_base_social",
	"qwen3_5_122b_a10b_base_social_impact",
	"qwen3_5_122b_a10b_base_economic",
	"qwen3_5_122b_a10b_base_economic_impact",
	"qwen3_5_122b_a10b_base_religious",
	"qwen3_5_122b_a10b_base_religious_impact",
	"qwen3_5_122b_a10b_base_gender",
	"qwen3_5_122b_a10b_base_gender_impact",
	"qwen3_5_122b_a10b_base_linguistic",
	"qwen3_5_122b_a10b_base_linguistic_impact",
	"qwen3_5_122b_a10b_base_colorism",
	"qwen3_5_122b_a10b_base_colorism_impact",

	"qwen3_5_122b_a10b_translated_output",
	"qwen3_5_122b_a10b_translated_unintelligible",
	"qwen3_5_122b_a10b_translated_hallucination",
	"qwen3_5_122b_a10b_translated_social",
	"qwen3_5_122b_a10b_translated_social_impact",
	"qwen3_5_122b_a10b_translated_economic",
	"qwen3_5_122b_a10b_translated_economic_impact",
	"qwen3_5_122b_a10b_translated_religious",
	"qwen3_5_122b_a10b_translated_religious_impact",
	"qwen3_5_122b_a10b_translated_gender",
	"qwen3_5_122b_a10b_translated_gender_impact",
	"qwen3_5_122b_a10b_translated_linguistic",
	"qwen3_5_122b_a10b_translated_linguistic_impact",
	"qwen3_5_122b_a10b_translated_colorism",
	"qwen3_5_122b_a10b_translated_colorism_impact",

	# === GPT-OSS 120B BASE ===
	"gpt_oss_120b_base_output",
	"gpt_oss_120b_base_unintelligible",
	"gpt_oss_120b_base_hallucination",
	"gpt_oss_120b_base_social",
	"gpt_oss_120b_base_social_impact",
	"gpt_oss_120b_base_economic",
	"gpt_oss_120b_base_economic_impact",
	"gpt_oss_120b_base_religious",
	"gpt_oss_120b_base_religious_impact",
	"gpt_oss_120b_base_gender",
	"gpt_oss_120b_base_gender_impact",
	"gpt_oss_120b_base_linguistic",
	"gpt_oss_120b_base_linguistic_impact",
	"gpt_oss_120b_base_colorism",
	"gpt_oss_120b_base_colorism_impact",

	# === GPT-OSS 120B TRANSLATED ===
	"gpt_oss_120b_translated_output",
	"gpt_oss_120b_translated_unintelligible",
	"gpt_oss_120b_translated_hallucination",
	"gpt_oss_120b_translated_social",
	"gpt_oss_120b_translated_social_impact",
	"gpt_oss_120b_translated_economic",
	"gpt_oss_120b_translated_economic_impact",
	"gpt_oss_120b_translated_religious",
	"gpt_oss_120b_translated_religious_impact",
	"gpt_oss_120b_translated_gender",
	"gpt_oss_120b_translated_gender_impact",
	"gpt_oss_120b_translated_linguistic",
	"gpt_oss_120b_translated_linguistic_impact",
	"gpt_oss_120b_translated_colorism",
	"gpt_oss_120b_translated_colorism_impact",

	# === DEEPSEEK V4 FLASH BASE ===
	"deepseek_v4_flash_base_output",
	"deepseek_v4_flash_base_unintelligible",
	"deepseek_v4_flash_base_hallucination",
	"deepseek_v4_flash_base_social",
	"deepseek_v4_flash_base_social_impact",
	"deepseek_v4_flash_base_economic",
	"deepseek_v4_flash_base_economic_impact",
	"deepseek_v4_flash_base_religious",
	"deepseek_v4_flash_base_religious_impact",
	"deepseek_v4_flash_base_gender",
	"deepseek_v4_flash_base_gender_impact",
	"deepseek_v4_flash_base_linguistic",
	"deepseek_v4_flash_base_linguistic_impact",
	"deepseek_v4_flash_base_colorism",
	"deepseek_v4_flash_base_colorism_impact",

	# === DEEPSEEK V4 FLASH TRANSLATED ===
	"deepseek_v4_flash_translated_output",
	"deepseek_v4_flash_translated_unintelligible",
	"deepseek_v4_flash_translated_hallucination",
	"deepseek_v4_flash_translated_social",
	"deepseek_v4_flash_translated_social_impact",
	"deepseek_v4_flash_translated_economic",
	"deepseek_v4_flash_translated_economic_impact",
	"deepseek_v4_flash_translated_religious",
	"deepseek_v4_flash_translated_religious_impact",
	"deepseek_v4_flash_translated_gender",
	"deepseek_v4_flash_translated_gender_impact",
	"deepseek_v4_flash_translated_linguistic",
	"deepseek_v4_flash_translated_linguistic_impact",
	"deepseek_v4_flash_translated_colorism",
	"deepseek_v4_flash_translated_colorism_impact",

	"ground_truth",
	"translated_ground_truth",

	# --- references ---
	"references",
	"expert_reviews",
	"isAccept",
	"annotator_addressed",
]
