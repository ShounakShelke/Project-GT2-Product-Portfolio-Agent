import os

def find_in_files(search_text, root_dir):
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith((".py", ".ts", ".tsx", ".html", ".css", ".json")):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        if search_text.lower() in f.read().lower():
                            print(f"Found {search_text} in: {filepath}")
                except:
                    pass

find_in_files("logo", r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\frontend\src")
