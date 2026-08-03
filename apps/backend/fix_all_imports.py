import os
import re

backend_dir = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app"

mapping = {
    'query_router': 'orchestrator',
    'planner': 'orchestrator',
    'validation': 'orchestrator',
    'product_validation': 'orchestrator',
    'conflict_resolution': 'orchestrator',
    'research_agent': 'orchestrator',
    
    'competitive_analysis': 'analysis',
    'procurement_analysis': 'analysis',
    'decision': 'analysis',
    'gvw_recovery': 'analysis',
    'recovery': 'analysis',
    
    'report_agent': 'report',
    'response_style': 'report',
    'response_sanitizer': 'report',
    'portfolio_v2_agent': 'report',
    'portfolio': 'report',
    
    'crawler_agent': 'discovery',
    'oem_discovery_agent': 'discovery',
    'extraction': 'discovery',
    'reader': 'discovery',
    'upcoming_model': 'discovery'
}

def fix_imports(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    original = content
    for old_module, new_module in mapping.items():
        pattern1 = r"from app\.agents\." + old_module + r"\b"
        content = re.sub(pattern1, "from app.agents." + new_module, content)
        
        pattern2 = r"import app\.agents\." + old_module + r"\b"
        content = re.sub(pattern2, "import app.agents." + new_module, content)
        
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed {filepath}")

for root, dirs, files in os.walk(backend_dir):
    for file in files:
        if file.endswith('.py'):
            fix_imports(os.path.join(root, file))

print("Done scanning and fixing.")
