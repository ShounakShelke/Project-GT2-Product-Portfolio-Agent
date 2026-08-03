filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, 'rb') as f:
    content = f.read()

if content.startswith(b'\xef\xbb\xbf'):
    content = content[3:]
    with open(filepath, 'wb') as f:
        f.write(content)
    print("Removed BOM from orchestrator.py")
else:
    print("No BOM found")
