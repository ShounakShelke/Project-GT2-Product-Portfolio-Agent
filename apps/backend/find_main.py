filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines, 1):
    stripped = line.strip()
    if "def " in stripped and ("stream" in stripped or "run" in stripped or "execute" in stripped or "process" in stripped):
        print(f"Line {i}: {stripped}")
