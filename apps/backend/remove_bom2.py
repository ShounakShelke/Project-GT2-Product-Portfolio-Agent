filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

if '\ufeff' in content:
    content = content.replace('\ufeff', '')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Removed BOM characters")
else:
    print("No BOM characters found")
