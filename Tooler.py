from google import genai
from google.genai.types import (
    FunctionDeclaration,
    Tool,
    GenerateContentConfig,
    Part,
    Content, 
)

client = genai.Client(api_key="AIzaSyCnkXWxrJGjdq3heTDSYWbOckiDX5AAWxk")

# # Tool implementation
def calculator(a: float, b: float, operation: str):
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        if b == 0:
            raise ValueError("Division by zero")
        return a / b
    raise ValueError("Invalid operation")

# #simulate a sample user dictionary to create a new tool db which has user id and user name

#  Tool schema for calculator
calculator_fn = FunctionDeclaration(
    name="calculator",
    description="Perform basic arithmetic operations",
    parameters={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"},
            "operation": {
                "type": "string",
                "enum": ["add", "subtract", "multiply", "divide"],
            },
        },
        "required": ["a", "b", "operation"],
    },
)

calTool = Tool(function_declarations=[calculator_fn])

prompt = "Calculate the multiply of 15 and 30."



user_db = {
    "user1": "Alice",
    "user2": "Bob",
    "user3": "Charlie",
}

# #create a function to get user name by user id, this is used in tool
def get_user_name(user_id: str):
    return user_db.get(user_id, "Unknown User") 

# Tool schema
user_id_fn = FunctionDeclaration(
    name="get_user_name",
    description="Get the name of a user by their user ID",
    parameters={
        "type": "object",
        "properties": {
            "user_id": {"type": "string"},
        },
        "required": ["user_id"],
    },
)

dbtool = Tool(function_declarations=[user_id_fn])


#prompt to get user name
prompt = "Get the name of the user with ID 'user2'."

# Step 1: Ask Gemini
MODEL_NAME = "gemini-2.5-flash"

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=prompt,
    config=GenerateContentConfig(tools=[dbtool, calTool]),
)

#  Step 2: Execute tool if requested
for part in response.candidates[0].content.parts:
    if part.function_call:
        print(f" Tool called: {part.function_call.name}")
        print(f" Arguments: {part.function_call.args}")
        
        args = part.function_call.args

        result = get_user_name(
            user_id=args["user_id"],
        )
        
        print(f" Tool result: {result}")

        # Step 3: Send tool result back WITH conversation history
        final_response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                Content(role="user", parts=[Part(text=prompt)]), 
                Content(role="model", parts=response.candidates[0].content.parts),
                Content(
                    role="user",
                    parts=[
                        Part.from_function_response(
                            name="get_user_name",
                            response={"user_name": result},
                        )
                    ],
                ),
            ],
            config=GenerateContentConfig(tools=[dbtool, calTool]),
        )

        print("\n Final Answer:")
        print(final_response.text)
        break   
else:
    print("Model answered directly:")
    print(response.text)    

# Step 1: Ask Gemini
MODEL_NAME = "gemini-2.5-flash"

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=prompt,
    config=GenerateContentConfig(tools=[dbtool, calTool]),
)

#  Step 2: Execute tool if requested
for part in response.candidates[0].content.parts:
    if part.function_call:
        print(f" Tool called: {part.function_call.name}")
        print(f" Arguments: {part.function_call.args}")
        
        args = part.function_call.args

        result = calculator(
            a=args["a"],
            b=args["b"],
            operation=args["operation"],
        )
        
        print(f" Tool result: {result}")

        # Step 3: Send tool result back WITH conversation history
        final_response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                Content(role="user", parts=[Part(text=prompt)]), 
                Content(role="model", parts=response.candidates[0].content.parts),
                Content(
                    role="user",
                    parts=[
                        Part.from_function_response(
                            name="calculator",
                            response={"result": result},
                        )
                    ],
                ),
            ],
            config=GenerateContentConfig(tools=[calTool,dbtool]),
        )

        print("\n Final Answer:")
        print(final_response.text)
        break
else:
    print("Model answered directly:")
    print(response.text)


# from google import genai
# import os

# # 1. Define functions with Docstrings (The SDK generates the schema for you)
# def calculator(a: float, b: float, operation: str) -> float:
#     """Performs arithmetic: add, subtract, multiply, or divide."""
#     ops = {"add": a+b, "subtract": a-b, "multiply": a*b, "divide": a/b if b!=0 else 0}
#     return ops.get(operation, 0)

# def get_user_name(user_id: str) -> str:
#     """Get the name of a user by their user ID."""
#     user_db = {"user1": "Alice", "user2": "Bob", "user3": "Charlie"}
#     return user_db.get(user_id, "Unknown User")

# # 2. Initialize Client
# client = genai.Client(api_key="AIzaSyCnkXWxrJGjdq3heTDSYWbOckiDX5AAWxk")

# # 3. Use a Chat Session with 'automatic' tool calling
# # This replaces all your manual loops and 'Part.from_function_response' logic.
# chat = client.chats.create(
#     model="gemini-2.5-flash",
#     config={"tools": [calculator, get_user_name]}
# )

# # Test both tools in sequence
# prompts = [
#     "Get the name of the user with ID 'user2'.",
#     "Calculate the multiply of 15 and 30."
# ]

# for p in prompts:
#     response = chat.send_message(p)
#     print(f"\nPrompt: {p}\nAnswer: {response.text}")