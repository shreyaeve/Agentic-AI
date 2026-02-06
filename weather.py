
#we are building an ai tool to check weather of a city given by user
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()
# Initialize the client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Define your configuration for generating content
config = types.GenerateContentConfig(
    max_output_tokens=150,
    temperature=0.5
)
# create a tool to get weather of a city
def get_weather(city: str) -> str:
    """Get the current weather of a city."""
    # In a real implementation, you would call a weather API here.
    # For demonstration, we'll return a mock response.
    weather_data = {
        "New York": "Sunny, 25°C",
        "Los Angeles": "Cloudy, 22°C",
        "Chicago": "Rainy, 18°C",
    }
    return weather_data.get(city, "Weather data not available for this city.")

# Tool schema
weather_fn = types.FunctionDeclaration(
    name="get_weather",
    description="Get the current weather of a city",    
    parameters={
        "type": "object",
        "properties": {
            "city": {"type": "string"},
        },
        "required": ["city"],
    },
)

# Create the tool
weather_tool = types.Tool(function_declarations=[weather_fn])
#take prompt from user to get weather of a city
prompt = input("Enter the city name to get weather information: ")

# Use the send_message method of the chat object
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
    config=types.GenerateContentConfig(tools=[weather_tool]),
)   
# Check if the response includes a function call
for part in response.candidates[0].content.parts:
    if part.function_call:
        print(f"Tool called: {part.function_call.name}")
        print(f"Arguments: {part.function_call.args}")  
        args = part.function_call.args
        # Execute the tool function
        city = args.get("city", "")
        print(f"Executing tool for city: {city}")
        result = get_weather(city)
        print(f"Result: {result}")
        break
else:
    print("Model answered directly:")
    print(response.text)    
    