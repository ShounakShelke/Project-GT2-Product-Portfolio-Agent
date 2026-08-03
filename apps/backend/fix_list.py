import os
filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\monitoring.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace("List[str]", "list[str]")

with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)
print("Replaced List with list")
