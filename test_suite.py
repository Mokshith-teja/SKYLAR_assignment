"""
Automated Test Suite for Skylark Drones Monday.com BI Agent.
Validates data cleaning resilience, Monday.com GraphQL integration, analytics accuracy, and agent query planning.
"""

import sys
import unittest
import pandas as pd
from data_cleaner import DataResilienceEngine, parse_flexible_date, clean_currency_value, canonicalize_sector
from data_auditor import DataAuditor
from monday_client import MondayClient
from mcp_server import MondayMCPServer
from analytics_engine import BIAnalyticsEngine
from leadership_generator import LeadershipUpdateGenerator
from bi_agent import SkylarkBIAgent

class TestSkylarkBIAgent(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.resilience = DataResilienceEngine()
        cls.deals_df, cls.wo_df, cls.merged_df = cls.resilience.load_and_clean_all()
        cls.client = MondayClient()
        cls.analytics = BIAnalyticsEngine(cls.client)
        cls.leadership = LeadershipUpdateGenerator(cls.analytics)
        cls.agent = SkylarkBIAgent(cls.client)
        cls.mcp = MondayMCPServer(cls.client)

    def test_01_date_and_currency_cleaning(self):
        """Tests robust parsing of messy date formats and currency strings."""
        self.assertIsNotNone(parse_flexible_date("2025-10-29"))
        self.assertIsNotNone(parse_flexible_date("Q3 2025"))
        self.assertIsNone(parse_flexible_date("Deal Status"))
        self.assertIsNone(parse_flexible_date(""))

        self.assertEqual(clean_currency_value("₹ 1,500,000.50"), 1500000.50)
        self.assertEqual(clean_currency_value("Rs. 489,360"), 489360.0)
        self.assertEqual(clean_currency_value(None), 0.0)
        self.assertEqual(canonicalize_sector("renewables"), "Renewables")
        self.assertEqual(canonicalize_sector("power line"), "Powerline")

    def test_02_data_resilience_pipeline(self):
        """Verifies duplicate header purging and dataset dimensions."""
        self.assertGreater(len(self.deals_df), 300)
        self.assertGreater(len(self.wo_df), 150)
        self.assertFalse(self.deals_df['Deal_Status'].isin(['Deal Status']).any())
        self.assertIn('Weighted_Value', self.deals_df.columns)
        self.assertIn('Accounts_Receivable', self.wo_df.columns)

    def test_03_cross_board_linkage(self):
        """Verifies entity linkage between Deals Funnel and Work Order Tracker."""
        self.assertIn('Has_Work_Order', self.merged_df.columns)
        linked_count = self.merged_df['Has_Work_Order'].sum()
        self.assertGreater(linked_count, 30, "Should link at least 30 deals across boards")

    def test_04_data_auditor(self):
        """Verifies data quality scorecard and executive caveats generation."""
        auditor = DataAuditor(self.deals_df, self.wo_df, self.merged_df)
        audit = auditor.generate_full_audit()
        self.assertIn('overall_health_score', audit)
        self.assertGreaterEqual(audit['overall_health_score'], 70)
        self.assertGreater(len(audit['executive_caveats']), 0)

    def test_05_monday_client_and_mcp(self):
        """Verifies Monday.com GraphQL API client and MCP tools."""
        conn = self.client.test_connection()
        self.assertTrue(conn['authenticated'])
        
        tools = self.mcp.get_tool_definitions()
        self.assertGreaterEqual(len(tools), 4)

        deals_tool_res = self.mcp.call_tool("query_deals_board", {"sector": "Renewables"})
        self.assertIn("count", deals_tool_res)
        self.assertGreater(deals_tool_res["count"], 0)

    def test_06_analytics_metrics(self):
        """Verifies commercial, operational and financial metric calculations."""
        summary = self.analytics.get_executive_summary()
        self.assertIn("commercial", summary)
        self.assertIn("operational", summary)
        self.assertIn("financial", summary)
        self.assertGreater(summary["commercial"]["total_pipeline_cr"], 100)
        self.assertGreater(summary["operational"]["ops_completion_rate_pct"], 0)

    def test_07_leadership_generator(self):
        """Verifies 1-click founder update and QBR deck generation."""
        report = self.leadership.generate_founder_update()
        self.assertIn("markdown", report)
        self.assertIn("Skylark Drones", report["markdown"])
        
        qbr = self.leadership.generate_qbr_deck_outline()
        self.assertEqual(len(qbr["slides"]), 4)

    def test_08_bi_agent_queries(self):
        """Tests founder-level natural language query understanding."""
        queries = [
            "How's our pipeline looking for energy sector this quarter?",
            "What are our high-risk accounts receivable and stuck work orders?",
            "Compare closed won deals with work orders",
            "Prepare a leadership update for this month",
            "Simulate impact if our overall win rate increases by 15%",
            "What data quality issues are present in our Monday.com boards?"
        ]

        for q in queries:
            res = self.agent.process_query(q)
            self.assertIn("response", res, f"Failed on query: {q}")
            self.assertIn("thought_trace", res, f"Missing thought trace on query: {q}")
            self.assertGreater(len(res["thought_trace"]), 0)

if __name__ == '__main__':
    unittest.main()
