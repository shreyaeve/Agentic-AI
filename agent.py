#we are making a planner executer agent
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize the client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))



plan_prompt = """You are an AI agent 
creates a detailed plan to accomplish a given task.
Your plan should break down the task into clear, actionable steps."""

plan= client.models.generate_content(
    model="gemini-2.5-flash",
    contents=f"{plan_prompt}\nTask: Create a plan to build a simple website.")

# Filter out empty lines to avoid wasting API calls on whitespace
steps = [line.strip() for line in plan.text.split("\n") if line.strip()]

#create executor prompt for each step
for step in steps:
    # Skip lines that might be headers or conversational filler if they are too short
    if len(step) < 5: continue

    executor_prompt = f"""You are an AI agent that executes a given plan step by step.
    Provide a detailed explanation of how you would accomplish this specific step: "{step}"
    """

    executor_responses = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=executor_prompt )
    print(executor_responses.text)
