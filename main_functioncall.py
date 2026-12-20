import json
import os

import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # loads OPENAI_API_KEY and OPENWEATHER_API_KEY from .env
client = OpenAI()
MODEL = "gpt-6-luna"

# 1. Describe the function to the model
tools = [
    {
        "type": "function",
        "name": "get_current_weather",
        "description": "Get the current weather for a city.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City and 2-letter country code, e.g. 'Paris,FR'. "
                    "For US cities include the state: 'Austin,TX,US'.",
                }
            },
            "required": ["city"],
            "additionalProperties": False,
        },
    }
]


def get_current_weather(city):
    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"q": city, "units": "metric", "appid": os.environ["OPENWEATHER_API_KEY"]},
        timeout=10,
    )
    return response.text  # JSON weather data, or a JSON error such as "city not found"


messages = [{"role": "user", "content": input("Prompt: ")}]
#STEP1 : CALLING MODEL WITH PROMPT AND TOOLS
response = client.responses.create(model=MODEL, input=messages, tools=tools)
print(response.output)
print("================================")

# 2. While the model asks for function calls, run them and send the results back
while calls := [item for item in response.output if item.type == "function_call"]:
    messages += response.output
    for call in calls:
        args = json.loads(call.arguments)
        print(f"[calling {call.name}({args})]")
        print("================================")
        messages.append(
            {
                "type": "function_call_output",
                "call_id": call.call_id,
# STEP 2 : CALLING FUNCTION AND RETURNING THE OUTPUT TO MODEL
                "output": get_current_weather(**args),
            }
        )
# STEP 3 : CALLING MODEL WITH PROMPT AND TOOLS
    response = client.responses.create(model=MODEL, input=messages, tools=tools)

# 3. Print the final answer
print(response.output_text)


## EXERCIESE
## WRITE ANOTHER FUNCTION FOR GETTING LATEST STOCK PRICE FOR A GIVEN STOCK SYMBOL USING YAHOO FINANCE API AND ADD IT TO THE TOOLS LIST. THEN CALL THE FUNCTION FROM THE MODEL AND RETURN THE OUTPUT BACK TO THE MODEL.