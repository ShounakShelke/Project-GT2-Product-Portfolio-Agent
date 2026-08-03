# DEMO.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\DEMO.md`

# Product Portfolio Agent Demo

## 1. Project Overview
The Product Portfolio Agent (v2) is an advanced research and retrieval-first chatbot architecture designed for the Commercial Vehicle industry. It intelligently routes queries to specialized sub-agents and databases (JSON, SQLite, Neo4j) to provide highly accurate, hallucination-free answers.

## 2. Architecture
- **Query Router**: Classifies intent and determines whether to bypass the LLM.
- **Entity Extractor**: Identifies OEMs, products, and metrics.
- **JSON Knowledge Graph**: Primary data source for exact matches.
- **Neo4j**: Optional graph database for relational queries.
- **SQLite**: Local relational database.
- **LLM Manager**: Handles fallback between Gemini and Groq for generating natural language responses.

## 3. Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Environment Variables
Create a `.env` file with the following variables:
```env
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
```

## 5. Running the Project
```bash
python app/main.py
```

## 6. Database Modes
- **JSON Mode**: Default fast mode (uses `data/Company_Product_Details_KG.json`).
- **Neo4j Mode**: Auto-connects. If authentication fails, gracefully falls back to JSON.
- **SQLite Mode**: Used for tabular data.

## 7. Example Queries

### OEM Information
- tell me about tata motors cv
- tell me about omega seiki
- tell me about eicher

### Product Listing
- tell me every product of tata motors cv
- list all products of eicher
- show all products of switch mobility

### Specifications
- payload of intra v50
- battery capacity of rage+
- range of eiv 12

### Comparisons
- compare ace gold and dost+
- compare tata and eicher
- compare switch iev4 and euler hiload

### Recommendations
- best electric cargo vehicle
- best truck under 20 lakh
- best EV for last mile delivery

### Market Queries
- competitors of tata
- market share of switch mobility
- growth of euler motors

### Brochure Queries
- show brochure of ace gold
- give brochure of rage+
- download eiv12 brochure

### Portfolio Queries
- create portfolio of tata motors cv
- compare portfolios of tata and eicher

## 8. Troubleshooting
- **Neo4j Authentication limit**: Check your credentials. The app will auto-fallback to JSON mode.
- **Gemini Quota Exceeded**: The `LLMManager` will automatically fall back to Groq.

## 9. Demo Flow
1. Start the app.
2. Ask "tell me every product of tata motors cv".
3. Disable internet to test LLM error handling (optional).
4. Enter bad Neo4j credentials to test fallback.

## 10. Screenshots placeholders
*(Insert terminal screenshots here)*
