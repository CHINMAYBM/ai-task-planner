
from google import genai
from google.genai import errors
from config import GEMINI_API_KEY, GEMINI_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)

print("Connecting to Gemini AI...")
print(f"Model: {GEMINI_MODEL}")

try:
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents="""
        Break down the goal of building an e-commerce website
        into 5 logically ordered actionable tasks.

        For each task, provide:
        1. Task name
        2. Description
        3. Estimated completion time
        """
    )

    print("\nGemini AI Response:")
    print("-" * 50)
    print(response.text)
    print("-" * 50)

except errors.APIError as e:
    print(f"\nGemini API Error: {e}")

except Exception as e:
    print(f"\nUnexpected Error: {e}")
