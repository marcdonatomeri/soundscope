import os
import requests
from dotenv import load_dotenv

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")

if not gemini_key:
    print("API Key no encontrada")
    exit()

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"
response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    print("Modelos disponibles que soportan 'generateContent':")
    for model in data.get('models', []):
        if 'generateContent' in model.get('supportedGenerationMethods', []):
            print(f"- {model['name']}")
else:
    print(f"Error {response.status_code}: {response.text}")
