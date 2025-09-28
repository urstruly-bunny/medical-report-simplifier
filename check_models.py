# check_models.py (Secure Version)
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

# Securely load the API key from the environment
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=api_key)

print("Available models that support 'generateContent':")
for m in genai.list_models():
  if 'generateContent' in m.supported_generation_methods:
    print(f" - {m.name}")