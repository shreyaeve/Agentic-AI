#make a menu database for resturant.py
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize the client
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
 



menu_db = {
    "vegetarian": [
        {"name": "Vegetable Stir Fry", "price": 8.50},
        {"name": "Mushroom Risotto", "price": 10.00},
        {"name": "Caprese Salad", "price": 7.50}
    ],
    "non_vegetarian": [
        {"name": "Grilled Chicken", "price": 12.00},
        {"name": "Beef Burger", "price": 11.50},
        {"name": "Fish and Chips", "price": 13.00}
    ]
}

#define a function to get menu based on preference
def get_menu(preference: str):
    return menu_db.get(preference.lower(), [])
#define a function to place order
def place_order(item_name: str, preference: str):
    menu = get_menu(preference)
    for item in menu:
        if item["name"] == item_name:
            return f"Order placed for {item_name} at ${item['price']:.2f}"
    return "Item not found in the menu."

#memory 
memory={"goal":"buy a veg lunch", "budget":150, "preference":"vegetarian", "attempted":[], "goal_achieved": False }

#define ai planner and executor functions in resturant.py
def ai_planner(memory):
    prompt =f"""
    you are an AI planning agent for restaurant orders.
        goal: {memory['goal']}
    constraints: budget ${memory['budget']}, preference {memory['preference']}
        donot repeat failed items
        
    menu: {get_menu(memory['preference'])}
    
    tasks: choose the best item from the menu within budget
    
    rules: 
    - respond only with the item name
    - no explanations                             "
    -choose intelligently based on budget and preference
    """
    
    
    response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
    config=types.GenerateContentConfig(max_output_tokens=500)
    )
    return response.text.strip()


def lunch_agent(item_name, memory):
    print("Welcome to the lunch ordering agent!")

    while not memory["goal_achieved"]:
        choice = ai_planner(memory)
        print(f"AI Planner chose: {choice}")

        item= next((item for item in get_menu(memory['preference']) if item["name"] == choice), None)
        if item is None:
            print("Item not found in the menu.")
            continue

        if choice in memory["attempted"]:
            print("This item has already been attempted.")
            continue
        if item["price"] > memory["budget"]:
            print("Item exceeds budget. Choosing again.")
            continue
        if item["price"] <= memory["budget"]:
            order_result = place_order(choice, memory['preference'])
            print(order_result)
            memory["attempted"].append(choice)
            memory["budget"] -= item["price"]
            if memory["budget"] <= 0:
                memory["goal_achieved"] = True
        memory["attempted"].append(choice)
        result = lunch_agent(choice, memory)
        print(result)
        if "confirmed" in result.lower():
            memory["goal_achieved"] = True
    print("thank you for using the lunch ordering agent!")

if __name__ == "__main__":
    lunch_agent(None, memory)

