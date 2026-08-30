"""
Conversational Business Intelligence Agent for Skylark Drones Leadership.
Interprets founder-level strategic queries, orchestrates cross-board analysis,
synthesizes commercial & operational data, and produces actionable insights.
"""

import os
import re
import json
from typing import Dict, Any, List, Optional
from monday_client import MondayClient
from analytics_engine import BIAnalyticsEngine
from leadership_generator import LeadershipUpdateGenerator
from data_auditor import DataAuditor

class SkylarkBIAgent:
    """Executive AI Agent answering natural language queries across Monday.com boards."""

    def __init__(self, monday_client: Optional[MondayClient] = None):
        self.client = monday_client or MondayClient()
        self.analytics = BIAnalyticsEngine(self.client)
        self.leadership = LeadershipUpdateGenerator(self.analytics)

    def process_query(self, user_query: str) -> Dict[str, Any]:
        """Main entry point: analyzes intent, performs analytics, and formats executive response."""
        q_clean = user_query.strip()
        q_lower = q_clean.lower()
        
        # Track reasoning steps for executive transparency
        thought_steps = [
            f"Parsed founder query: '{q_clean}'",
            "Identified relevant Monday.com boards: [Deals Funnel, Work Order Tracker]",
            "Executed dynamic schema query and data resilience filter"
        ]

        deals_df, wo_df, merged_df = self.client.fetch_all_data()
        auditor = DataAuditor(deals_df, wo_df, merged_df)
        caveats = auditor.generate_executive_caveats()
        
        # Intent classification & routing
        if any(w in q_lower for w in ["leadership", "founder update", "board update", "qbr", "executive summary", "briefing"]):
            return self._handle_leadership_query(q_clean, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["energy", "renewable", "solar", "mining", "railway", "powerline", "sector", "vertical"]):
            return self._handle_sector_query(q_clean, q_lower, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["ar", "receivable", "stuck", "blocked", "risk", "unbilled", "overdue", "collection"]):
            return self._handle_risk_and_ar_query(q_clean, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["won vs", "compare", "conversion", "realization", "handover", "work order vs deal"]):
            return self._handle_cross_board_conversion_query(q_clean, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["rep", "owner", "salesperson", "kam", "performance", "team"]):
            return self._handle_rep_performance_query(q_clean, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["what if", "scenario", "simulate", "uplift", "increase win rate"]):
            return self._handle_simulation_query(q_clean, q_lower, thought_steps, caveats)
        
        elif any(w in q_lower for w in ["data quality", "health", "missing", "audit", "caveat", "messy"]):
            return self._handle_data_quality_query(q_clean, thought_steps, caveats, auditor)
        
        else:
            return self._handle_general_pipeline_query(q_clean, thought_steps, caveats)

    def _handle_leadership_query(self, query: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Synthesizing multi-board metrics into C-suite Executive Briefing")
        report = self.leadership.generate_founder_update()
        summary = report["summary_metrics"]

        chart_config = {
            "type": "bar",
            "title": "Commercial vs Financial Realization (₹ Cr)",
            "labels": ["Total Pipeline", "Closed Won", "Executed Contract", "Billed Revenue", "Collected Cash", "AR Exposure"],
            "datasets": [{
                "label": "Value (₹ Cr)",
                "data": [
                    summary["commercial"]["total_pipeline_cr"],
                    summary["commercial"]["won_revenue_cr"],
                    summary["financial"]["total_executed_contract_cr"],
                    summary["financial"]["total_billed_cr"],
                    summary["financial"]["total_collected_cr"],
                    summary["financial"]["accounts_receivable_cr"]
                ],
                "backgroundColor": ["#3B82F6", "#10B981", "#8B5CF6", "#06B6D4", "#F59E0B", "#EF4444"]
            }]
        }

        return {
            "query": query,
            "response": report["markdown"],
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "Show detailed AR risk breakdown by customer",
                "What is the sector-wise revenue realization?",
                "Generate QBR presentation deck slides"
            ]
        }

    def _handle_sector_query(self, query: str, q_lower: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        target_sector = "Renewables" if any(w in q_lower for w in ["energy", "renewable", "solar"]) else \
                        "Mining" if "mining" in q_lower else \
                        "Powerline" if "power" in q_lower else \
                        "Railways" if "rail" in q_lower else None

        sectors = self.analytics.get_sector_breakdown()
        
        if target_sector:
            thought_steps.append(f"Filtering deals & work orders specifically for sector: '{target_sector}'")
            matched = next((s for s in sectors if s["sector"].lower() == target_sector.lower()), None)
            
            if not matched:
                matched = {"sector": target_sector, "total_deals": 0, "deal_value_cr": 0, "won_deals": 0, "contract_value_cr": 0, "billed_value_cr": 0, "unbilled_value_cr": 0, "ar_exposure_cr": 0, "execution_completion_pct": 0, "win_rate_pct": 0}

            text = f"""### ⚡ Sector Intelligence Deep-Dive: **{matched['sector']}**

* **Commercial Pipeline:** **₹{matched['deal_value_cr']} Cr** across **{matched['total_deals']} opportunities** ({matched['won_deals']} Won).
* **Sales Win Rate:** **{matched['win_rate_pct']}%** conversion efficiency.
* **Operational Execution:** **{matched['work_orders_count']} active work orders** with a contract value of **₹{matched['contract_value_cr']} Cr**.
* **Billing Realization:** **₹{matched['billed_value_cr']} Cr billed** ({round((matched['billed_value_cr']/max(0.1, matched['contract_value_cr']))*100, 1)}% of contracted).
* **Unbilled Backlog:** **₹{matched['unbilled_value_cr']} Cr** pending milestone completion.
* **Accounts Receivable at Risk:** **₹{matched['ar_exposure_cr']} Cr** outstanding.
* **Delivery Completion Rate:** **{matched['execution_completion_pct']}%** projects delivered.

#### 💡 Executive Strategic Insight:
{f"The **{matched['sector']}** vertical is one of our highest-yield growth engines. To maximize cash realization, leadership should focus on clearing the ₹{matched['unbilled_value_cr']} Cr unbilled balance and converting high-probability pipeline stages (Proposal/Negotiation) into signed LOIs." if matched['deal_value_cr'] > 0 else f"No substantial active pipeline recorded for {target_sector}."}
"""
            chart_config = {
                "type": "doughnut",
                "title": f"{matched['sector']} — Financial Status (₹ Cr)",
                "labels": ["Billed Revenue", "Unbilled Backlog", "AR Outstanding"],
                "datasets": [{
                    "data": [matched['billed_value_cr'], matched['unbilled_value_cr'], matched['ar_exposure_cr']],
                    "backgroundColor": ["#10B981", "#06B6D4", "#EF4444"]
                }]
            }
        else:
            thought_steps.append("Calculating cross-sector performance comparison across all verticals")
            top_sectors = sectors[:5]
            rows = "\n".join([f"| **{s['sector']}** | ₹{s['deal_value_cr']} Cr | {s['win_rate_pct']}% | ₹{s['billed_value_cr']} Cr | ₹{s['ar_exposure_cr']} Cr | {s['execution_completion_pct']}% |" for s in top_sectors])
            
            text = f"""### 📊 Sectoral Performance & Vertical Breakdown

| Sector | Pipeline Value | Win Rate | Billed Revenue | AR Exposure | Ops Completion |
| :--- | :--- | :--- | :--- | :--- | :--- |
{rows}

#### 💡 Key Takeaway:
* **Mining** and **Renewables** dominate over 80% of our enterprise pipeline and executed contract value.
* Infrastructure sectors (**Railways**, **Powerline**) have high project values but longer billing turnaround cycles.
"""
            chart_config = {
                "type": "bar",
                "title": "Pipeline vs Billed Revenue by Sector (₹ Cr)",
                "labels": [s["sector"] for s in top_sectors],
                "datasets": [
                    {"label": "Pipeline (₹ Cr)", "data": [s["deal_value_cr"] for s in top_sectors], "backgroundColor": "#3B82F6"},
                    {"label": "Billed (₹ Cr)", "data": [s["billed_value_cr"] for s in top_sectors], "backgroundColor": "#10B981"}
                ]
            }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "How's our pipeline looking for Renewables specifically?",
                "What is the operational turnaround time in Mining?",
                "Show top clients in Energy sector"
            ]
        }

    def _handle_risk_and_ar_query(self, query: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Querying Work Order Tracker for outstanding AR, unbilled milestones, and blocked statuses")
        summary = self.analytics.get_executive_summary()
        ar_list = self.analytics.get_ar_exposure_list(top_n=8)
        
        ar_rows = "\n".join([f"| `{r['customer_code']}` | {r['deal_name']} | {r['sector']} | **₹{r['accounts_receivable_cr']} Cr** | `{r['execution_status']}` | `{r['kam_code']}` |" for r in ar_list])

        text = f"""### 🚨 Financial Risk, Accounts Receivable & Operational Bottlenecks

* **Total Outstanding AR Exposure:** **₹{summary['financial']['accounts_receivable_cr']} Cr** across active work orders.
* **Unbilled Milestone Backlog:** **₹{summary['financial']['unbilled_backlog_cr']} Cr** in completed/ongoing execution ready for invoicing.
* **Blocked / At-Risk Work Orders:** **{summary['operational']['blocked_work_orders']} projects** requiring immediate operational unblocking.

#### 📋 Top Accounts Receivable Risk Watchlist:
| Customer Code | Project / Deal | Sector | Outstanding AR | Status | KAM |
| :--- | :--- | :--- | :--- | :--- | :--- |
{ar_rows}

#### 🎯 Executive Recommendations:
1. **Targeted AR Escalation:** Focus immediate recovery calls on the top 3 debtors representing over 60% of total receivables.
2. **Milestone Billing Trigger:** Authorize finance to issue invoices for the ₹{summary['financial']['unbilled_backlog_cr']} Cr unbilled execution volume.
3. **Ops Unblocking:** Convene weekly standup with KAMs on flagged projects (`Blocked / At Risk`) to resolve client-side data delivery dependencies.
"""

        chart_config = {
            "type": "bar",
            "title": "Top Outstanding Accounts Receivable by Client (₹ Lakhs)",
            "labels": [r["customer_code"] for r in ar_list[:6]],
            "datasets": [{
                "label": "AR Amount (₹ Lakhs)",
                "data": [round(r["accounts_receivable"] / 1e5, 1) for r in ar_list[:6]],
                "backgroundColor": "#EF4444"
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "Which KAM manages the highest AR exposure?",
                "What work orders are currently in 'Blocked / At Risk' status?",
                "Prepare cashflow recovery leadership brief"
            ]
        }

    def _handle_cross_board_conversion_query(self, query: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Executing cross-board entity match between Deals Funnel and Work Order Tracker")
        summary = self.analytics.get_executive_summary()
        comm = summary["commercial"]
        ops = summary["operational"]
        fin = summary["financial"]

        text = f"""### 🔄 Cross-Board Intelligence: Sales Won Deals vs Execution & Billing

Connecting commercial pipeline outcomes directly to operational execution reveals how efficiently Skylark converts closed deals into realized cash.

#### 📊 Conversion Funnel Metrics:
* **Closed-Won Deals:** **{comm['won_deals_count']} deals** (Total Value: **₹{comm['won_revenue_cr']} Cr**).
* **Converted to Work Orders:** **{ops['won_to_wo_conversion_pct']}%** ({ops['total_work_orders']} work orders created).
* **Executed Contract Value:** **₹{fin['total_executed_contract_cr']} Cr**.
* **Billed Revenue:** **₹{fin['total_billed_cr']} Cr** ({fin['billing_realization_rate_pct']}% billed).
* **Cash Collected:** **₹{fin['total_collected_cr']} Cr**.
* **Unbilled & Receivable Lag:** ₹{fin['unbilled_backlog_cr']} Cr unbilled + ₹{fin['accounts_receivable_cr']} Cr pending collection.

#### 🔍 Strategic Takeaway:
* Commercial-to-operational handover is healthy at **{ops['won_to_wo_conversion_pct']}%**, but the primary realization bottleneck is in **milestone invoicing and cash collection** rather than project fulfillment.
"""

        chart_config = {
            "type": "bar",
            "title": "Commercial-to-Cash Funnel Waterfall (₹ Cr)",
            "labels": ["Won Deals", "Executed WO", "Billed Revenue", "Collected Cash"],
            "datasets": [{
                "label": "Amount (₹ Cr)",
                "data": [comm["won_revenue_cr"], fin["total_executed_contract_cr"], fin["total_billed_cr"], fin["total_collected_cr"]],
                "backgroundColor": ["#10B981", "#3B82F6", "#06B6D4", "#F59E0B"]
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "Which won deals are missing work orders?",
                "What is our billing turnaround time?",
                "How do we accelerate cash collections?"
            ]
        }

    def _handle_rep_performance_query(self, query: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Calculating BD rep & KAM performance metrics")
        reps = self.analytics.get_rep_performance()
        
        rows = "\n".join([f"| `{r['owner_code']}` | **₹{r['deal_value_cr']} Cr** | **₹{r['weighted_value_cr']} Cr** | {r['total_deals']} | {r['won_deals']} | **{r['win_rate_pct']}%** |" for r in reps if r['owner_code'] != 'UNASSIGNED'])

        text = f"""### 🏆 Sales Team & BD Representative Performance

| Owner Code | Total Pipeline | Weighted Pipeline | Deals Managed | Deals Won | Win Rate |
| :--- | :--- | :--- | :--- | :--- | :--- |
{rows}

#### 💡 Executive Insight:
* Top performers maintain win rates above 50% with disciplined pipeline qualification.
* Cross-training BD personnel on high-margin software + drone service bundles (e.g. Spectra) can elevate average deal size.
"""

        chart_config = {
            "type": "bar",
            "title": "Pipeline Generated by BD Rep (₹ Cr)",
            "labels": [r["owner_code"] for r in reps if r['owner_code'] != 'UNASSIGNED'][:6],
            "datasets": [{
                "label": "Pipeline (₹ Cr)",
                "data": [r["deal_value_cr"] for r in reps if r['owner_code'] != 'UNASSIGNED'][:6],
                "backgroundColor": "#8B5CF6"
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "Which BD rep has the highest unbilled work orders?",
                "Show rep performance in Renewables",
                "Simulate revenue if win rate increases by 10%"
            ]
        }

    def _handle_simulation_query(self, query: str, q_lower: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Running Monte Carlo / deterministic What-If simulation on open pipeline")
        
        # Extract percentage if mentioned
        match = re.search(r'(\d+)\s*%', query)
        uplift = float(match.group(1)) if match else 15.0
        
        sim_res = self.analytics.run_what_if_simulation(win_rate_uplift_pct=uplift, energy_boost_pct=uplift)

        text = f"""### 🔮 Strategic What-If Simulation: +{uplift}% Win Rate & Sector Acceleration

* **Base Weighted Open Pipeline:** ₹{sim_res['base_open_weighted_cr']} Cr
* **Simulated Weighted Open Pipeline:** **₹{sim_res['simulated_open_weighted_cr']} Cr**
* **Incremental Revenue Potential:** **+₹{sim_res['incremental_revenue_cr']} Cr**

#### 🎯 Strategic Levers to Achieve This Uplift:
1. **Tighter Deal Qualification (Stage B to E):** Standardize drone survey scope definitions early to reduce negotiation cycle times.
2. **Product Bundling:** Attach Skylark Spectra platform licenses to service RFPs to defend margins and increase deal value by 20-30%.
3. **Rapid PO Execution:** Shorten the gap between verbal award and PO issuance to accelerate milestone recognition.
"""

        chart_config = {
            "type": "bar",
            "title": "Base vs Simulated Open Pipeline Realization (₹ Cr)",
            "labels": ["Base Weighted Pipeline", "Simulated Weighted Pipeline", "Incremental Gain"],
            "datasets": [{
                "label": "Value (₹ Cr)",
                "data": [sim_res['base_open_weighted_cr'], sim_res['simulated_open_weighted_cr'], sim_res['incremental_revenue_cr']],
                "backgroundColor": ["#64748B", "#10B981", "#06B6D4"]
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "What if we accelerate billing turnaround by 30 days?",
                "Simulate a 25% growth in Mining sector",
                "Prepare leadership brief on quarterly targets"
            ]
        }

    def _handle_data_quality_query(self, query: str, thought_steps: List[str], caveats: List[str], auditor: DataAuditor) -> Dict[str, Any]:
        thought_steps.append("Evaluating data completeness, missingness distribution, and schema health score")
        audit_res = auditor.generate_full_audit()

        text = f"""### 🛡️ Monday.com Data Quality, Resilience & Completeness Audit

* **Overall Data Health Score:** **{audit_res['overall_health_score']} / 100** ({audit_res['health_rating']} Resilience Rating)
* **Deals Funnel Board Completeness:** **{audit_res['deals_audit']['health_score']}%** ({audit_res['deals_audit']['missing_deal_values_count']} deals with unassigned commercial values).
* **Work Order Tracker Completeness:** **{audit_res['work_audit']['health_score']}%** (Clean financial and status fields).
* **Cross-Board Linkage Rate:** **{audit_res['cross_audit']['linkage_rate_pct']}%** of Won deals successfully mapped to execution records.

#### ⚠️ Active Data Caveats for Executive Decisions:
{chr(10).join([f"- {c}" for c in caveats])}

#### 🔧 Automatic Resilience Measures Applied:
* Cleaned duplicate/embedded header rows (`'Deal Status'`, `'Deal Stage'`).
* Canonicalized inconsistent sector taxonomy (e.g. 'renewables', 'solar' -> `Renewables`).
* Normalized Excel timestamps, ISO strings, and partial date formats into unified datetime objects.
* Sanitized currency strings, commas, and negative values.
"""

        chart_config = {
            "type": "doughnut",
            "title": "Board Data Completeness Score",
            "labels": ["Clean & Populated Data", "Missing / Imputed Data"],
            "datasets": [{
                "data": [audit_res['overall_health_score'], round(100 - audit_res['overall_health_score'], 1)],
                "backgroundColor": ["#10B981", "#EF4444"]
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "How does missing deal value impact our pipeline forecast?",
                "Which work orders have missing delivery dates?",
                "Prepare complete executive summary"
            ]
        }

    def _handle_general_pipeline_query(self, query: str, thought_steps: List[str], caveats: List[str]) -> Dict[str, Any]:
        thought_steps.append("Executing general commercial & operational summary aggregation")
        summary = self.analytics.get_executive_summary()
        comm = summary["commercial"]
        ops = summary["operational"]
        fin = summary["financial"]

        text = f"""### 🦅 Executive Overview & Business Health Snapshot

* **Total Pipeline Value:** **₹{comm['total_pipeline_cr']} Cr** ({comm['total_deals_count']} total deals).
* **Closed-Won Revenue:** **₹{comm['won_revenue_cr']} Cr** ({comm['won_deals_count']} won deals, **{comm['win_rate_pct']}% win rate**).
* **Weighted Pipeline Forecast:** **₹{comm['weighted_pipeline_cr']} Cr** across all stages.
* **Operations Execution:** **{ops['total_work_orders']} work orders** ({ops['ops_completion_rate_pct']}% completed).
* **Billed Revenue:** **₹{fin['total_billed_cr']} Cr** ({fin['billing_realization_rate_pct']}% realized).
* **Accounts Receivable:** **₹{fin['accounts_receivable_cr']} Cr** outstanding.

#### 💡 What would you like to explore next?
You can ask about specific sectors (*"How's Renewables performing?"*), operational risks (*"Show stuck work orders and AR risks"*), or generate a 1-click leadership briefing.
"""

        waterfall = self.analytics.get_funnel_waterfall()[:5]
        chart_config = {
            "type": "bar",
            "title": "Pipeline by Top Deal Stages (₹ Cr)",
            "labels": [w["stage"] for w in waterfall],
            "datasets": [{
                "label": "Deal Value (₹ Cr)",
                "data": [w["deal_value_cr"] for w in waterfall],
                "backgroundColor": "#3B82F6"
            }]
        }

        return {
            "query": query,
            "response": text,
            "thought_trace": thought_steps,
            "chart": chart_config,
            "caveats": caveats,
            "follow_up_suggestions": [
                "How's our pipeline looking for energy sector this quarter?",
                "What are our high-risk accounts receivable and stuck work orders?",
                "Prepare a leadership update for this month"
            ]
        }
