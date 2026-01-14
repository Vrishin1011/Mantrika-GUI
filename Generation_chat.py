from google import genai
import os
from dotenv import load_dotenv

load_dotenv("key.env")

# The client gets the API key from the environment variable `GEMINI_API_KEY`.

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chat = client.chats.create(model="gemini-2.5-flash")

while True:
    cont1 = input("Enter Contents: ")
    if cont1 == 'exit':
        break
    
    
    response = chat.send_message(cont1)
    print(response.text)