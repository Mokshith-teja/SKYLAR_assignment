# Skylark Drones — Monday.com Business Intelligence Agent
## Technical Decision Log & Architectural Rationale (2 Pages)

**Author:** Mokshith  
**Target Role:** AI Engineer / Business Intelligence Architect  
**Project:** Skylark Drones Founder-Level Monday.com BI Agent  
**Date:** August 2026  

---

### 1. Key Assumptions Made

1. **Board Data Relationship & Cross-Board Identity Resolution:**
   - The *Deals Funnel* board represents commercial pre-sales pipelines (`Deal Name`, `Sector`, `Stage`, `Deal Value`, `Probability`), while the *Work Order Tracker* represents project execution and milestone billing (`Deal name masked`, `Customer Name Code`, `Contract Value`, `Billed Value`, `Collected Amount`, `Accounts Receivable`, `Execution Status`).
   - `Deal Name` in Deals matches `Deal name masked` in Work Orders via case-insensitive canonical keys. Out of 58 work order deal records, 52 match directly with funnel opportunities, allowing end-to-end tracking of **Won Deal → PO Received → Work Order Executed → Billed → Collected Cash**.

2. **Data Cleansing & Incomplete Records:**
   - Missing `Masked Deal value` (181 records) represents unconfirmed or preliminary exploration deals where commercials were not yet finalized. Rather than imputing arbitrary values, the pipeline aggregate strictly totals confirmed contract values and clearly communicates the data limitation caveat to executive users.
   - Closure probabilities are determined through a tiered hierarchy: explicit probability (High = 80%, Medium = 50%, Low = 20%) takes precedence; otherwise, stage-based default probabilities (Lead = 10%, Qualified = 25%, Proposal = 60%, Negotiation = 75%, Won = 100%, Lost = 0%) are applied dynamically.

3. **Temporal & Quarter Normalization:**
   - Effective deal closing dates are resolved via `Actual Close Date` (Close Date A) when available, falling back to `Tentative Close Date`, then `Created Date`. Mixed date inputs (Excel serial days, ISO 8601 strings, text formats) are standardized into unified timestamps.

4. **Tax & Financial Aggregations:**
   - Work order revenue is calculated on `Amount in Rupees (Excl of GST)` to maintain true gross margins, while cash collections and accounts receivable are monitored inclusive of GST to reflect actual working capital exposure.

---

### 2. Trade-offs Chosen and Why

| Area | Decision & Architecture | Trade-off / Alternative Rejected | Strategic Justification |
| :--- | :--- | :--- | :--- |
| **API vs MCP Architecture** | **Hybrid Monday.com GraphQL API v2 Client + Standard MCP Tool Server** | *Pure MCP without native GraphQL client OR hardcoded CSV endpoints* | Allows zero-config out-of-the-box local testing via simulated GraphQL schema while supporting live Monday.com production workspaces with API token authentication. |
| **User Interface Design** | **Custom Obsidian Glassmorphism Command Center (FastAPI + Modern Web UI)** | *Default Streamlit UI OR Plain CLI* | C-suite founders require a visually compelling, interactive interface with instant KPI ribbons, expandable reasoning traces, dynamic chart generation, and 1-click leadership report exports. |
| **Analytics Engine** | **Deterministic High-Precision Analytics Engine + LLM Query Planner** | *Pure LLM generation without strict metric calculations (Hallucination risk)* | Financial numbers, pipeline sums, and AR balances must be 100% mathematically accurate without LLM math hallucinations, while natural language reasoning provides context. |
| **Cross-Board Storage** | **In-Memory Dynamic Schema Cache & Indexer** | *Heavyweight external relational SQL database (PostgreSQL/MySQL)* | Keeps the solution lightweight, portable, fast (<10ms query times), and capable of running anywhere with zero infrastructure dependencies. |

---

### 3. What You'd Do Differently With More Time

1. **Bi-Directional Monday.com Webhooks & Real-Time Sync:**
   - Implement real-time Monday.com webhook receivers (`item_created`, `column_value_changed`) to automatically update executive KPI counters and alert founders on Slack/WhatsApp when high-value deals (>₹1 Cr) enter *Negotiation* or work orders become *Blocked*.
2. **Predictive Churn & AR Aging ML Models:**
   - Train an automated predictive model on client payment history to forecast which accounts are at highest risk of default (>90 days overdue AR).
3. **Automated Slide Deck (.pptx / Google Slides) Export:**
   - Direct integration with Google Slides API / `python-pptx` to generate native downloadable presentation decks for quarterly board meetings.
4. **Voice-to-BI Founder Assistant:**
   - Integrate Web Speech API to allow founders to speak queries (*"Skylark, what's our cash collection this month?"*) and receive spoken audio synthesis.

---

### 4. How We Interpreted "Leadership Updates"

Executive founders and C-suite leaders do not have time to sift through operational spreadsheets or piecemeal metrics. They require a **holistic, synthesized narrative** that answers three fundamental business questions:

1. **Where are we winning?**
   - Commercial velocity: Total pipeline (₹230.55 Cr), Won revenue (₹69.41 Cr, 56.5% win rate), and core vertical momentum (**Renewables** and **Mining** dominating >80% of revenue).
2. **Where is our cashflow leaking or stuck?**
   - Financial realization gap: Executed contracts (₹24.85 Cr) vs Billed revenue (₹20.46 Cr) vs Collected cash (₹17.38 Cr).
   - Identification of **₹5.12 Cr unbilled backlog** ready for invoicing and **₹3.82 Cr Accounts Receivable exposure** across top client debtor accounts.
3. **What decisions must leadership make today?**
   - Actionable 30-day priorities: AR collection taskforce, clearing unbilled work orders, and re-allocating BD bandwidth to high-margin sectors.

Our **Leadership Studio** operationalizes this into three 1-click formats:
- **Founder & Board Briefing:** A comprehensive executive memo with narrative sections, risk watchlists, and next steps.
- **Quarterly Business Review (QBR) Deck Outline:** 4 slide structures covering commercial growth, vertical breakdown, operational turnaround, and working capital.
- **Weekly Operations & AR Cashflow Pulse:** Targeted action items for finance and operations leads.
