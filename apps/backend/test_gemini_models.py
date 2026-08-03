import requests

api_key = "AQ.Ab8RN6IlwkEImLCBO1R6HEWQhdzX3LODumT7MIhyR0FgB9MoKQ"
url = "https://generativelanguage.googleapis.com/v1beta/models"

try:
    r = requests.get(url, params={"key": api_key})
    print("STATUS:", r.status_code)
    data = r.json()
    if "models" in data:
        print("MODELS:")
        for m in data["models"]:
            if "gemini" in m["name"]:
                print(m["name"])
    else:
        print("RESPONSE:", data)
except Exception as e:
    print("FAIL:", e)
