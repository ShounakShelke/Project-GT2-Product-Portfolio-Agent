import os

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\.env"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Update GEMINI_MODEL
if "GEMINI_MODEL=gemini-2.5-flash" in content:
    content = content.replace("GEMINI_MODEL=gemini-2.5-flash", "GEMINI_MODEL=gemini-3.5-flash")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: Updated GEMINI_MODEL to gemini-3.5-flash")
else:
    print("FAIL: Could not find GEMINI_MODEL=gemini-2.5-flash in .env")
