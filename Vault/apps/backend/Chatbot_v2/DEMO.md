# DEMO.md

**Path:** `apps\backend\Chatbot_v2\DEMO.md`

# OEM Product Portfolio Intelligence Agent (v1.5) - Demo & Run Guide

## Run Guide

### 1. Prerequisites
- Python 3.10+
- Installed dependencies (`pip install -r requirements.txt`)
- A `.env` file at the root of `chatbot_module_v1.5/` containing:
  ```env
  TAVILY_API_KEY=your_key
  LLM1_PROVIDER=gemini
  LLM1_API_KEY=your_gemini_key
  LLM1_MODEL=gemini-2.5-flash
  ```

### 2. Launching the Agent
To start the chatbot, run the `main.py` file from the `app` directory:
```bash
cd chatbot_module_v1.5
python app/main.py
```

### 3. Exiting
Type `exit` or `quit` to terminate the session.

---

## Capabilities Demo

Here are examples of queries you can run and the types of structured responses the agent generates:

### 1. Deep Strategic Research
**Query:** `What are the long term strategic moves for major Indian OEMs?`
**Expected Response:** A comprehensive multi-section research report highlighting alternative powertrains (Hydrogen/EV), software-defined vehicles, supply chain localization, and a comparative table of strategic moves.

### 2. Product Comparison
**Query:** `Compare Tata Ace EV and Scania Electric truck.`
**Expected Response:** A side-by-side technical comparison table detailing payload, range, battery, and applications, concluding with a definitive recommendation based on the use case.

### 3. General Questions (Direct LLM Fallback)
**Query:** `What is the meaning of life?`
**Expected Response:** A direct, concise answer bypassing the database lookup, while keeping the persona of a professional automotive industry analyst.

### 4. Technical Fact Sheet
**Query:** `What is the payload of Tata Ace EV?`
**Expected Response:** A strictly formatted technical table extracting accurate payload, battery, and range specifications from the local databases, skipping web research to ensure maximum speed.

### 5. Clickable Citations
Whenever the chatbot utilizes external web research (via Tavily) or internal databases containing official URLs/brochures, it will seamlessly embed **clean, clickable Markdown links** at the bottom of the response for easy verification (e.g., `[Link](https://...)`).
