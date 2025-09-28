
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from typing import Union, Optional
import models
import ocr
import llm_services
import string

app = FastAPI()


# 1. SHARED PROCESSING LOGIC
# We put the core logic here to avoid repeating code.

def run_processing_logic(raw_text: str):
    if not raw_text:
        return models.ErrorOutput(reason="Could not extract text from the source.")

    normalized_tests_as_dicts = llm_services.get_structured_data(raw_text)
    
    if not normalized_tests_as_dicts:
        return models.ErrorOutput(reason="No medical tests could be identified.")

    try:
        normalized_tests = [models.NormalizedTest(**test_dict) for test_dict in normalized_tests_as_dicts]
    except Exception as e:
        print(f"Pydantic validation error: {e}")
        return models.ErrorOutput(reason="AI returned data in an invalid format.")

    translator = str.maketrans('', '', string.punctuation)
    clean_raw_text = raw_text.lower().translate(translator)

    for test in normalized_tests:
        clean_test_name = test.name.lower().translate(translator)
        words_in_test_name = clean_test_name.split()
        all_words_present = all(word in clean_raw_text for word in words_in_test_name)
        if not all_words_present:
            return models.ErrorOutput(reason=f"Hallucinated test detected: '{test.name}' words not found in input.")

    summary = llm_services.generate_summary(normalized_tests)
    
    return models.FinalOutput(
        tests=normalized_tests,
        summary=summary,
        status="ok"
    )

# 2. TWO CLEAR AND SIMPLE ENDPOINTS


@app.post("/process-text/", response_model=Union[models.FinalOutput, models.ErrorOutput], tags=["Processing"])
async def process_report_text(text: str = Form(...)):
    """Processes a medical report submitted as plain text."""
    return run_processing_logic(text)


@app.post("/process-image/", response_model=Union[models.FinalOutput, models.ErrorOutput], tags=["Processing"])
async def process_report_image(file: UploadFile = File(...)):
    """Processes a medical report submitted as an image file."""
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")
    
    raw_text = ocr.extract_text_from_image(file)
    return run_processing_logic(raw_text)