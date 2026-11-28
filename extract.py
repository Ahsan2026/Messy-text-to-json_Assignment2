import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schema import Extracted

MAX_ATTEMPTS = 3


def load_prompt() -> str:
    prompt_path = Path(__file__).resolve().parent / "prompts" / "extract.txt"
    return prompt_path.read_text(encoding="utf-8")


def extract_job_post(
    messy_text: str,
    system_prompt: str,
    client: genai.Client,
    model_name: str,
) -> Extracted:
    last_error: str | None = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"[attempt {attempt}/{MAX_ATTEMPTS}] Calling model...", file=sys.stderr)

        prompt_parts = [f'Messy job post text:\n"""\n{messy_text}\n"""']
        if last_error is not None:
            prompt_parts.append(
                f"Previous attempt {attempt - 1} failed validation with error:\n"
                f"{last_error}\n"
                "Return corrected JSON that strictly satisfies the schema."
            )

        try:
            response = client.models.generate_content(
                model=model_name,
                contents="\n\n".join(prompt_parts),
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=Extracted,
                    temperature=0.0,
                ),
            )

            raw_output = response.text
            if not raw_output:
                raise ValueError("Model returned an empty response.")

            validated = Extracted.model_validate_json(raw_output)
            print(f"[attempt {attempt}/{MAX_ATTEMPTS}] Validation passed.", file=sys.stderr)
            return validated

        except (ValidationError, ValueError, Exception) as exc:
            last_error = str(exc)
            print(
                f"[attempt {attempt}/{MAX_ATTEMPTS}] Validation/runtime error: {last_error}",
                file=sys.stderr,
            )

    print(
        f"Error: Failed to extract valid Extracted JSON after {MAX_ATTEMPTS} attempts.",
        file=sys.stderr,
    )
    sys.exit(1)


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Extract structured job post JSON from messy text.")
    parser.add_argument("text", help="Messy job post text")
    parser.add_argument(
        "--model",
        default=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        help="Gemini model name (default: gemini-3.5-flash-lite)",
    )
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in .env or environment.", file=sys.stderr)
        sys.exit(1)

    system_prompt = load_prompt()
    client = genai.Client(api_key=api_key)

    result = extract_job_post(
        messy_text=args.text,
        system_prompt=system_prompt,
        client=client,
        model_name=args.model,
    )
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()