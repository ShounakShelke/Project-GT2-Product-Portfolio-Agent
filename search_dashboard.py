import os
import glob

def find_in_files(search_text, root_dir):
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith((".py", ".ts", ".tsx")):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        if search_text in f.read():
                            print(f"Found in: {filepath}")
                except:
                    pass

find_in_files("export_dashboard_data", r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps")
