# build_obsidian_index.py

**Path:** `scripts\build_obsidian_index.py`

## Imports
- `os`
- `re`
- `ast`

## Classes

## Functions
- `get_python_metadata`
- `create_obsidian_vault`

## Source Code
```python
import os
import re
import ast

def get_python_metadata(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return None
    
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return None

    imports = []
    classes = []
    functions = []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, ast.FunctionDef):
            functions.append(node.name)
            
    return {
        "imports": imports,
        "classes": classes,
        "functions": functions,
        "content": content
    }

def create_obsidian_vault(root_dir, vault_dir):
    os.makedirs(vault_dir, exist_ok=True)
    
    all_files = []
    for dirpath, dirnames, filenames in os.walk(root_dir):
        if ".git" in dirpath or "Vault" in dirpath or "__pycache__" in dirpath or "node_modules" in dirpath or ".venv" in dirpath:
            continue
        for filename in filenames:
            if not filename.endswith(".py") and not filename.endswith(".md"):
                continue
            all_files.append(os.path.join(dirpath, filename))
            
    index_content = "# Project Index\n\n## Dependency Graph\n```mermaid\ngraph TD;\n"
    
    for filepath in all_files:
        rel_path = os.path.relpath(filepath, root_dir)
        vault_filepath = os.path.join(vault_dir, rel_path.replace(".py", ".md"))
        os.makedirs(os.path.dirname(vault_filepath), exist_ok=True)
        
        md_content = f"# {os.path.basename(filepath)}\n\n"
        md_content += f"**Path:** `{rel_path}`\n\n"
        
        if filepath.endswith(".py"):
            metadata = get_python_metadata(filepath)
            if metadata:
                md_content += "## Imports\n"
                for imp in metadata["imports"]:
                    md_content += f"- `{imp}`\n"
                
                md_content += "\n## Classes\n"
                for cls in metadata["classes"]:
                    md_content += f"- `{cls}`\n"
                    
                md_content += "\n## Functions\n"
                for func in metadata["functions"]:
                    md_content += f"- `{func}`\n"
                    
                md_content += "\n## Source Code\n```python\n"
                md_content += metadata["content"] + "\n```\n"
                
                # Update mermaid
                safe_name = os.path.basename(filepath).replace(".", "_")
                for imp in metadata["imports"]:
                    safe_imp = imp.replace(".", "_")
                    index_content += f"    {safe_name} --> {safe_imp};\n"
        else:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    md_content += f.read()
            except Exception:
                pass
                
        with open(vault_filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
            
    index_content += "```\n\n## All Files\n"
    for filepath in all_files:
        rel_path = os.path.relpath(filepath, root_dir)
        index_content += f"- [[{os.path.basename(filepath).replace('.py', '')}]]\n"
        
    with open(os.path.join(vault_dir, "index.md"), 'w', encoding='utf-8') as f:
        f.write(index_content)

if __name__ == "__main__":
    project_root = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project Profolio"
    vault_dir = os.path.join(project_root, "Vault")
    print(f"Building Obsidian Vault at {vault_dir}...")
    create_obsidian_vault(project_root, vault_dir)
    print("Done!")

```
