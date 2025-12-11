from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys
import glob
import asyncio
from typing import Optional, List

# Ensure parent directory is in python path to import nacm_testing
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import Core Logic (reusing existing code)
from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.tests import load_tests
from nacm_testing import html_report_generator
from gui.config_manager import ConfigManager

app = FastAPI(title="NETCONF Studio Web")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static
app.mount("/static", StaticFiles(directory=os.path.join(current_dir, "static")), name="static")

# Models
class SettingsModel(BaseModel):
    host: str
    port: int
    username: str
    password: Optional[str] = ""

class RunSuiteModel(BaseModel):
    customer: str
    xml_file: Optional[str] = None # For custom files

# --- Endpoints ---

@app.get("/ui", response_class=HTMLResponse)
async def serve_ui():
    """Serve the main Single Page App."""
    with open(os.path.join(current_dir, "templates", "index.html"), "r") as f:
        return f.read()

@app.get("/")
async def root():
    return FileResponse(os.path.join(current_dir, "templates", "index.html"))

@app.get("/api/config")
async def get_config():
    """Get current connection settings."""
    return ConfigManager.load_connection_settings()

@app.post("/api/config")
async def save_config(settings: SettingsModel):
    """Save connection settings."""
    data = settings.dict()
    ConfigManager.save_connection_settings(data)
    return {"status": "saved"}

@app.get("/api/customers")
async def get_customers():
    """Get list of available customers/suites."""
    # Logic extracted from main.py map
    return [
        {"name": "AT&T", "file": "AT&T_rpc.xml"},
        {"name": "Frontier", "file": "frontier_rpc.xml"},
        {"name": "Orange", "file": "orange_rpc.xml"},
        {"name": "Custom", "file": None}
    ]

@app.get("/api/reports")
async def list_reports():
    """List generated reports."""
    report_dir = os.path.join(parent_dir, "reports")
    if not os.path.exists(report_dir):
        return []
    
    files = glob.glob(os.path.join(report_dir, "*.html"))
    files.sort(key=os.path.getmtime, reverse=True)
    
    return [{"filename": os.path.basename(f), "modified": os.path.getmtime(f)} for f in files]

@app.get("/api/reports/{filename}")
async def get_report(filename: str):
    """Serve a specific report."""
    report_path = os.path.join(parent_dir, "reports", filename)
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(report_path)

from sse_starlette.sse import EventSourceResponse

@app.post("/api/run-suite")
async def run_suite(data: RunSuiteModel):
    """Run a test suite and stream logs."""
    
    async def event_generator():
        try:
            yield {"event": "log", "data": f"Starting suite for {data.customer}..."}
            
            # Load Config
            cfg = ConfigManager.load_connection_settings()
            yield {"event": "log", "data": f"Connecting to {cfg['host']}..."}
            
            client = NETCONFClient(
                host=cfg['host'],
                port=cfg['port'],
                username=cfg['username'],
                password=cfg['password'],
                hostkey_verify=False
            )
            
            if not client.connect():
                yield {"event": "error", "data": "Connection failed."}
                return

            # Determine File
            xml_file = data.xml_file
            if data.customer == "AT&T": xml_file = "AT&T_rpc.xml"
            elif data.customer == "Frontier": xml_file = "frontier_rpc.xml"
            elif data.customer == "Orange": xml_file = "orange_rpc.xml"
            
            # Use absolute path for safety
            full_xml_path = os.path.join(parent_dir, xml_file) if xml_file else None
            
            if not full_xml_path or not os.path.exists(full_xml_path):
                 yield {"event": "error", "data": f"File not found: {xml_file}"}
                 client.close_session()
                 return

            # Load Tests
            yield {"event": "log", "data": "Loading tests from XML..."}
            test_cases = load_tests(full_xml_path, use_xml=True)
            yield {"event": "log", "data": f"Loaded {len(test_cases)} tests."}
            
            runner = TestRunner(client)
            results = []
            
            for i, test in enumerate(test_cases, 1):
                yield {"event": "log", "data": f"Running [{i}]: {test.get('name')}..."}
                # Run sync valid test logic
                # We use asyncio.to_thread to not block the event loop if the runner is blocking
                result = await asyncio.to_thread(runner.run_test, test)
                results.append(result)
                
                # status = "PASS" if result.get('rpc_success', False) else "FAIL"
                # yield {"event": "log", "data": f"Result: {status}"}

            client.close_session()
            
            # Generate Report
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            report_filename = f"test_report_{timestamp}.html"
            output_path = os.path.join(parent_dir, "reports", report_filename)
             
            context = {
                "customer": data.customer,
                "suite": xml_file,
                "device": f"{cfg['host']}:{cfg['port']}",
                "user": cfg['username']
            }
            
            html_report_generator.generate_html_report(results, output_path, context)
            yield {"event": "log", "data": f"Report generated: {report_filename}"}
            yield {"event": "complete", "data": report_filename}
            
        except Exception as e:
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_generator())
