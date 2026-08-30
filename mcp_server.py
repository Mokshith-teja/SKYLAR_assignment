"""
Model Context Protocol (MCP) Server for Skylark Drones Monday.com BI Agent.
Exposes standard MCP tool interfaces for AI agents to query Monday.com boards and BI metrics.
"""

from typing import Dict, Any, List, Optional
import json
import pandas as pd
from monday_client import MondayClient
from data_auditor import DataAuditor

class MondayMCPServer:
    """MCP Tools Provider for Monday.com Business Intelligence."""

    def __init__(self, monday_client: Optional[MondayClient] = None):
        self.client = monday_client or MondayClient()

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Returns MCP tool definitions for agent tool-calling."""
        return [
            {
                "name": "query_deals_board",
                "description": "Queries the Monday.com Deals Funnel board with optional filters for sector, stage, status, or owner.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sector": {"type": "string", "description": "Filter by sector (e.g. Mining, Renewables, Powerline, Railways)"},
                        "status": {"type": "string", "description": "Filter by status (Won, Open, Dead, On Hold)"},
                        "stage": {"type": "string", "description": "Filter by deal stage"},
                        "owner": {"type": "string", "description": "Filter by owner code"}
                    }
                }
            },
            {
                "name": "query_work_orders_board",
                "description": "Queries the Monday.com Work Order Tracker board for execution status, unbilled amounts, and accounts receivable.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "execution_status": {"type": "string", "description": "Filter by execution status (Completed, In Progress, Blocked / At Risk)"},
                        "sector": {"type": "string", "description": "Filter by sector"},
                        "only_with_ar": {"type": "boolean", "description": "Whether to return only work orders with outstanding Accounts Receivable"}
                    }
                }
            },
            {
                "name": "get_cross_board_insights",
                "description": "Queries across both Deals Funnel and Work Order Tracker to evaluate revenue realization, unbilled backlog, and commercial-to-operational conversion.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sector": {"type": "string", "description": "Optional sector focus"}
                    }
                }
            },
            {
                "name": "get_data_health_audit",
                "description": "Returns completeness score, missingness breakdown, and executive data caveats across all Monday.com boards.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Executes tool request dynamically."""
        deals_df, wo_df, merged_df = self.client.fetch_all_data()

        if tool_name == "query_deals_board":
            df = deals_df.copy()
            if arguments.get("sector"):
                df = df[df["Sector"].str.lower() == arguments["sector"].lower()]
            if arguments.get("status"):
                df = df[df["Deal_Status"].str.lower() == arguments["status"].lower()]
            if arguments.get("owner"):
                df = df[df["Owner_Code"].str.lower() == arguments["owner"].lower()]
            
            return {
                "count": len(df),
                "total_deal_value": float(df["Deal_Value"].sum()),
                "weighted_value": float(df["Weighted_Value"].sum()),
                "sample_deals": df[["Deal_Name_Clean", "Sector", "Deal_Status", "Deal_Value", "Probability"]].head(15).to_dict(orient="records")
            }

        elif tool_name == "query_work_orders_board":
            df = wo_df.copy()
            if arguments.get("sector"):
                df = df[df["Sector"].str.lower() == arguments["sector"].lower()]
            if arguments.get("execution_status"):
                df = df[df["Execution_Status"].str.lower() == arguments["execution_status"].lower()]
            if arguments.get("only_with_ar"):
                df = df[df["Accounts_Receivable"] > 0]
            
            return {
                "count": len(df),
                "total_contract_value": float(df["Contract_Value_Excl_GST"].sum()),
                "total_billed": float(df["Billed_Value_Excl_GST"].sum()),
                "total_unbilled": float(df["Unbilled_Amount_Excl_GST"].sum()),
                "total_ar": float(df["Accounts_Receivable"].sum()),
                "sample_orders": df[["Deal_Name_Clean", "Sector", "Execution_Status", "Contract_Value_Excl_GST", "Accounts_Receivable"]].head(15).to_dict(orient="records")
            }

        elif tool_name == "get_cross_board_insights":
            df = merged_df.copy()
            if arguments.get("sector"):
                df = df[df["Sector"].str.lower() == arguments["sector"].lower()]
            
            won_df = df[df["Deal_Status"] == "Won"]
            return {
                "won_deals_count": len(won_df),
                "won_deals_with_work_orders": int(won_df["Has_Work_Order"].sum()),
                "won_deals_deal_value_sum": float(won_df["Deal_Value"].sum()),
                "work_orders_contract_value_sum": float(won_df["WO_Total_Contract_Value"].sum()),
                "work_orders_billed_sum": float(won_df["WO_Total_Billed"].sum()),
                "unbilled_backlog": float(won_df["WO_Total_Unbilled"].sum()),
                "ar_exposure": float(won_df["WO_Total_AR"].sum())
            }

        elif tool_name == "get_data_health_audit":
            auditor = DataAuditor(deals_df, wo_df, merged_df)
            return auditor.generate_full_audit()

        return {"error": f"Tool '{tool_name}' not recognized."}
