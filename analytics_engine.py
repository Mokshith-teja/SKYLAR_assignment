"""
High-Performance Business Intelligence Analytics Engine for Skylark Drones.
Calculates founder-level metrics across Deals Funnel and Work Order Tracker boards.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from monday_client import MondayClient

class BIAnalyticsEngine:
    """Core analytics engine computing commercial, operational, and financial KPIs."""

    def __init__(self, monday_client: Optional[MondayClient] = None):
        self.client = monday_client or MondayClient()

    def get_executive_summary(self) -> Dict[str, Any]:
        """Calculates top-level executive snapshot metrics."""
        deals_df, wo_df, merged_df = self.client.fetch_all_data()

        # Pipeline Calculations
        total_deals = len(deals_df)
        won_deals_df = deals_df[deals_df["Deal_Status"] == "Won"]
        open_deals_df = deals_df[deals_df["Deal_Status"] == "Open"]
        dead_deals_df = deals_df[deals_df["Deal_Status"].isin(["Dead", "Lost"])]

        total_pipeline_value = float(deals_df["Deal_Value"].sum())
        weighted_pipeline_value = float(deals_df["Weighted_Value"].sum())
        won_deals_value = float(won_deals_df["Deal_Value"].sum())
        open_deals_value = float(open_deals_df["Deal_Value"].sum())
        open_weighted_value = float(open_deals_df["Weighted_Value"].sum())

        closed_count = len(won_deals_df) + len(dead_deals_df)
        win_rate = round((len(won_deals_df) / max(1, closed_count)) * 100, 1)

        # Work Order & Financial Calculations
        total_wo = len(wo_df)
        total_contract_value = float(wo_df["Contract_Value_Excl_GST"].sum())
        total_billed = float(wo_df["Billed_Value_Excl_GST"].sum())
        total_collected = float(wo_df["Collected_Amount"].sum())
        total_unbilled = float(wo_df["Unbilled_Amount_Excl_GST"].sum())
        total_ar = float(wo_df["Accounts_Receivable"].sum())

        completed_wo = (wo_df["Execution_Status"] == "Completed").sum()
        in_progress_wo = (wo_df["Execution_Status"] == "In Progress").sum()
        blocked_wo = (wo_df["Execution_Status"] == "Blocked / At Risk").sum()
        ops_completion_rate = round((completed_wo / max(1, total_wo)) * 100, 1)

        # Realization & Cross-Board conversion
        won_with_wo = int(merged_df[merged_df["Deal_Status"] == "Won"]["Has_Work_Order"].sum())
        conversion_rate = round((won_with_wo / max(1, len(won_deals_df))) * 100, 1)

        return {
            "commercial": {
                "total_deals_count": total_deals,
                "won_deals_count": len(won_deals_df),
                "open_deals_count": len(open_deals_df),
                "win_rate_pct": win_rate,
                "total_pipeline_value_inr": total_pipeline_value,
                "total_pipeline_cr": round(total_pipeline_value / 1e7, 2),
                "weighted_pipeline_inr": weighted_pipeline_value,
                "weighted_pipeline_cr": round(weighted_pipeline_value / 1e7, 2),
                "won_revenue_inr": won_deals_value,
                "won_revenue_cr": round(won_deals_value / 1e7, 2),
                "open_pipeline_inr": open_deals_value,
                "open_pipeline_cr": round(open_deals_value / 1e7, 2),
                "open_weighted_cr": round(open_weighted_value / 1e7, 2),
                "avg_deal_size_inr": round(total_pipeline_value / max(1, (deals_df["Deal_Value"] > 0).sum()), 0)
            },
            "operational": {
                "total_work_orders": total_wo,
                "completed_work_orders": int(completed_wo),
                "in_progress_work_orders": int(in_progress_wo),
                "blocked_work_orders": int(blocked_wo),
                "ops_completion_rate_pct": ops_completion_rate,
                "won_to_wo_conversion_pct": conversion_rate,
                "avg_project_duration_days": round(wo_df["Project_Duration_Days"].dropna().mean(), 1) if not wo_df["Project_Duration_Days"].dropna().empty else 0
            },
            "financial": {
                "total_executed_contract_inr": total_contract_value,
                "total_executed_contract_cr": round(total_contract_value / 1e7, 2),
                "total_billed_inr": total_billed,
                "total_billed_cr": round(total_billed / 1e7, 2),
                "total_collected_inr": total_collected,
                "total_collected_cr": round(total_collected / 1e7, 2),
                "unbilled_backlog_inr": total_unbilled,
                "unbilled_backlog_cr": round(total_unbilled / 1e7, 2),
                "accounts_receivable_inr": total_ar,
                "accounts_receivable_cr": round(total_ar / 1e7, 2),
                "billing_realization_rate_pct": round((total_billed / max(1, total_contract_value)) * 100, 1)
            }
        }

    def get_sector_breakdown(self) -> List[Dict[str, Any]]:
        """Calculates sector-level commercial, operational, and billing performance."""
        deals_df, wo_df, _ = self.client.fetch_all_data()

        sector_deals = deals_df.groupby("Sector").agg(
            total_deals=("Deal_Name_Clean", "count"),
            won_deals=("Deal_Status", lambda s: (s == "Won").sum()),
            deal_value=("Deal_Value", "sum"),
            weighted_value=("Weighted_Value", "sum")
        ).reset_index()

        sector_wo = wo_df.groupby("Sector").agg(
            total_work_orders=("Deal_Name_Clean", "count"),
            contract_value=("Contract_Value_Excl_GST", "sum"),
            billed_value=("Billed_Value_Excl_GST", "sum"),
            unbilled_value=("Unbilled_Amount_Excl_GST", "sum"),
            ar_value=("Accounts_Receivable", "sum"),
            completed_wo=("Execution_Status", lambda s: (s == "Completed").sum())
        ).reset_index()

        merged_sectors = pd.merge(sector_deals, sector_wo, on="Sector", how="outer").fillna(0)
        
        records = []
        for _, row in merged_sectors.iterrows():
            total_d = int(row["total_deals"])
            won_d = int(row["won_deals"])
            records.append({
                "sector": row["Sector"],
                "total_deals": total_d,
                "won_deals": won_d,
                "win_rate_pct": round((won_d / max(1, total_d)) * 100, 1),
                "deal_value_cr": round(float(row["deal_value"]) / 1e7, 2),
                "weighted_value_cr": round(float(row["weighted_value"]) / 1e7, 2),
                "work_orders_count": int(row["total_work_orders"]),
                "contract_value_cr": round(float(row["contract_value"]) / 1e7, 2),
                "billed_value_cr": round(float(row["billed_value"]) / 1e7, 2),
                "unbilled_value_cr": round(float(row["unbilled_value"]) / 1e7, 2),
                "ar_exposure_cr": round(float(row["ar_value"]) / 1e7, 2),
                "execution_completion_pct": round((row["completed_wo"] / max(1, row["total_work_orders"])) * 100, 1)
            })

        return sorted(records, key=lambda x: x["deal_value_cr"], reverse=True)

    def get_funnel_waterfall(self) -> List[Dict[str, Any]]:
        """Calculates stage-by-stage pipeline distribution."""
        deals_df, _, _ = self.client.fetch_all_data()

        stage_counts = deals_df.groupby("Deal_Stage").agg(
            count=("Deal_Name_Clean", "count"),
            deal_value=("Deal_Value", "sum"),
            weighted_value=("Weighted_Value", "sum")
        ).reset_index()

        records = []
        for _, row in stage_counts.iterrows():
            records.append({
                "stage": row["Deal_Stage"],
                "count": int(row["count"]),
                "deal_value_cr": round(float(row["deal_value"]) / 1e7, 2),
                "weighted_value_cr": round(float(row["weighted_value"]) / 1e7, 2)
            })

        return sorted(records, key=lambda x: x["deal_value_cr"], reverse=True)

    def get_ar_exposure_list(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """Retrieves top accounts receivable risks and high-exposure clients."""
        _, wo_df, _ = self.client.fetch_all_data()

        ar_orders = wo_df[wo_df["Accounts_Receivable"] > 0].copy()
        ar_orders = ar_orders.sort_values(by="Accounts_Receivable", ascending=False)

        results = []
        for _, row in ar_orders.head(top_n).iterrows():
            results.append({
                "deal_name": row["Deal_Name_Clean"],
                "customer_code": row["Customer_Code"],
                "sector": row["Sector"],
                "contract_value": float(row["Contract_Value_Excl_GST"]),
                "billed_value": float(row["Billed_Value_Excl_GST"]),
                "accounts_receivable": float(row["Accounts_Receivable"]),
                "accounts_receivable_cr": round(float(row["Accounts_Receivable"]) / 1e7, 2),
                "execution_status": row["Execution_Status"],
                "kam_code": row["KAM_Code"]
            })

        return results

    def get_rep_performance(self) -> List[Dict[str, Any]]:
        """Calculates BD / Account Executive commercial performance."""
        deals_df, _, _ = self.client.fetch_all_data()

        owners = deals_df.groupby("Owner_Code").agg(
            total_deals=("Deal_Name_Clean", "count"),
            won_deals=("Deal_Status", lambda s: (s == "Won").sum()),
            deal_value=("Deal_Value", "sum"),
            weighted_value=("Weighted_Value", "sum")
        ).reset_index()

        results = []
        for _, row in owners.iterrows():
            total_d = int(row["total_deals"])
            won_d = int(row["won_deals"])
            results.append({
                "owner_code": row["Owner_Code"],
                "total_deals": total_d,
                "won_deals": won_d,
                "win_rate_pct": round((won_d / max(1, total_d)) * 100, 1),
                "deal_value_cr": round(float(row["deal_value"]) / 1e7, 2),
                "weighted_value_cr": round(float(row["weighted_value"]) / 1e7, 2)
            })

        return sorted(results, key=lambda x: x["deal_value_cr"], reverse=True)

    def run_what_if_simulation(self, win_rate_uplift_pct: float = 10.0, energy_boost_pct: float = 15.0) -> Dict[str, Any]:
        """Runs strategic what-if scenario simulations for executive planning."""
        deals_df, wo_df, _ = self.client.fetch_all_data()

        base_summary = self.get_executive_summary()
        base_open_cr = base_summary["commercial"]["open_weighted_cr"]

        # Simulate conversion uplift on open pipeline
        simulated_deals = deals_df.copy()
        open_mask = simulated_deals["Deal_Status"] == "Open"
        renew_mask = open_mask & (simulated_deals["Sector"].isin(["Renewables", "Powerline"]))

        # Apply uplifts
        simulated_deals.loc[open_mask, "Sim_Prob"] = (simulated_deals.loc[open_mask, "Probability"] * (1 + win_rate_uplift_pct / 100)).clip(0, 1.0)
        simulated_deals.loc[renew_mask, "Sim_Prob"] = (simulated_deals.loc[renew_mask, "Sim_Prob"] * (1 + energy_boost_pct / 100)).clip(0, 1.0)
        simulated_deals["Sim_Weighted_Value"] = simulated_deals["Deal_Value"] * simulated_deals["Sim_Prob"].fillna(simulated_deals["Probability"])

        sim_open_weighted_cr = round(simulated_deals.loc[open_mask, "Sim_Weighted_Value"].sum() / 1e7, 2)
        incremental_revenue_cr = round(sim_open_weighted_cr - base_open_cr, 2)

        return {
            "base_open_weighted_cr": base_open_cr,
            "simulated_open_weighted_cr": sim_open_weighted_cr,
            "incremental_revenue_cr": incremental_revenue_cr,
            "win_rate_uplift_pct": win_rate_uplift_pct,
            "energy_boost_pct": energy_boost_pct,
            "strategic_impact": f"A {win_rate_uplift_pct}% general win rate uplift combined with a {energy_boost_pct}% energy acceleration unlocks an estimated +₹{incremental_revenue_cr} Cr in near-term cashflow."
        }
