
# Messy Text to JSON — Job Posts Extractor

A command-line tool that converts noisy, unstructured job postings into clean, schema-validated JSON using Gemini structured output and Pydantic, retrying up to 3 attempts with validation error feedback when validation fails.

---

## 1. Domain & Goal

This project extracts structured hiring data from **job posts** (informal listings, abbreviations, recruiter messages, and partial posts) so downstream code can trust the output rather than parsing raw text.

- **Entry point:** `extract.py` at the repository root, run with `uv run extract.py "your messy text here"`
- **Schema (`schema.py`):** Pydantic model named `Extracted` with multiple fields and `Optional` / default values where messy text may omit details
- **Prompt (`prompts/extract.txt`):** Stored in its own file outside Python code, specifying how to handle missing fields, normalization, and untrusted/prompt-injection inputs

### Output Streams

| Stream | Description |
|---|---|
| **stdout** | Prints **only** the validated JSON object so automated scripts can parse it cleanly |
| **stderr** | Prints attempt logs, validation/runtime errors, and failure messages |

### Retry Mechanism

Sends validation errors back to the model and retries up to **3 attempts** total; if all attempts fail, logs a clear error to `stderr` and exits with a non-zero status.

---

## 2. Project Structure

| File / Folder | Description |
|---|---|
| `extract.py` | CLI entry point, prompt loader (`prompts/extract.txt`), Gemini structured-output call, Pydantic validation, and 3-attempt retry loop |
| `schema.py` | `Extracted` Pydantic model for job postings |
| `prompts/extract.txt` | External prompt file with rules for missing values, normalization, and untrusted inputs |
| `outputs/` | Saved JSON outputs from job-post samples and edge cases |
| `pyproject.toml` & `uv.lock` | Project dependencies and environment managed with `uv` |
| `.env` | Local file storing `GEMINI_API_KEY` (ignored via `.gitignore`; never committed to Git) |

---

## 3. Schema (`schema.py`)

The `Extracted` model defines 9 fields for job posts, using `Optional` (defaulting to `None`) or empty lists (`[]`) where a posting may omit a value:

| Field | Type | Description |
|---|---|---|
| `job_title` | `Optional[str]` | Role or job title if stated |
| `company_name` | `Optional[str]` | Hiring company or organization name if stated |
| `location` | `Optional[str]` | City, region, or country if mentioned |
| `work_mode` | `Optional[Literal["remote", "hybrid", "onsite"]]` | Work setup if clearly stated |
| `employment_type` | `Optional[Literal["full-time", "part-time", "contract", "internship"]]` | Employment type if stated |
| `salary_info` | `Optional[str]` | Pay range, salary, or stipend if mentioned |
| `required_skills` | `list[str]` | Requested technical or domain skills, defaulting to `[]` |
| `min_experience_years` | `Optional[float]` | Minimum years of experience required if stated |
| `application_info` | `Optional[str]` | Application email, link, or instructions if given |

---

## 4. Setup & How to Run (Fresh Clone)

### Step 1: Clone the Repository and Enter the Directory

```bash
git clone https://github.com/Ahsan2026/Messy-text-to-json_Assignment2.git

cd Messy-text-to-json_Assignment2
```

### Step 2: Install Dependencies with uv

```bash
uv sync
```

### Step 3: Create a `.env` File

Create a `.env` file at the repository root with your Gemini API key.

### Step 4: Run the Tool on Messy Job Post Text

```bash
uv run extract.py "urgent!! python/fastapi dev needed @ lahore hybrid 2d/wk, postgres + redis, 2+ yrs exp, 130k-160k pkr. cv -> hr@stackforge.pk" 2> $null > outputs\sample_1.json
```
