import os, re

for root, _, files in os.walk(r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app"):
    for f in files:
        if f.endswith(".py"):
            fp = os.path.join(root, f)
            with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                content = fh.read()
            if "gemini" in content.lower() or "_gemini" in content.lower():
                print(f"FILE: {fp}")
