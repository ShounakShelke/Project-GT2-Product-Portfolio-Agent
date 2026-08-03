import os
import re

agents_dir = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents"
routes_file = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\api\routes.py"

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

def fix_imports(content):
    for old_module, new_module in mapping.items():
        # Replace 'from app.agents.old_module import ...'
        pattern1 = r"from app\.agents\." + old_module + r"\b"
        content = re.sub(pattern1, "from app.agents." + new_module, content)
        
        # Replace 'import app.agents.old_module'
        pattern2 = r"import app\.agents\." + old_module + r"\b"
        content = re.sub(pattern2, "import app.agents." + new_module, content)
    return content

# Fix the new concatenated files
for new_name in ['orchestrator', 'analysis', 'report', 'discovery']:
    filepath = os.path.join(agents_dir, f"{new_name}_new.py")
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        content = fix_imports(content)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

# Fix routes.py
with open(routes_file, 'r', encoding='utf-8') as f:
    content = f.read()
content = fix_imports(content)
with open(routes_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("Imports updated.")
