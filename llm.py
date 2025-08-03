import requests
from dotenv import load_dotenv
import os


def call_llm(prompt):
    dotenv_path = os.path.join(os.path.dirname(__file__), 'src', '.env')
    load_dotenv(dotenv_path)
   
    api_key = os.getenv("API_KEY")
    completions_url = os.getenv("COMPLETIONS_URL")

    # Headers
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # API data payload
    data = {
        "model": "deepseek-v3",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000
    }

    # Make API call
    response = requests.post(completions_url, headers=headers, json=data)

    # Get response
    if response.status_code == 200:
        result = response.json()
        reply = result['choices'][0]['message']['content']
        return reply
    else:
        return response.status_code + response.text
