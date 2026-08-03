import os

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\frontend\src\components\app-sidebar.tsx"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

target = """import {
import logoImg from "../assets/logo.png";
  Sidebar,"""

replacement = """import logoImg from "../assets/logo.png";
import {
  Sidebar,"""

if target in content:
    content = content.replace(target, replacement)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print("Fixed app-sidebar.tsx syntax error")
else:
    # try with windows newlines
    target2 = "import {\r\nimport logoImg from \"../assets/logo.png\";\r\n  Sidebar,"
    replacement2 = "import logoImg from \"../assets/logo.png\";\r\nimport {\r\n  Sidebar,"
    if target2 in content:
        content = content.replace(target2, replacement2)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print("Fixed app-sidebar.tsx syntax error (CRLF)")
    else:
        print("Could not find the target string")
