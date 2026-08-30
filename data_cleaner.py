"""
Data Resilience and Cleaning Engine for Skylark Drones Monday.com BI Agent.
Handles messy, incomplete real-world business data across Deals Funnel and Work Order Tracker.
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime
from typing import Dict, Any, Tuple, Optional, List

SECTOR_CANONICAL_MAP = {
    'renewables': 'Renewables',
    'renewable': 'Renewables',
    'solar': 'Renewables',
    'wind': 'Renewables',
    'mining': 'Mining',
    'mines': 'Mining',
    'railways': 'Railways',
    'railway': 'Railways',
    'powerline': 'Powerline',
    'power line': 'Powerline',
    'power': 'Powerline',
    'construction': 'Construction',
    'infra': 'Construction',
    'infrastructure': 'Construction',
    'dsp': 'DSP',
    'tender': 'Tender',
    'manufacturing': 'Manufacturing',
    'security and surveillance': 'Security & Surveillance',
    'security': 'Security & Surveillance',
    'aviation': 'Aviation',
    'others': 'Others',
    'other': 'Others',
    'nan': 'Others',
    'none': 'Others'
}

STAGE_PROGRESSION = {
    'A. Lead Generated': {'order': 1, 'category': 'Lead', 'default_prob': 0.10},
    'B. Sales Qualified Leads': {'order': 2, 'category': 'Qualified', 'default_prob': 0.25},
    'C. Demo Done': {'order': 3, 'category': 'Evaluation', 'default_prob': 0.40},
    'D. Feasibility': {'order': 4, 'category': 'Evaluation', 'default_prob': 0.50},
    'E. Proposal/Commercials Sent': {'order': 5, 'category': 'Proposal', 'default_prob': 0.60},
    'F. Negotiations': {'order': 6, 'category': 'Negotiation', 'default_prob': 0.75},
    'G. Project Won': {'order': 7, 'category': 'Won', 'default_prob': 1.00},
    'H. Work Order Received': {'order': 8, 'category': 'Won', 'default_prob': 1.00},
    'I. POC': {'order': 4, 'category': 'Evaluation', 'default_prob': 0.45},
    'J. Invoice sent': {'order': 9, 'category': 'Executed', 'default_prob': 1.00},
    'K. Amount Accrued': {'order': 10, 'category': 'Executed', 'default_prob': 1.00},
    'Project Completed': {'order': 11, 'category': 'Executed', 'default_prob': 1.00},
    'L. Project Lost': {'order': 99, 'category': 'Lost', 'default_prob': 0.00},
    'M. Projects On Hold': {'order': 98, 'category': 'Hold', 'default_prob': 0.15},
    'N. Not relevant at the moment': {'order': 99, 'category': 'Lost', 'default_prob': 0.00},
    'O. Not Relevant at all': {'order': 99, 'category': 'Lost', 'default_prob': 0.00},
}


def parse_flexible_date(val: Any) -> Optional[pd.Timestamp]:
    """Gracefully parses messy date formats, Excel serials, ISO strings, and partial dates."""
    if pd.isna(val) or val is None or val == '' or str(val).strip().lower() in ['nan', 'none', 'nat', '-']:
        return None
    
    if isinstance(val, (pd.Timestamp, datetime)):
        return pd.to_datetime(val)
    
    val_str = str(val).strip()
    
    # Check if header string leaked into row
    if 'date' in val_str.lower() or 'month' in val_str.lower():
        return None

    # Handle float / Excel serial timestamp
    try:
        if isinstance(val, (int, float)) or (isinstance(val_str, str) and val_str.replace('.', '', 1).isdigit() and len(val_str) <= 6):
            float_val = float(val)
            if 30000 <= float_val <= 60000:  # Valid Excel date range (1982 - 2064)
                return pd.to_datetime('1899-12-30') + pd.to_timedelta(float_val, 'D')
    except Exception:
        pass

    # Try standard pandas parsing
    try:
        parsed = pd.to_datetime(val_str, errors='coerce')
        if not pd.isna(parsed):
            return parsed
    except Exception:
        pass

    # Regex for Quarter strings like 'Q3 2025', '2025 Q3'
    q_match = re.search(r'Q([1-4])\s*[-/]?\s*(\d{4})', val_str, re.IGNORECASE)
    if q_match:
        quarter, year = int(q_match.group(1)), int(q_match.group(2))
        month = (quarter - 1) * 3 + 1
        return pd.Timestamp(year=year, month=month, day=1)
    
    return None


def clean_currency_value(val: Any) -> float:
    """Sanitizes messy numeric currency strings, removes commas, currency symbols, and handles NaNs."""
    if pd.isna(val) or val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val) if not np.isnan(val) else 0.0
    
    val_str = str(val).strip().replace(',', '').replace('₹', '').replace('Rs.', '').replace('Rs', '').replace('$', '')
    try:
        return float(val_str)
    except ValueError:
        return 0.0


def canonicalize_sector(val: Any) -> str:
    """Normalizes messy sector names into consistent taxonomy."""
    if pd.isna(val) or val is None:
        return 'Others'
    val_clean = str(val).strip().lower()
    return SECTOR_CANONICAL_MAP.get(val_clean, str(val).strip().title() if str(val).strip() else 'Others')


class DataResilienceEngine:
    """Cleans, standardizes, cross-links, and validates Monday.com Deals and Work Orders."""
    
    def __init__(self, deals_source: Any = None, work_orders_source: Any = None):
        self.raw_deals = deals_source
        self.raw_work_orders = work_orders_source
        self.clean_deals: pd.DataFrame = pd.DataFrame()
        self.clean_work_orders: pd.DataFrame = pd.DataFrame()
        self.merged_dataset: pd.DataFrame = pd.DataFrame()
        self.cleaning_stats: Dict[str, Any] = {}

    def load_and_clean_all(self, deals_path: str = 'Deal funnel Data.xlsx', work_orders_path: str = 'Work_Order_Tracker Data.xlsx') -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Loads and applies complete resilience cleaning pipeline."""
        df_deals = pd.read_excel(deals_path) if self.raw_deals is None else pd.DataFrame(self.raw_deals)
        df_work = pd.read_excel(work_orders_path, header=1 if isinstance(work_orders_path, str) else 0) if self.raw_work_orders is None else pd.DataFrame(self.raw_work_orders)
        
        self.clean_deals = self.clean_deals_funnel(df_deals)
        self.clean_work_orders = self.clean_work_order_tracker(df_work)
        self.merged_dataset = self.create_cross_board_linkage(self.clean_deals, self.clean_work_orders)
        
        return self.clean_deals, self.clean_work_orders, self.merged_dataset

    def clean_deals_funnel(self, df: pd.DataFrame) -> pd.DataFrame:
        """Purges headers, formats dates, standardizes stages and computes weighted forecast."""
        df = df.copy()
        
        # Purge duplicate embedded header rows
        if 'Deal Status' in df.columns:
            df = df[df['Deal Status'] != 'Deal Status'].copy()
        if 'Deal Stage' in df.columns:
            df = df[df['Deal Stage'] != 'Deal Stage'].copy()
        
        # Drop rows where Deal Name is null
        if 'Deal Name' in df.columns:
            df = df[df['Deal Name'].notna() & (df['Deal Name'].astype(str).str.strip() != '')].copy()
            df['Deal_Name_Clean'] = df['Deal Name'].astype(str).str.strip()
            df['Deal_Key'] = df['Deal_Name_Clean'].str.lower()
        else:
            df['Deal_Name_Clean'] = 'Unknown Deal'
            df['Deal_Key'] = 'unknown'

        # Standardize Owner & Client
        df['Owner_Code'] = df['Owner code'].fillna('UNASSIGNED').astype(str).str.strip() if 'Owner code' in df.columns else 'UNASSIGNED'
        df['Client_Code'] = df['Client Code'].fillna('UNKNOWN').astype(str).str.strip() if 'Client Code' in df.columns else 'UNKNOWN'

        # Standardize Sector
        if 'Sector/service' in df.columns:
            df['Sector'] = df['Sector/service'].apply(canonicalize_sector)
        elif 'Sector' in df.columns:
            df['Sector'] = df['Sector'].apply(canonicalize_sector)
        else:
            df['Sector'] = 'Others'

        # Clean Dates
        df['Created_Date'] = df['Created Date'].apply(parse_flexible_date) if 'Created Date' in df.columns else None
        df['Tentative_Close_Date'] = df['Tentative Close Date'].apply(parse_flexible_date) if 'Tentative Close Date' in df.columns else None
        df['Actual_Close_Date'] = df['Close Date (A)'].apply(parse_flexible_date) if 'Close Date (A)' in df.columns else None
        
        # Determine Effective Date & Quarter
        df['Effective_Date'] = df['Actual_Close_Date'].fillna(df['Tentative_Close_Date']).fillna(df['Created_Date'])
        df['Quarter'] = df['Effective_Date'].apply(lambda d: f"{d.year}-Q{(d.month-1)//3 + 1}" if pd.notna(d) else 'Unscheduled')
        df['Year'] = df['Effective_Date'].apply(lambda d: d.year if pd.notna(d) else 'Unknown')

        # Clean Financials
        deal_val_col = 'Masked Deal value' if 'Masked Deal value' in df.columns else 'Deal Value'
        if deal_val_col in df.columns:
            df['Deal_Value_Raw'] = df[deal_val_col]
            df['Deal_Value'] = df[deal_val_col].apply(clean_currency_value)
            df['Has_Known_Value'] = df[deal_val_col].notna() & (df['Deal_Value'] > 0)
        else:
            df['Deal_Value'] = 0.0
            df['Has_Known_Value'] = False

        # Clean Status & Stages
        df['Deal_Status'] = df['Deal Status'].fillna('Open').astype(str).str.strip().str.title() if 'Deal Status' in df.columns else 'Open'
        df['Deal_Stage'] = df['Deal Stage'].fillna('A. Lead Generated').astype(str).str.strip() if 'Deal Stage' in df.columns else 'A. Lead Generated'

        # Probability Mapping
        def calculate_prob(row):
            prob_str = str(row.get('Closure Probability', '')).strip().title()
            if prob_str == 'High':
                return 0.80
            elif prob_str == 'Medium':
                return 0.50
            elif prob_str == 'Low':
                return 0.20
            
            stage_info = STAGE_PROGRESSION.get(row.get('Deal_Stage', ''), {})
            if 'default_prob' in stage_info:
                return stage_info['default_prob']
            
            status = row.get('Deal_Status', '')
            if status == 'Won':
                return 1.0
            elif status in ['Dead', 'Lost']:
                return 0.0
            return 0.25

        df['Probability'] = df.apply(calculate_prob, axis=1)
        df['Weighted_Value'] = df['Deal_Value'] * df['Probability']
        
        # Product Category
        df['Product_Deal'] = df['Product deal'].fillna('Pure Service').astype(str).str.strip() if 'Product deal' in df.columns else 'Pure Service'

        return df

    def clean_work_order_tracker(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardizes execution statuses, financials, dates, and AR metrics."""
        df = df.copy()

        # Handle header in row 0 if Unnamed
        if 'Unnamed: 0' in df.columns and str(df.iloc[0]['Unnamed: 0']).strip() == 'Deal name masked':
            df.columns = df.iloc[0]
            df = df.iloc[1:].copy()

        # Rename core columns safely
        col_map = {
            'Deal name masked': 'Deal_Name_Raw',
            'Customer Name Code': 'Customer_Code',
            'Execution Status': 'Execution_Status_Raw',
            'Nature of Work': 'Nature_of_Work',
            'Sector': 'Sector_Raw',
            'Type of Work': 'Type_of_Work',
            'Amount in Rupees (Excl of GST) (Masked)': 'Contract_Value_Excl_GST',
            'Amount in Rupees (Incl of GST) (Masked)': 'Contract_Value_Incl_GST',
            'Billed Value in Rupees (Excl of GST.) (Masked)': 'Billed_Value_Excl_GST',
            'Billed Value in Rupees (Incl of GST.) (Masked)': 'Billed_Value_Incl_GST',
            'Collected Amount in Rupees (Incl of GST.) (Masked)': 'Collected_Amount',
            'Amount to be billed in Rs. (Exl. of GST) (Masked)': 'Unbilled_Amount_Excl_GST',
            'Amount to be billed in Rs. (Incl. of GST) (Masked)': 'Unbilled_Amount_Incl_GST',
            'Amount Receivable (Masked)': 'Accounts_Receivable',
            'Invoice Status': 'Invoice_Status',
            'Date of PO/LOI': 'PO_Date_Raw',
            'Probable Start Date': 'Start_Date_Raw',
            'Probable End Date': 'End_Date_Raw',
            'Data Delivery Date': 'Delivery_Date_Raw',
            'BD/KAM Personnel code': 'KAM_Code'
        }
        
        df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})

        # Purge duplicate headers
        if 'Deal_Name_Raw' in df.columns:
            df = df[df['Deal_Name_Raw'] != 'Deal name masked'].copy()
            df['Deal_Name_Clean'] = df['Deal_Name_Raw'].fillna('Unnamed Project').astype(str).str.strip()
            df['Deal_Key'] = df['Deal_Name_Clean'].str.lower()
        else:
            df['Deal_Name_Clean'] = 'Unnamed Project'
            df['Deal_Key'] = 'unnamed'

        # Clean Sector
        if 'Sector_Raw' in df.columns:
            df['Sector'] = df['Sector_Raw'].apply(canonicalize_sector)
        else:
            df['Sector'] = 'Others'

        # Clean Dates
        df['PO_Date'] = df['PO_Date_Raw'].apply(parse_flexible_date) if 'PO_Date_Raw' in df.columns else None
        df['Start_Date'] = df['Start_Date_Raw'].apply(parse_flexible_date) if 'Start_Date_Raw' in df.columns else None
        df['End_Date'] = df['End_Date_Raw'].apply(parse_flexible_date) if 'End_Date_Raw' in df.columns else None
        df['Delivery_Date'] = df['Delivery_Date_Raw'].apply(parse_flexible_date) if 'Delivery_Date_Raw' in df.columns else None

        # Clean Numeric Values
        for num_col in ['Contract_Value_Excl_GST', 'Contract_Value_Incl_GST', 'Billed_Value_Excl_GST',
                        'Billed_Value_Incl_GST', 'Collected_Amount', 'Unbilled_Amount_Excl_GST',
                        'Unbilled_Amount_Incl_GST', 'Accounts_Receivable']:
            if num_col in df.columns:
                df[num_col] = df[num_col].apply(clean_currency_value)
            else:
                df[num_col] = 0.0

        # Standardize Execution Status
        def clean_exec_status(val):
            if pd.isna(val) or not val:
                return 'Not Started'
            val_s = str(val).strip()
            if 'Completed' in val_s:
                return 'Completed'
            if 'Ongoing' in val_s or 'Executed until' in val_s:
                return 'In Progress'
            if 'Pause' in val_s or 'struck' in val_s.lower() or 'pending' in val_s.lower():
                return 'Blocked / At Risk'
            return val_s

        df['Execution_Status'] = df['Execution_Status_Raw'].apply(clean_exec_status) if 'Execution_Status_Raw' in df.columns else 'In Progress'

        # Compute Operational Metrics
        def calc_duration(row):
            if pd.notna(row.get('Start_Date')) and pd.notna(row.get('End_Date')):
                return max(0, (row['End_Date'] - row['Start_Date']).days)
            return None

        df['Project_Duration_Days'] = df.apply(calc_duration, axis=1)

        # Clean KAM & Customer
        df['Customer_Code'] = df['Customer_Code'].fillna('UNKNOWN').astype(str).str.strip() if 'Customer_Code' in df.columns else 'UNKNOWN'
        df['KAM_Code'] = df['KAM_Code'].fillna('UNASSIGNED').astype(str).str.strip() if 'KAM_Code' in df.columns else 'UNASSIGNED'

        return df

    def create_cross_board_linkage(self, df_deals: pd.DataFrame, df_work: pd.DataFrame) -> pd.DataFrame:
        """Joins Deals with Work Orders to provide unified 360-degree commercial-to-operational visibility."""
        if df_deals.empty or df_work.empty:
            return pd.DataFrame()

        # Aggregated Work Orders per Deal
        work_agg = df_work.groupby('Deal_Key').agg({
            'Contract_Value_Excl_GST': 'sum',
            'Billed_Value_Excl_GST': 'sum',
            'Collected_Amount': 'sum',
            'Unbilled_Amount_Excl_GST': 'sum',
            'Accounts_Receivable': 'sum',
            'Execution_Status': lambda s: list(s.unique()),
            'Customer_Code': 'first',
            'PO_Date': 'min',
            'Delivery_Date': 'max'
        }).reset_index().rename(columns={
            'Contract_Value_Excl_GST': 'WO_Total_Contract_Value',
            'Billed_Value_Excl_GST': 'WO_Total_Billed',
            'Collected_Amount': 'WO_Total_Collected',
            'Unbilled_Amount_Excl_GST': 'WO_Total_Unbilled',
            'Accounts_Receivable': 'WO_Total_AR',
            'Execution_Status': 'WO_Execution_Statuses',
            'Customer_Code': 'WO_Customer_Code',
            'PO_Date': 'WO_First_PO_Date',
            'Delivery_Date': 'WO_Last_Delivery_Date'
        })

        merged = pd.merge(df_deals, work_agg, on='Deal_Key', how='left')
        merged['Has_Work_Order'] = merged['WO_Total_Contract_Value'].notna() & (merged['WO_Total_Contract_Value'] > 0)
        
        # Calculate Realization Gap
        merged['Revenue_Realization_Rate'] = np.where(
            merged['Deal_Value'] > 0,
            (merged['WO_Total_Billed'].fillna(0) / merged['Deal_Value']).clip(0, 2.0),
            np.nan
        )

        return merged
