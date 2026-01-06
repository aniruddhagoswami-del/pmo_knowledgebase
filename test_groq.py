from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

# Using the key user provided
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

print(f"Testing Groq Key: {GROQ_API_KEY[:10]}...")

try:
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Hello, are you working?",
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    print("Success! Response:")
    print(chat_completion.choices[0].message.content)
except Exception as e:
    print(f"Error: {e}")
