
import os
from dotenv import load_dotenv
from google import genai

# Step 1: Load environment variables
load_dotenv()

# Step 2: Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: Gemini API key not found!")
    print("Please check your .env file.")
    exit()

# Step 3: Connect to Gemini
try:
    client = genai.Client(api_key=api_key)

    # Step 4: Send a test question
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explain Artificial Intelligence in two simple sentences."
    )

    # Step 5: Display AI response
    print("\n========== AI StudyMate ==========")
    print("Gemini AI Response:")
    print(response.text)
    print("==================================")

except Exception as e:
    print("\nGemini API Error:")
    print(e)
