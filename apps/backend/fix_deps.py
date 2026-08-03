filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\pyproject.toml"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

old_deps = """dependencies = [
  "fastapi>=0.115.0",
  "uvicorn[standard]>=0.30.0",
  "pydantic>=2.8.0",
  "pydantic-settings>=2.4.0",
  "sqlalchemy[asyncio]>=2.0.30",
  "asyncpg>=0.29.0",
  "aiosqlite>=0.20.0",
  "alembic>=1.13.2",
  "httpx>=0.27.0",
  "beautifulsoup4>=4.12.3",
  "pymupdf>=1.24.7",
  "qdrant-client>=1.10.1",
  "neo4j>=5.25.0",
  "openai>=1.40.0",
  "langchain>=0.2.11",
  "llama-index>=0.10.59",
  "playwright>=1.45.0",
  "python-docx>=1.1.2",
  "pillow>=10.0.0",
  "crawlee>=0.3.1",
  "pytest-asyncio>=1.4.0",
]"""

new_deps = """dependencies = [
  "fastapi>=0.115.0",
  "uvicorn[standard]>=0.30.0",
  "pydantic>=2.8.0",
  "pydantic-settings>=2.4.0",
  "sqlalchemy[asyncio]>=2.0.30",
  "asyncpg>=0.29.0",
  "aiosqlite>=0.20.0",
  "alembic>=1.13.2",
  "httpx>=0.27.0",
  "beautifulsoup4>=4.12.3",
  "pymupdf>=1.24.7",
  "qdrant-client>=1.10.1",
  "neo4j>=5.25.0",
  "openai>=1.40.0",
  "google-generativeai>=0.8.0",
  "groq>=0.9.0",
  "tavily-python>=0.3.0",
  "langchain>=0.2.11",
  "llama-index>=0.10.59",
  "playwright>=1.45.0",
  "python-docx>=1.1.2",
  "pillow>=10.0.0",
  "crawlee>=0.3.1",
  "browserforge>=1.2.0",
  "pytest-asyncio>=1.4.0",
]"""

if old_deps in content:
    content = content.replace(old_deps, new_deps)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print("SUCCESS: Added google-generativeai, groq, tavily-python, browserforge to pyproject.toml")
else:
    # Try with CRLF
    old_crlf = old_deps.replace("\n", "\r\n")
    new_crlf = new_deps.replace("\n", "\r\n")
    if old_crlf in content:
        content = content.replace(old_crlf, new_crlf)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print("SUCCESS (CRLF match): Added missing packages")
    else:
        # show what is there
        for line in content.split("\n"):
            if "dependencies" in line.lower() or "groq" in line.lower() or "google" in line.lower():
                print(repr(line))
        print("FAIL: Could not find dep block to replace")
