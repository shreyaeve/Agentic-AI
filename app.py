import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
load_dotenv()

client= genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Write a short story about a robot learning to love.",
    config=types.GenerateContentConfig(
    max_output_tokens=200,
    temperature=0.7)
)
print("Generated Content:", response.text)