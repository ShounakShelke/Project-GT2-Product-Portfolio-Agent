# DEMO.md

**Path:** `archive\Agent Chatbot\chatbot_module\DEMO.md`

# Chatbot Module Setup & Demo

This guide explains how to set up, run, and interact with the isolated `chatbot_module` on a different PC.

## 1. Prerequisites
Ensure you have the following installed on the target PC:
- **Python 3.9+**
- **pip** (Python package installer)

## 2. Transferring the Module
1. Copy the entire `chatbot_module` directory to the target PC.
2. Ensure you have the `database/sqlite/company_products.db` and `database/json/*.json` files intact.
3. **IMPORTANT:** Copy the `.env` file from your original workspace into the root of this `chatbot_module` directory.

## 3. Environment Setup
1. Open a terminal/command prompt and navigate into the `chatbot_module` directory.
2. Create an isolated virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate the virtual environment:
   - **Windows:** `.\venv\Scripts\Activate.ps1` (or `venv\Scripts\activate.bat`)
   - **Mac/Linux:** `source venv/bin/activate`
4. Install all isolated dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 4. Configuration Check
Verify your `.env` file has the correct keys:
```env
OPENAI_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

## 5. Running the Application Demo
### Interactive CLI Mode
To run the interactive CLI agent:
```bash
python main.py
```

### Example Queries
Try typing the following queries into the terminal to see how the agent handles product information and comparative analytics:

**Product Query:**
> `"Tell me everything about Tata Signa 5530.S"`

**Tabular Comparison Query:**
> `"Compare Tata Signa 5530.S with Ashok Leyland 5525"`

*(The agent will output a detailed markdown table comparing engine, power, payload, terrain suitability, and provide a conclusive recommendation on which product is preferred based on the context).*

### Running Automated Tests
To verify that all internal modules are wired properly on the new PC:
```bash
python tests/dynamic_test_runner.py
```
This will produce a `test_results.txt` and `test_report.json` summary.

## 6. Architecture & Further Documentation
Please refer to the `docs/` folder for detailed API structures, handover reports, and high-level architecture designs.
