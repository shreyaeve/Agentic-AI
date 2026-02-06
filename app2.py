from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize the client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Define your config
config = types.GenerateContentConfig(
    max_output_tokens=150,
    temperature=0.5
)

# Initialize the chat session
# Note: Initial instructions are usually better as 'system_instruction' 
# but putting them in history works too.
chat = client.chats.create(
    model="gemini-2.5-flash", 
    history=[
        {"role": "user", "parts": [{"text": "you are a helpful assistant."}]}
    ]
)

while True:
    user_input = input("Enter a prompt (or 'exit' to quit): ")
    if user_input.lower() == 'exit':
        break

    # Use the send_message method of the chat object
    response = chat.send_message(
        message=user_input,
        config=config
    )
    
    print("Generated Content:", response.text)