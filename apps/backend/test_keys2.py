import os
os.environ["GEMINI_API_KEY"] = "AQ.Ab8RN6IlwkEImLCBO1R6HEWQhdzX3LODumT7MIhyR0FgB9MoKQ"
os.environ["GROQ_API_KEY"] = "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"
os.environ["TAVILY_API_KEY"] = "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"

# Test Gemini
try:
    import google.generativeai as genai
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    model = genai.GenerativeModel("gemini-2.5-flash")
    resp = model.generate_content("Say hello in 3 words.")
    print(f"GEMINI OK: {resp.text.strip()}")
except Exception as e:
    print(f"GEMINI FAIL: {type(e).__name__}: {str(e)[:200]}")

# Test Groq
try:
    from groq import Groq
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": "Say hello in 3 words."}],
        max_tokens=20
    )
    print(f"GROQ OK: {resp.choices[0].message.content.strip()}")
except Exception as e:
    print(f"GROQ FAIL: {type(e).__name__}: {str(e)[:200]}")

# Test Tavily
try:
    from tavily import TavilyClient
    t = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    resp = t.search("Tata Ace EV specifications", max_results=1)
    print(f"TAVILY OK: {len(resp['results'])} results")
except Exception as e:
    print(f"TAVILY FAIL: {type(e).__name__}: {str(e)[:200]}")
