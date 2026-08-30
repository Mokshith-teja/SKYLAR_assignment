"""
Packaging script for Skylark Drones Monday.com BI Agent.
Creates a clean, production-ready submission ZIP file.
"""

import zipfile
import os

FILES_TO_INCLUDE = [
    "app.py",
    "bi_agent.py",
    "analytics_engine.py",
    "leadership_generator.py",
    "monday_client.py",
    "data_cleaner.py",
    "data_auditor.py",
    "mcp_server.py",
    "test_suite.py",
    "requirements.txt",
    "decision_log.md",
    "README.md",
    "Deal funnel Data.xlsx",
    "Work_Order_Tracker Data.xlsx"
]

STATIC_FILES = [
    "static/index.html",
    "static/styles.css",
    "static/app.js"
]

def create_bundle(output_zip="skylark_monday_bi_agent_submission.zip"):
    print(f"Creating submission bundle: {output_zip}")
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
        for f in FILES_TO_INCLUDE:
            if os.path.exists(f):
                zipf.write(f, arcname=f)
                print(f"  + Added: {f}")
            else:
                print(f"  ! Warning: {f} not found")

        for f in STATIC_FILES:
            if os.path.exists(f):
                zipf.write(f, arcname=f)
                print(f"  + Added: {f}")
            else:
                print(f"  ! Warning: {f} not found")

    print(f"Successfully packaged {output_zip} ({os.path.getsize(output_zip) / 1024:.1f} KB)")

if __name__ == "__main__":
    create_bundle()
