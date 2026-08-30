"""
FastAPI Server for Skylark Drones Monday.com Business Intelligence Agent.
Serves REST APIs for Conversational Copilot, Analytics, Leadership Briefings,
and Monday.com synchronization, alongside the Obsidian Glassmorphism UI.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import os

from monday_client import MondayClient
from analytics_engine import BIAnalyticsEngine
from leadership_generator import LeadershipUpdateGenerator
from bi_agent import SkylarkBIAgent
from data_auditor import DataAuditor

app = FastAPI(title="Skylark Drones — Monday.com BI Agent", version="2.0.0")

# Initialize core services
monday_client = MondayClient()
analytics_engine = BIAnalyticsEngine(monday_client)
leadership_generator = LeadershipUpdateGenerator(analytics_engine)
bi_agent = SkylarkBIAgent(monday_client)

# Request Models
class ChatQueryRequest(BaseModel):
    query: str

class MondayConfigRequest(BaseModel):
    api_token: Optional[str] = None
    deals_board_id: Optional[str] = None
    work_orders_board_id: Optional[str] = None

class SimulationRequest(BaseModel):
    win_rate_uplift_pct: float = 10.0
    energy_boost_pct: float = 15.0


@app.get("/api/health")
async def health_check():
    """Returns system status and Monday.com connection health."""
    conn = monday_client.test_connection()
    deals_df, wo_df, merged_df = monday_client.fetch_all_data()
    auditor = DataAuditor(deals_df, wo_df, merged_df)
    audit = auditor.generate_full_audit()

    return {
        "status": "healthy",
        "connection": conn,
        "data_health": audit,
        "deals_count": len(deals_df),
        "work_orders_count": len(wo_df)
    }


@app.post("/api/chat")
async def chat_endpoint(request: ChatQueryRequest):
    """Processes natural language founder queries with conversational reasoning, metrics and charts."""
    if not request.query or not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    try:
        response = bi_agent.process_query(request.query)
        return response
    except Exception as e:
        return {
            "query": request.query,
            "response": f"An error occurred while processing the query: {str(e)}",
            "thought_trace": ["Encountered processing error", "Reverting to fallback data cache"],
            "caveats": ["Data processing temporarily encountered an exception."],
            "follow_up_suggestions": ["Show executive summary", "Check Monday.com connection"]
        }


@app.get("/api/metrics/summary")
async def get_metrics_summary():
    """Returns top-level executive snapshot metrics."""
    return analytics_engine.get_executive_summary()


@app.get("/api/metrics/sectors")
async def get_sector_metrics():
    """Returns sector-wise commercial and operational breakdown."""
    return analytics_engine.get_sector_breakdown()


@app.get("/api/metrics/waterfall")
async def get_funnel_waterfall():
    """Returns pipeline stage breakdown."""
    return analytics_engine.get_funnel_waterfall()


@app.get("/api/metrics/ar-exposure")
async def get_ar_exposure(top_n: int = 10):
    """Returns top accounts receivable exposure."""
    return analytics_engine.get_ar_exposure_list(top_n=top_n)


@app.get("/api/metrics/rep-performance")
async def get_rep_performance():
    """Returns BD rep commercial performance."""
    return analytics_engine.get_rep_performance()


@app.post("/api/metrics/simulate")
async def run_simulation(req: SimulationRequest):
    """Runs what-if simulation on open pipeline."""
    return analytics_engine.run_what_if_simulation(
        win_rate_uplift_pct=req.win_rate_uplift_pct,
        energy_boost_pct=req.energy_boost_pct
    )


@app.get("/api/leadership/founder-update")
async def get_founder_update(period: str = "Current Quarter"):
    """Generates 1-click comprehensive C-suite leadership briefing."""
    return leadership_generator.generate_founder_update(period_label=period)


@app.get("/api/leadership/qbr-deck")
async def get_qbr_deck():
    """Generates structured QBR presentation outline."""
    return leadership_generator.generate_qbr_deck_outline()


@app.post("/api/monday/configure")
async def configure_monday(config: MondayConfigRequest):
    """Updates Monday.com credentials and refreshes board sync."""
    global monday_client, analytics_engine, leadership_generator, bi_agent
    
    if config.api_token is not None:
        monday_client.api_token = config.api_token
    if config.deals_board_id is not None:
        monday_client.deals_board_id = config.deals_board_id
    if config.work_orders_board_id is not None:
        monday_client.work_orders_board_id = config.work_orders_board_id

    status = monday_client.test_connection()
    monday_client.fetch_all_data(force_refresh=True)

    return {"status": "updated", "connection": status}


# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
async def serve_index():
    """Serves the main Obsidian Glassmorphism Executive Command Center."""
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Skylark Drones Monday.com BI API is active. Static UI loading..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
