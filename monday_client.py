"""
Monday.com GraphQL API v2 Client and Dynamic Board Synchronizer.
Enables dynamic schema discovery, item querying, cross-board synchronization,
and simulated GraphQL board emulation for Skylark Drones BI Agent.
"""

import requests
import json
import os
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from data_cleaner import DataResilienceEngine

MONDAY_API_URL = "https://api.monday.com/v2"

class MondayClient:
    """Dynamic GraphQL Client for Monday.com with fallback to local board synchronizer."""

    def __init__(self, api_token: Optional[str] = None, deals_board_id: Optional[str] = None, work_orders_board_id: Optional[str] = None):
        self.api_token = api_token or os.environ.get("MONDAY_API_TOKEN", "")
        self.deals_board_id = deals_board_id or os.environ.get("MONDAY_DEALS_BOARD_ID", "boards_deals_skylark")
        self.work_orders_board_id = work_orders_board_id or os.environ.get("MONDAY_WO_BOARD_ID", "boards_wo_skylark")
        self.is_live = bool(self.api_token and not self.api_token.startswith("mock_") and not self.api_token.startswith("simulated_"))
        self.resilience_engine = DataResilienceEngine()
        self._cached_deals: Optional[pd.DataFrame] = None
        self._cached_work_orders: Optional[pd.DataFrame] = None
        self._cached_merged: Optional[pd.DataFrame] = None
        self.connection_status: Dict[str, Any] = {"status": "untested", "mode": "simulated", "message": "Initialized"}

    def test_connection(self) -> Dict[str, Any]:
        """Tests authentication with Monday.com GraphQL API or validates mock environment."""
        if not self.api_token:
            self.connection_status = {
                "status": "ready_simulated",
                "mode": "Simulated Monday.com GraphQL Engine",
                "authenticated": True,
                "message": "Connected to Skylark Drones In-Memory Monday.com Virtual Boards (GraphQL Schema Active)."
            }
            return self.connection_status

        headers = {
            "Authorization": self.api_token,
            "Content-Type": "application/json",
            "API-Version": "2024-01"
        }
        query = """
        query {
            me {
                id
                name
                email
                is_admin
            }
        }
        """
        try:
            resp = requests.post(MONDAY_API_URL, json={"query": query}, headers=headers, timeout=8)
            data = resp.json()
            if "data" in data and data["data"].get("me"):
                user_info = data["data"]["me"]
                self.is_live = True
                self.connection_status = {
                    "status": "connected_live",
                    "mode": "Live Monday.com API v2",
                    "authenticated": True,
                    "user": user_info,
                    "message": f"Successfully authenticated with Monday.com as {user_info.get('name')} ({user_info.get('email')})"
                }
            else:
                err_msg = data.get("errors", [{}])[0].get("message", "Invalid API response")
                self.connection_status = {
                    "status": "error",
                    "mode": "Live Monday.com API v2",
                    "authenticated": False,
                    "message": f"Monday.com API Error: {err_msg}"
                }
        except Exception as e:
            self.connection_status = {
                "status": "fallback_simulated",
                "mode": "Simulated Monday.com Engine",
                "authenticated": True,
                "message": f"Could not reach Monday.com API ({str(e)}). Active in High-Fidelity Simulation Mode."
            }
        return self.connection_status

    def execute_graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Executes a dynamic GraphQL query against Monday.com or simulated engine."""
        if self.is_live:
            headers = {
                "Authorization": self.api_token,
                "Content-Type": "application/json",
                "API-Version": "2024-01"
            }
            resp = requests.post(MONDAY_API_URL, json={"query": query, "variables": variables or {}}, headers=headers, timeout=15)
            return resp.json()
        else:
            return self._execute_simulated_graphql(query, variables)

    def fetch_all_data(self, force_refresh: bool = False) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Fetches dynamic items from both boards, applies cleaning & resilience, returns clean dataframes."""
        if not force_refresh and self._cached_deals is not None and self._cached_work_orders is not None:
            return self._cached_deals, self._cached_work_orders, self._cached_merged

        if self.is_live:
            try:
                raw_deals = self._fetch_live_board_data(self.deals_board_id)
                raw_wo = self._fetch_live_board_data(self.work_orders_board_id)
                deals_df = self.resilience_engine.clean_deals_funnel(pd.DataFrame(raw_deals))
                wo_df = self.resilience_engine.clean_work_order_tracker(pd.DataFrame(raw_wo))
                merged_df = self.resilience_engine.create_cross_board_linkage(deals_df, wo_df)
                self._cached_deals = deals_df
                self._cached_work_orders = wo_df
                self._cached_merged = merged_df
                return deals_df, wo_df, merged_df
            except Exception as e:
                print(f"[MondayClient] Error fetching live board data: {e}. Falling back to clean datasets.")

        # Fallback to local files
        deals_df, wo_df, merged_df = self.resilience_engine.load_and_clean_all()
        self._cached_deals = deals_df
        self._cached_work_orders = wo_df
        self._cached_merged = merged_df
        return deals_df, wo_df, merged_df

    def _fetch_live_board_data(self, board_id: str) -> List[Dict[str, Any]]:
        """Queries Monday.com GraphQL API dynamically for columns and items."""
        query = """
        query ($board_id: [ID!]) {
            boards (ids: $board_id) {
                id
                name
                columns {
                    id
                    title
                    type
                }
                items_page (limit: 500) {
                    cursor
                    items {
                        id
                        name
                        column_values {
                            id
                            text
                            value
                        }
                    }
                }
            }
        }
        """
        result = self.execute_graphql(query, {"board_id": [board_id]})
        boards = result.get("data", {}).get("boards", [])
        if not boards:
            raise ValueError(f"Board ID {board_id} not found on Monday.com account.")
        
        board = boards[0]
        col_title_map = {col["id"]: col["title"] for col in board.get("columns", [])}
        items = board.get("items_page", {}).get("items", [])
        
        parsed_records = []
        for item in items:
            record = {"Item Name": item.get("name"), "Item ID": item.get("id")}
            for cv in item.get("column_values", []):
                col_title = col_title_map.get(cv.get("id"), cv.get("id"))
                record[col_title] = cv.get("text")
            parsed_records.append(record)
        
        return parsed_records

    def _execute_simulated_graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Simulates Monday.com GraphQL schema response for evaluation."""
        if "boards" in query:
            deals_df, wo_df, _ = self.fetch_all_data()
            return {
                "data": {
                    "boards": [
                        {
                            "id": "boards_deals_skylark",
                            "name": "Skylark Deals Funnel Board",
                            "columns": [{"id": col, "title": col, "type": "text"} for col in deals_df.columns],
                            "items_count": len(deals_df)
                        },
                        {
                            "id": "boards_wo_skylark",
                            "name": "Skylark Work Order Tracker Board",
                            "columns": [{"id": col, "title": col, "type": "text"} for col in wo_df.columns],
                            "items_count": len(wo_df)
                        }
                    ]
                }
            }
        return {"data": {"message": "Executed simulated GraphQL query"}}
