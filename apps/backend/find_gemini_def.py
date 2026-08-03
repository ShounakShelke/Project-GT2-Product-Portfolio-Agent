import os
import re

for root, _, files in os.walk(r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app"):
    for f in files:
        if f.endswith(".py"):
            fp = os.path.join(root, f)
            with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                for idx, line in enumerate(fh):
                    if "def _gemini" in line:
                        print(f"FOUND in {fp} at line {idx+1}")
