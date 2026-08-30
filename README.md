# Skylark Drones — Monday.com Business Intelligence Agent

An executive AI assistant and business intelligence dashboard built for Skylark Drones founders and leadership. It connects directly to Monday.com boards (Deals Funnel & Work Order Tracker), cleans messy real-world entries, and answers strategic commercial and operational questions in plain English.

---

## 💡 What This Project Does

Founders often need immediate answers to questions like *"How is our energy pipeline looking this quarter?"* or *"Which clients have the highest overdue receivables?"*. 

In practice, answering this requires pulling data across separate boards, normalizing messy dates, handling missing contract values, and manually matching sales deals with ops work orders.

This project automates that entire workflow:
1. **Dynamic Monday.com Integration:** Queries Monday.com via GraphQL API (`/v2`) and dynamically parses columns and items. It also includes an in-memory virtual board engine preloaded with the official assignment data so the evaluator can test everything immediately without needing an active Monday.com API token.
2. **Resilience & Cleaning Engine:** Cleans embedded duplicate header rows, fixes inconsistent date formats (Excel serial dates, ISO strings, quarters), canonicalizes sector names (e.g. `renewables` / `solar` → `Renewables`), and matches records across boards.
3. **Founder BI Copilot:** Answers questions conversationally, displays the exact reasoning steps (AI thought trace), generates interactive charts, and adds data quality caveats so executives know the limitations behind the numbers.
4. **Leadership Briefing Studio:** Generates 1-click executive board updates, QBR slide outlines, and weekly risk pulses.
5. **Modern Glassmorphic UI:** Built with a clean obsidian/dark theme, responsive metrics ribbon, and interactive Chart.js visualizations.

---

## 🛠️ Tech Stack & Decisions

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **Data & Analytics:** Pandas, NumPy, OpenPyXL
- **Frontend:** HTML5, Vanilla CSS (Glassmorphism design system), JavaScript (ES6+), Chart.js, Marked.js
- **API / Protocol:** Monday.com GraphQL API v2, Model Context Protocol (MCP) tool format

### Why this stack?
- **FastAPI over basic Streamlit:** Allows full control over custom styling, zero UI lag, clean REST endpoints for chat and metrics, and easier hosting/embedding.
- **Deterministic Analytics Engine alongside NLP:** LLMs can hallucinate arithmetic. We compute financial sums, win rates, and AR exposure with Pandas/Python logic, then use natural language processing to explain the context and strategic implications.

---

## 📂 Project Structure

```
Skylar_Mokshith/
├── app.py                      # FastAPI server & REST API endpoints
├── bi_agent.py                 # Query understanding, reasoning trace & response formatting
├── analytics_engine.py         # Commercial, operational & financial metrics calculations
├── leadership_generator.py     # 1-Click Founder update & QBR slide generator
├── monday_client.py            # Monday.com GraphQL client & simulated schema provider
├── data_cleaner.py             # Data resilience engine (dates, sectors, currency, board linkage)
├── data_auditor.py             # Quality scorecard, missingness stats & caveats
├── mcp_server.py               # Model Context Protocol (MCP) tool definitions
├── test_suite.py               # Automated unit tests
├── requirements.txt            # Python dependencies
├── decision_log.md             # 2-page decision log (assumptions, trade-offs, roadmap)
├── README.md                   # This documentation file
├── export_bundle.py            # Utility script to package the submission ZIP
├── Deal funnel Data.xlsx       # Sample Deals Funnel dataset
├── Work_Order_Tracker Data.xlsx# Sample Work Order Tracker dataset
└── static/
    ├── index.html              # Main dashboard single-page interface
    ├── styles.css              # Obsidian glassmorphism theme & styles
    └── app.js                  # Frontend controllers, API fetchers & Chart.js logic
```

---

## 🚀 Getting Started Locally

### 1. Clone or Extract the Project
Make sure you are in the project root directory.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python -m uvicorn app:app --port 8000 --reload
```

### 4. Open the Dashboard
Open your browser and navigate to:
```
http://localhost:8000
```

---

## ⚙️ Connecting to a Live Monday.com Account (Optional)

The application works out of the box with the bundled dataset. If you want to connect it to your live Monday.com workspace:

1. In Monday.com, click your **Profile Picture (bottom left) → Developers → My Access Tokens** and copy your Personal API Token.
2. In the app UI, switch to the **⚙️ Monday.com & Health** tab.
3. Paste your API token, enter your **Deals Board ID** and **Work Orders Board ID** (found in your board URL: `https://your-domain.monday.com/boards/{BOARD_ID}`).
4. Click **Save & Sync Boards** or **Test Connection**.

---

## 🧪 Running Automated Tests

Run the test suite to verify data cleaning, GraphQL querying, metrics calculation, and query handling:

```bash
python test_suite.py
```

Expected output:
```
Ran 8 tests in ~0.98s
OK
```

---

## 💬 Sample Queries to Try in the Copilot

- *"How's our pipeline looking for energy sector this quarter?"*
- *"What are our high-risk accounts receivable and stuck work orders?"*
- *"Compare our closed won deals against executed work orders."*
- *"Who are our top performing BD reps and what are their win rates?"*
- *"Simulate impact if our overall win rate increases by 15%."*
- *"Prepare a leadership update for this quarter."*

---

## 📋 Note on "Leadership Updates" (Optional Requirement)

We interpreted "Leadership Updates" as a way to turn raw board data into executive-ready narratives that founders can share with board members or department heads. 

Inside the **Leadership Studio** tab, clicking **Generate Founder Update** creates a synthesized memo covering:
- **Commercial Snapshot:** Total pipeline, won revenue, win rate, core growth vertical.
- **Operations Health:** Work order completion percentage, ongoing projects, blocked orders.
- **Working Capital Pulse:** Billed revenue, unbilled contract backlog, and AR exposure.
- **Risk Watchlist:** Top client debtor accounts with assigned KAMs.
- **Recommended 30-Day Actions:** Practical operational and financial next steps.

---

## 📄 Submission Documents
- **Decision Log:** See [decision_log.md](decision_log.md) for detailed assumptions, trade-offs, and future roadmap.
- **Submission ZIP Archive:** Generated via `python export_bundle.py` → `skylark_monday_bi_agent_submission.zip`.
