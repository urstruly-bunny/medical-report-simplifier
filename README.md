# AI-Powered Medical Report Simplifier

This project is a backend service built with FastAPI that processes medical lab reports (from text or images) and returns a simplified, patient-friendly summary of the results.

## Architecture

The application follows a simple, robust pipeline:

1.  **API Endpoints**: Two endpoints (`/process-text/` and `/process-image/`) receive the data.
2.  **OCR Service**: For image inputs, Tesseract-OCR is used to extract the raw text.
3.  **AI Normalization**: The raw text is sent to the Google Gemini model, which extracts medical tests into a structured JSON format, correcting typos and normalizing names.
4.  **Validation & Guardrails**: The application validates the AI's response and runs a series of guardrails to ensure the results are consistent with the source document, preventing AI hallucinations.
5.  **AI Summarization**: The validated data is used to generate a simple, one-sentence summary for the patient.
6.  **Final Response**: The structured data and summary are returned as a JSON object.

## Setup and Installation

### Prerequisites

* Python 3.9+
* Tesseract-OCR Engine (must be installed on your system and available in your PATH)

### Installation Steps

1.  **Clone the repository:**
    ```bash
    git clone <your-github-repo-url>
    cd <your-repo-name>
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv myvenv
    myvenv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your environment variables:**
    * Create a file named `.env` in the root of the project.
    * Add your Google AI API key to it:
        ```
        GOOGLE_API_KEY="your_api_key_here"
        ```

## Running the Application

To run the server locally, use the following command from the root directory:

```bash
uvicorn main:app --reload

The API will be available at http://127.0.0.1:8000. You can access the interactive documentation at http://127.0.0.1:8000/docs




### API Usage Examples
You can use curl or any API client like Postman to interact with the endpoints.

1. Process Text Input
Endpoint: POST /process-text/

curl Command:
curl -X POST "[http://127.0.0.1:8000/process-text/](http://127.0.0.1:8000/process-text/)" \
-H "Content-Type: multipart/form-data" \
-F "text=CBC: Hmglobin 10.2 g/dL (Low), WBC 11200 /uL (Hgh)"


2. Process Image Input
Endpoint: POST /process-image/

curl Command:
curl -X POST "[http://127.0.0.1:8000/process-image/](http://127.0.0.1:8000/process-image/)" \
-H "Content-Type: multipart/form-data" \
-F "file=@/path/to/your/report_image.jpg"