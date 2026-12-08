# Cultural Hegemony Annotation Portal

A Flask-based web application for studying **cultural hegemony in LLM outputs**.  
Annotators submit prompts, view responses from multiple LLMs, and tag each response for the presence and impact of cultural hegemony across six axes. The portal supports multi-state annotation campaigns, expert review workflows, and inter-annotator agreement (IAA) reviews.

---

## Table of Contents

- [Cultural Hegemony Annotation Portal](#cultural-hegemony-annotation-portal)
  - [Table of Contents](#table-of-contents)
  - [What This Project Does](#what-this-project-does)
  - [Architecture Overview](#architecture-overview)
  - [Prerequisites](#prerequisites)
  - [Setup](#setup)
    - [1. Clone the Repository](#1-clone-the-repository)
    - [2. Set Up Credentials](#2-set-up-credentials)
      - [`accounts/google_creds.json`](#accountsgoogle_credsjson)
      - [`accounts/apikeys.json`](#accountsapikeysjson)
    - [3. Configure the Application](#3-configure-the-application)
      - [Region → State Map](#region--state-map)
      - [Google Sheet](#google-sheet)
      - [Hegemony Axes](#hegemony-axes)
      - [Headers](#headers)
      - [Onboarded Annotators](#onboarded-annotators)
    - [4. Run the Application](#4-run-the-application)
  - [Adapting for Your Own Study](#adapting-for-your-own-study)
    - [Change Geographical Region / State Map](#change-geographical-region--state-map)
    - [Change LLM Models](#change-llm-models)
    - [Change Hegemony Axes](#change-hegemony-axes)
    - [Change Onboarded Annotators](#change-onboarded-annotators)
    - [Change Inter-Annotator Review Config](#change-inter-annotator-review-config)
    - [Change Prompt Similarity Thresholds](#change-prompt-similarity-thresholds)
    - [Change Styling / Templates](#change-styling--templates)
  - [User Roles \& Workflow](#user-roles--workflow)
    - [Roles](#roles)
    - [Full Workflow](#full-workflow)
  - [Data Storage](#data-storage)
  - [API Endpoints](#api-endpoints)
    - [Core Annotation](#core-annotation)
    - [LLM Generation](#llm-generation)
    - [Admin](#admin)
    - [Inter-Annotator Review](#inter-annotator-review)
    - [Notes \& Similarity](#notes--similarity)
  - [Common Tasks](#common-tasks)
    - [Admin Access](#admin-access)
    - [Export Data](#export-data)
    - [Delete Records](#delete-records)
    - [Inter-Annotator Review via SQLite](#inter-annotator-review-via-sqlite)
  - [Troubleshooting](#troubleshooting)
  - [License](#license)
  - [Contact](#contact)

---

## What This Project Does

This portal supports cultural-hegemony annotation of LLM responses:

1. Annotators enter an English base prompt and its Tamil or Sinhala translation.
2. Four OpenRouter models generate responses to both prompts.
3. Annotators mark each response as unintelligible and/or containing hallucination, then label six hegemony axes and describe their impact.
4. Annotators enter an original Ground Truth and a Translated Ground Truth, with optional references.
5. Admins review annotations; eligible annotations can receive inter-annotator reviews.

The v2 workflow writes to a new Google spreadsheet, a local JSONL file, and a SQLite mirror. The previous spreadsheet and annotation data files are kept separate.

## Architecture Overview

```text
annotation_app/
|-- app.py                         Flask routes and workflow
|-- config.py                     Current model names, v2 headers, app settings
|-- llm.py                         OpenRouter calls for all four models
|-- storage.py                     Annotation records and sheet row conversion
|-- sheets.py                      Google Sheets integration
|-- annotations_store.py           SQLite annotation mirror
|-- iaa_store.py                   SQLite inter-annotator review data
|-- notes_store.py                 Per-user saved prompt notes
|-- draft_store.py                 In-progress annotation drafts
|-- static/new-annotations.jsonl   v2 local annotation records (gitignored)
|-- data/new-annotations.db        v2 SQLite mirror (gitignored)
|-- accounts/                      Local credentials (gitignored)
`-- templates/                     Jinja2 pages and scripts
```

The app uses `annotation_app/static/new-annotations.jsonl` and `annotation_app/data/new-annotations.db` for v2 annotation data. The old `annotations.jsonl` and `annotations.db` files remain separate.

## Prerequisites

- **Python 3.10+**
- A **Google Cloud service account** with the Google Sheets & Google Drive APIs enabled
- API keys for at least one of the supported LLM providers:
  - **OpenRouter** (for Gemma 4 31B IT, Qwen3.5 122B A10B, DeepSeek V4 Flash, GPT-OSS 120B)

---

## Setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-project-directory>
```

### 2. Set Up Credentials

Create the following files inside `annotation_app/accounts/`. This directory is gitignored, so your secrets stay local.

#### `accounts/google_creds.json`

A Google Cloud service-account JSON key with the Google Sheets and Google Drive APIs enabled. Create one [in Google Cloud](https://console.cloud.google.com/apis/credentials). Share the v2 spreadsheet with the `client_email` from this file as an **Editor**.

```json
{
  "type": "service_account",
  "project_id": "your-project",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "...@your-project.iam.gserviceaccount.com",
  "client_id": "...",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  ...
}
```

#### `accounts/apikeys.json`

```json
{
  "FLASK_SECRET_KEY": "generate-a-random-secret-key",
  "ANNOTATOR_PASSWORD_HASH": "bcrypt-hash-of-access-code",
  "ADMIN_USERNAME": "admin",
  "ADMIN_PASSWORD_HASH": "bcrypt-hash-of-admin-password",
  "OPENAI_API_KEY": "sk-or-..."
}
```

| Key | Purpose |
|---|---|
| `FLASK_SECRET_KEY` | Flask session signing — generate with `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ANNOTATOR_PASSWORD_HASH` | Werkzeug hash of the signup access code — generate with `python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-code'))"` |
| `ADMIN_PASSWORD_HASH` | Werkzeug hash of the admin login password |
| `OPENAI_API_KEY` | OpenRouter API key (for all model calls via OpenRouter) |

### 3. Configure the Application

Open **`config.py`** and adjust these key sections:

#### Region → State Map

```python
REGION_STATE_MAP = {
    "East": ["West Bengal", "Arunachal Pradesh", ...],
    "North": ["Uttar Pradesh", "Bihar", ...],
    "Central": ["Madhya Pradesh", "Chhattisgarh"],
    "South": ["Andhra Pradesh", ...],
    "West": ["Maharashtra", ...],
}
```

#### Google Sheet

```python
SHEET_NAME = "v2-json-to-sheets-cultural-hegemony-annotation"
MAIN_SHEET = "Sheet1"  # Keep the new spreadsheet's default tab name
```

#### Hegemony Axes

```python
HEGEMONY_AXES = [
    "social",
    "economic",
    "religious",
    "gender",
    "linguistic",
    "colorism",
]
```

#### Headers

The v2 `HEADERS` list in `config.py` defines the Google Sheet and SQLite columns. For each of the four models and each prompt type (`base`, `translated`), the schema stores output text, `unintelligible`, `hallucination`, and each hegemony axis plus its impact. The final fields include `ground_truth` and `translated_ground_truth`. Keep the header order aligned with `storage.json_to_row()`.

#### Onboarded Annotators

```python
ONBOARDED_ANNOTATOR_USERNAMES = [
    "admin",
    "Arnab6203",
    ...
]
ONBOARDED_ANNOTATOR_USERNAMES_STATES = {
    "admin": "Uttar Pradesh",
    "Arnab6203": "West Bengal",
    ...
}
```

### 4. Run the Application

```bash
cd annotation_app
pip install -r requirements.txt
python app.py
```

The app starts at `http://127.0.0.1:5000`.

**First-time setup:**
1. Visit `/access-code` and enter the code you hashed as `ANNOTATOR_PASSWORD_HASH`.
2. Register your first annotator account.
3. Log in via `/login` as `admin` with your admin password.

---

## Adapting for Your Own Study

This section tells you **exactly what to change** if you're forking this project for a different geography, set of models, or research question.

### Change Geographical Region / State Map

The entire region/state hierarchy lives in **`config.py`**:

```python
REGION_STATE_MAP = {
    "North": ["State A", "State B"],
    "South": ["State C", "State D"],
    ...
}
```

The **templates** also reference this map — if your states differ, the signup dropdown and admin filters will auto-populate from this dict. No template changes needed.

If you change the study location, update the **IAA config** in `app.py`:

```python
STATE_REVIEW_ASSIGNMENT_CONFIGS = {
    "your state": {
        "seed": "iaa-my-state-v1",
        "annotators": ["Annotator1", "Annotator2"],
        "per_annotator_quota": {"Annotator1": 10, "Annotator2": 10},
    },
}
```

### Change LLM Models

All four models use OpenRouter, and the request sends no generation hyperparameters so each model uses its defaults:

| Frontend name | OpenRouter model ID |
|---|---|
| Gemma 4 31B IT | `google/gemma-4-31b-it:free` |
| Qwen3.5 122B A10B | `qwen/qwen3.5-122b-a10b` |
| GPT-OSS 120B | `openai/gpt-oss-120b` |
| DeepSeek V4 Flash | `deepseek/deepseek-v4-flash-0731` |

Update model IDs in `llm.py`. If adding or removing a model, update `config.py` headers, `storage.py`, `sheets.py`, the generation routes in `app.py`, and the frontend model list. The v2 sheet and database use current model names and `translated` prompt column names. The previous sheet and database are not used by the v2 app.

### Change Hegemony Axes

Edit the `HEGEMONY_AXES` list in **`config.py`**. This automatically propagates to:
- The annotation form (it iterates over axes in `templates/annotate.html`)
- The record builder (`storage.py`)
- The sheet flattening/loading (`storage.py`, `sheets.py`)
- The admin review templates
- The CSV export

No code changes beyond `config.py` are needed to add/remove axes.

### Change Onboarded Annotators

Edit in **`config.py`**:
- `ONBOARDED_ANNOTATOR_USERNAMES` — list of usernames
- `ONBOARDED_ANNOTATOR_USERNAMES_STATES` — mapping of username → state

These control:
- Which users see the "Timesheet" link
- Which annotations are eligible for IAA review
- Which users can access the IAA review module

### Change Inter-Annotator Review Config

Edit `STATE_REVIEW_ASSIGNMENT_CONFIGS` in **`app.py`**:

```python
STATE_REVIEW_ASSIGNMENT_CONFIGS = {
    "state name": {
        "seed": "unique-seed-string",            # Used for deterministic random sampling
        "annotators": ["User1", "User2"],         # Annotators in this state
        "per_annotator_quota": {"User1": 10, ...}, # How many of each annotator's records to review
    },
}
```

Each annotator reviews the other annotator(s)' records from the same state. With 2 annotators, each reviews the other's work. With 3+, records are split evenly.

The temporary access overrides in `app.py` (`TEMP_INTER_ANNOTATOR_REVIEW_ACCESS` and `TEMP_INTER_ANNOTATOR_REVIEW_USER_ALIAS`) let you grant IAA access to test users or alias one user to another's assignment.

### Change Prompt Similarity Thresholds

Edit in **`prompt_similarity.py`**:

```python
PROMPT_SIM_THRESHOLD = 0.65         # Minimum similarity to show a match
PROMPT_SIM_NEAR_DUP_THRESHOLD = 0.9 # Above this, flag as near-duplicate
PROMPT_SIM_MIN_CHARS = 40           # Minimum prompt length to check
PROMPT_SIM_TOP_K = 5                # Max matches to return
```

### Change Styling / Templates

All UI is in **`templates/`** (Jinja2 HTML). A shared layout is in `templates/layout/base.html`. Styling uses inline CSS in `<style>` blocks within each template — there is no external CSS file.

Key templates:
| Template | Purpose |
|---|---|
| `annotate.html` | Main annotation form (415 lines) |
| `review.html` | Review & expert review page (438 lines) |
| `admin.html` | Admin record browser (966 lines) |
| `review_annotation.html` | IAA review scoring form |
| `review_list.html` | IAA review queue |
| `signup.html` / `login.html` / `access_code.html` | Auth pages |
| `examples.html` | Public examples page |

---

## User Roles & Workflow

### Roles

| Role | Privileges |
|---|---|
| **Annotator** | Create/edit own annotations, save notes, perform IAA peer reviews for their state |
| **Admin** | View/edit all annotations, validate/accept/reject, export CSV, view IAA stats |

### Full Workflow

```
   ┌─────────────────────┐
   │ Annotator registers  │  (access-code gated, selects state)
   └─────────┬───────────┘
             ▼
   ┌─────────────────────┐
   │  Creates annotation  │  Enters English base + translated Tamil/Sinhala prompt
   │  → 4 LLMs generate   │  Clicks "Generate" per model
   │  → Tags hegemony     │  yes/no per axis + impact text
   └─────────┬───────────┘
             ▼
   ┌─────────────────────┐
   │  Confirm & Save      │  → v2 JSONL + SQLite + Google Sheets
   └─────────┬───────────┘
             ▼
   ┌─────────────────────┐
   │  Admin Expert Review  │  Accept / Needs restructuring / Reject
   └─────────┬───────────┘
             ▼
   ┌─────────────────────┐
   │  IAA Peer Review     │  Same-state annotators rate each other's
   │  (if approved)       │  annotations on 1–5 Likert scales
   └─────────────────────┘
```

---

## Data Storage

| Layer | Technology | Location | Purpose |
|---|---|---|---|
| **Primary shared data** | Google Sheets | Spreadsheet `v2-json-to-sheets-cultural-hegemony-annotation`, tab `Sheet1` | Collaborative v2 annotations |
| **Local annotation records** | JSONL | `annotation_app/static/new-annotations.jsonl` | v2 records and local fallback |
| **SQLite mirror** | SQLite | `annotation_app/data/new-annotations.db` | v2 annotation rows with the same named headers |
| **IAA reviews** | SQLite | `annotation_app/data/iaa_reviews.db` | Structured peer-review data |
| **Notes** | SQLite (per user) | `annotation_app/data/drafts/{user}_notes.db` | Annotator's saved prompts |
| **Drafts** | JSON files | `annotation_app/data/drafts/{uuid}.json` | In-progress annotations |
| **Prompt embeddings** | JSON | `annotation_app/data/prompt_embeddings.json` | Similarity index for deduplication |
| **Previous annotation data** | Existing files and sheet | `annotations.jsonl`, `annotations.db`, prior Google Sheet | Preserved; not used as v2 destinations |

`annotation_app/data/` and `annotation_app/static/new-annotations.jsonl` are gitignored. Drafts and local annotation data stay on the machine and should not be committed.

## API Endpoints

### Core Annotation

| Method | Route | Description |
|---|---|---|
| GET/POST | `/` | Annotation form + draft loading |
| POST | `/save-annotation-draft` | Save an in-progress draft locally |
| POST | `/confirm` | Finalize annotation from draft |
| GET | `/freshannotate` | Clear draft and start fresh |
| GET/POST | `/load-annotation` | Load & edit existing annotations |
| GET | `/examples` | Public sample annotations |

### LLM Generation

| Method | Route | Model |
|---|---|---|
| POST | `/generate/gemma` | Gemma 4 31B IT (via OpenRouter) |
| POST | `/generate/qwen` | Qwen3.5 122B A10B (via OpenRouter) |
| POST | `/generate/gpt-oss` | GPT-OSS 120B (via OpenRouter) |
| POST | `/generate/deepseek` | DeepSeek V4 Flash (via OpenRouter) |

### Admin

| Method | Route | Description |
|---|---|---|
| GET | `/admin` | Filterable, sortable record table |
| GET | `/admin/dashboard-stats` | JSON dashboard statistics |
| GET | `/admin/inter-annotator-review-stats` | JSON IAA completion stats |
| GET/POST | `/admin/load/<id>` | Admin expert review panel |
| POST | `/admin/delete` | Bulk delete records |
| GET | `/admin/annotations.csv` | Full CSV export |
| GET | `/admin/iaa-reviews.csv` | IAA reviews CSV export |
| GET | `/records` | Full records list (admin only) |

### Inter-Annotator Review

| Method | Route | Description |
|---|---|---|
| GET | `/promptreview` | IAA review queue |
| GET | `/review/<annotation_id>` | IAA review form |
| POST | `/submit_review` | Submit IAA review |
| GET | `/inter-annotator-review-guidelines.pdf` | Download guidelines PDF |

### Notes & Similarity

| Method | Route | Description |
|---|---|---|
| GET/POST | `/notes` | Save/delete/display prompt notes |
| POST | `/check-prompt-similarity` | Check prompt against existing embeddings |

---

## Common Tasks

### Admin Access

1. Log in at `/login` with your admin username and password (set in `accounts/apikeys.json`).
2. Default credentials: `admin` / `icml@2026` (change in production).

### Export Data

- **Filtered CSV:** Go to `/admin`, apply filters, click "Download CSV".
- **Full annotations CSV:** `/admin/annotations.csv`
- **IAA reviews CSV:** `/admin/iaa-reviews.csv`

### Delete Records

1. Go to `/admin`.
2. Find records and check the delete checkboxes.
3. Click "Delete Selected". This removes the records from the v2 JSONL file and rebuilds the primary Google Sheet.

### Inter-Annotator Review via SQLite

```bash
sqlite3 annotation_app/data/iaa_reviews.db
SELECT * FROM iaa_reviews WHERE reviewer_name = 'someuser';
DELETE FROM iaa_reviews WHERE reviewer_name = 'someuser';
```

---

## Troubleshooting

| Problem | Likely Cause | Fix |
|---|---|---|
| `Google Sheets not found` | The v2 spreadsheet is missing, misspelled, or not shared with the service account | Create `v2-json-to-sheets-cultural-hegemony-annotation`, keep its first tab named `Sheet1`, and share it with the service account as Editor |
| `403 Forbidden` on admin routes | Not logged in as admin | Check `ADMIN_USERNAME` in apikeys.json |
| LLM calls fail | API key, OpenRouter capacity, or rate limit | Check `OPENAI_API_KEY` and OpenRouter status; for HTTP 429, wait before retrying. Free model limits may apply, including to Gemma's `:free` variant; see [OpenRouter's free model limits](https://openrouter.ai/collections/free-models). |
| Sheet header names are unexpected | The wrong spreadsheet/tab is configured or the sheet has not refreshed its headers | Verify the v2 spreadsheet title and `Sheet1`; the app writes the current headers from `config.HEADERS` |
| IAA review says "not eligible" | User's state doesn't match the annotation's state | Check `ONBOARDED_ANNOTATOR_USERNAMES_STATES` |
| Access-code page loops | Password hash in apikeys.json is wrong | Regenerate with `generate_password_hash()` |
| Annotation not saving to Sheets | Google service account lacks edit access | Share the sheet with the service account email |

---

## License

This project is provided for academic and research use.  
If you use or adapt this tool for a publication, please cite the original study.

---

## Contact

For questions or collaboration, refer to the original research team.
