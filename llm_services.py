import os
import json
import google.generativeai as genai
from models import NormalizedTest
from dotenv import load_dotenv

# This line reads the variables from your .env file
load_dotenv()

# --- IMPORTANT ---
# Securely load the API key from the environment
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=api_key)


# Set up the model
generation_config = {
  "temperature": 0.2,
  "top_p": 1,
  "top_k": 1,
  "max_output_tokens": 8192,
  "response_mime_type": "application/json", # This is crucial for structured output
}

model = genai.GenerativeModel(
    model_name="gemini-pro-latest",
    generation_config=generation_config
)

def get_structured_data(raw_text: str) -> list:
    """
    Uses the Gemini model to extract, clean, and normalize medical tests from raw text.
    """
    prompt = f"""
    Strictly analyze the following text and extract any medical test results.
    For each test:
    1. For the 'name' field, keep the wording as close to the source text as possible. You may correct obvious OCR typos (e.g., 'Hmglobin' -> 'Hemoglobin'), but do NOT expand abbreviations (e.g., 'stim' should remain 'stim').
    2. Extract the numeric 'value', 'unit', and 'status' (low, high, or normal).
    3. Provide a typical reference range.
    Return ONLY a valid JSON array of objects based on this schema:
    [{{"name": "string", "value": float, "unit": "string", "status": "string", "ref_range": {{"low": float, "high": float}}}}]

    Text: "{raw_text}"
    """
    try:
        response = model.generate_content(prompt)
        
        # --- THIS IS THE KEY FIX ---
        # We now parse the JSON string into a Python list
        return json.loads(response.parts[0].text)

    except (json.JSONDecodeError, AttributeError, ValueError) as e:
        # This catches errors if the model returns invalid JSON or an unexpected response
        print(f"Error parsing JSON from LLM response: {e}")
        print(f"Raw response was: {response.parts[0].text if 'response' in locals() and response.parts else 'No response text'}")
        return [] # Return an empty list on failure
    except Exception as e:
        print(f"An unexpected error occurred during LLM call: {e}")
        return [] # Return an empty list on failure

def generate_summary(normalized_tests: list) -> str:
    """
    Uses the Gemini model to generate a patient-friendly summary.
    """
    # Convert the list of Pydantic objects to a simpler list of dicts for the prompt
    test_details_list = [test.model_dump() for test in normalized_tests]

    summary_prompt = f"""
    Based on these structured medical test results: {test_details_list}.
    Write a brief, one-sentence summary for a patient.
    Do not diagnose diseases. Simply and clearly state the key findings.
    Example: "Your results show a low Hemoglobin and a high white blood cell count."

    Return ONLY the summary sentence as a plain string.
    """
    try:
        summary_response = model.generate_content(summary_prompt)
        return summary_response.parts[0].text.strip()
    except Exception as e:
        print(f"An error occurred during summary generation: {e}")
        return "Could not generate summary."