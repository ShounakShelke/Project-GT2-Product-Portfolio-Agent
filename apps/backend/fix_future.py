filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

future_idx = -1
for i, line in enumerate(lines):
    if line.startswith("from __future__ import annotations"):
        future_idx = i
        break

if future_idx > 0:
    # move it to the top
    lines.insert(0, lines.pop(future_idx))
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("Moved __future__ import to top")
