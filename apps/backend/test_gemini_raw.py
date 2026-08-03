import os
import requests

api_key = "AQ.Ab8RN6IlwkEImLCBO1R6HEWQhdzX3LODumT7MIhyR0FgB9MoKQ"
url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
payload = {"contents": [{"parts": [{"text": "Say hello in 3 words."}]}]}

try:
    r = requests.post(url, params={"key": api_key}, json=payload)
    print("STATUS:", r.status_code)
    print("RESPONSE:", r.text[:200])
except Exception as e:
    print("FAIL:", e)
