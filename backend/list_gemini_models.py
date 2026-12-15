
from engine.gemini_client import GEMINI_API_KEY
from google import genai

client = genai.Client(api_key=GEMINI_API_KEY)

print("Checking available Gemini models...\n")

try:
    for model in client.models.list():

        actions = getattr(model, "supported_actions", []) or []

        if "generateContent" in actions:
            print(model.name)

except Exception as error:
    print("Model listing failed:", error)
