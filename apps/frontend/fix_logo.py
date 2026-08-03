import os

sidebar = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\frontend\src\components\app-sidebar.tsx"
hero = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\frontend\src\components\chat\Hero.tsx"

with open(sidebar, "r", encoding="utf-8") as f:
    sb_content = f.read()

import_statement = 'import logoImg from "../assets/logo.png";\n'

# app-sidebar.tsx
sb_target = """          <div className="flex h-10 w-12 items-center justify-center rounded bg-white border border-gray-200 shadow-sm text-[#0033a0] font-serif font-bold text-xl tracking-wide">
            TML
          </div>"""
sb_replacement = """          <div className="flex h-10 w-12 items-center justify-center rounded overflow-hidden shadow-sm">
            <img src={logoImg} alt="TML Logo" className="w-full h-full object-cover" />
          </div>"""

if sb_target in sb_content:
    sb_content = sb_content.replace(sb_target, sb_replacement)
    if "import logoImg" not in sb_content:
        # insert after the last import
        idx = sb_content.rfind('import')
        end_idx = sb_content.find('\n', idx) + 1
        sb_content = sb_content[:end_idx] + import_statement + sb_content[end_idx:]
    with open(sidebar, "w", encoding="utf-8") as f:
        f.write(sb_content)
    print("Updated app-sidebar.tsx")

with open(hero, "r", encoding="utf-8") as f:
    hero_content = f.read()

import_statement2 = 'import logoImg from "../../assets/logo.png";\n'
hero_target = """      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-tata-blue text-white shadow-lg shadow-tata-blue/25"
      >
        <Sparkles className="h-8 w-8" />
      </motion.div>"""
hero_replacement = """      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-5 flex h-24 w-24 overflow-hidden rounded-2xl shadow-lg"
      >
        <img src={logoImg} alt="Chatbot Logo" className="w-full h-full object-cover bg-white" />
      </motion.div>"""

# normalize hero line endings to match exactly if needed
hero_content_norm = hero_content.replace('\r\n', '\n')
hero_target_norm = hero_target.replace('\r\n', '\n')

if hero_target_norm in hero_content_norm:
    hero_content_norm = hero_content_norm.replace(hero_target_norm, hero_replacement)
    if "import logoImg" not in hero_content_norm:
        idx = hero_content_norm.rfind('import')
        end_idx = hero_content_norm.find('\n', idx) + 1
        hero_content_norm = hero_content_norm[:end_idx] + import_statement2 + hero_content_norm[end_idx:]
    with open(hero, "w", encoding="utf-8", newline="\n") as f:
        f.write(hero_content_norm)
    print("Updated Hero.tsx")
else:
    print("Could not find Hero target")
