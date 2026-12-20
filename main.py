from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # loads OPENAI_API_KEY from .env
client = OpenAI()

prompt = input("Prompt: ")
response = client.responses.create(model="gpt-6-luna", input=prompt)
print(response.output_text)