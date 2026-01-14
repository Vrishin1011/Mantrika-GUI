from google import genai
import os
from dotenv import load_dotenv

load_dotenv("key.env")

# The client gets the API key from the environment variable `GEMINI_API_KEY`.

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

cont1 = input("Enter Contents :")

response = client.models.generate_content_stream(
    model="gemini-2.5-flash", contents=cont1
)

for stream in response:
    print(stream.text)