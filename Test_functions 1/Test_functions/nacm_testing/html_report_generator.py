"""
HTML Report Generator
Generates a standalone HTML report for NACM test results.
"""

import os
import datetime
import html
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

def _safe_escape(value: Any, default: str = "") -> str:
    """Safely escape a value for HTML, handling None/Non-string types."""
    if value is None:
        return html.escape(default)
    return html.escape(str(value))

def generate_html_report(
    results: List[Dict[str, Any]], 
    output_file: str,
    context: Optional[Dict[str, str]] = None
) -> str:
    """
    Generate a standalone HTML report from test results.
    
    Args:
        results: List of test result dictionaries.
        output_file: Path to save the HTML file.
        context: Optional dictionary with 'customer', 'suite', 'device'.
        
    Returns:
        Absolute path to the generated file.
    """
    
    # Defaults
    ctx = context or {}
    customer = html.escape(ctx.get('customer', 'Unknown'))
    suite = html.escape(ctx.get('suite', 'Unknown'))
    device = html.escape(ctx.get('device', 'Unknown'))
    
    # Calculate Summary Stats
    total = len(results)
    granted = sum(1 for r in results if r.get("result") == "access-granted")
    denied = sum(1 for r in results if r.get("result") == "access-denied")
    failed = sum(1 for r in results if r.get("result") == "failed")
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NACM Test Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: #fff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        header {{
            border-bottom: 2px solid #eee;
            margin-bottom: 20px;
            padding-bottom: 10px;
        }}
        h1 {{ margin: 0; color: #2c3e50; }}
        .meta {{ color: #7f8c8d; font-size: 0.9em; margin-top: 5px; }}
        
        .context-box {{
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 15px;
            margin-bottom: 25px;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
        }}
        .context-item {{
            margin: 5px 15px 5px 0;
        }}
        .context-label {{
            font-weight: bold;
            color: #555;
            margin-right: 5px;
            text-transform: uppercase;
            font-size: 0.85em;
        }}
        
        /* Summary Section */
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }}
        .card {{
            padding: 20px;
            border-radius: 6px;
            color: white;
            text-align: center;
        }}
        .bg-total {{ background-color: #34495e; }}
        .bg-granted {{ background-color: #27ae60; }}
        .bg-denied {{ background-color: #c0392b; }}
        .bg-failed {{ background-color: #f39c12; }}
        
        .card h2 {{ margin: 0; font-size: 2.5em; }}
        .card p {{ margin: 5px 0 0 0; opacity: 0.9; }}

        /* Table Styles */
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            table-layout: fixed; /* Helps with layout stability */
        }}
        th, td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid #e5e5e5;
            word-wrap: break-word;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: 600;
            color: #2c3e50;
        }}
        tr {{
            vertical-align: top;
        }}
        tr:hover {{ background-color: #f9f9f9; }}
        
        /* Badges */
        .badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: bold;
            color: white;
            text-transform: uppercase;
            display: inline-block;
        }}
        .badge-granted {{ background-color: #27ae60; }}
        .badge-denied {{ background-color: #c0392b; }}
        .badge-failed {{ background-color: #f39c12; }}
        
        /* Details Section */
        details {{
            width: 100%;
            display: block;
            margin-top: 10px;
        }}
        summary {{
            color: #3498db;
            font-weight: 500;
            cursor: pointer;
            outline: none;
        }}
        .details-container {{
            width: 100%;
            max-width: 100%; 
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 4px;
            margin-top: 10px;
            border-left: 4px solid #3498db;
            box-sizing: border-box;
        }}
        pre {{
            white-space: pre-wrap;
            overflow-x: auto;
            max-width: 100%;
            border-radius: 8px;
            padding: 12px;
            background: #1e1e1e;
            color: #f8f8f2;
            margin: 5px 0 15px 0;
            font-size: 0.9em;
            position: relative;
        }}
        .label {{
            font-weight: bold;
            color: #7f8c8d;
            font-size: 0.85em;
            text-transform: uppercase;
            margin-bottom: 5px;
            display: inline-block;
        }}
        .copy-btn {{
            background-color: #4b4b4b;
            color: white;
            border: none;
            border-radius: 4px;
            padding: 4px 8px;
            font-size: 0.8em;
            cursor: pointer;
            margin-left: 10px;
            transition: background 0.2s;
        }}
        .copy-btn:hover {{
            background-color: #666;
        }}
        .error-inline {{
            color: #d35400;
            font-size: 0.9em;
            margin-top: 5px;
            font-weight: 500;
        }}
        
        /* Column Widths */
        .col-id {{ width: 50px; }}
        .col-name {{ width: 30%; }}
        .col-exp {{ width: 15%; }}
        .col-status {{ width: 20%; }}
        .col-details {{ width: auto; }}
        
    </style>
    <script>
    function copyToClipboard(id) {{
        const el = document.getElementById(id);
        if (!el) return;
        const text = el.innerText;
        navigator.clipboard.writeText(text).then(function() {{
            alert('Copied to clipboard!');
        }}, function(err) {{
            console.error('Could not copy text: ', err);
        }});
    }}
    </script>
</head>
<body>
    <div class="container">
        <header>
            <h1>NACM Test Report</h1>
            <div class="meta">Generated: {timestamp}</div>
        </header>
        
        <div class="context-box">
            <div class="context-item">
                <span class="context-label">Customer:</span> {customer}
            </div>
            <div class="context-item">
                <span class="context-label">Test Suite:</span> {suite}
            </div>
            <div class="context-item">
                <span class="context-label">Device:</span> {device}
            </div>
        </div>
        
        <div class="summary-grid">
            <div class="card bg-total">
                <h2>{total}</h2>
                <p>Total Tests</p>
            </div>
            <div class="card bg-granted">
                <h2>{granted}</h2>
                <p>Granted</p>
            </div>
            <div class="card bg-denied">
                <h2>{denied}</h2>
                <p>Denied</p>
            </div>
            <div class="card bg-failed">
                <h2>{failed}</h2>
                <p>Failed</p>
            </div>
        </div>
        
        <h2>Test Details</h2>
        <table>
            <thead>
                <tr>
                    <th class="col-id">ID</th>
                    <th class="col-name">Name / RPC</th>
                    <th class="col-exp">Expected</th>
                    <th class="col-status">Status</th>
                    <th class="col-details">Details</th>
                </tr>
            </thead>
            <tbody>
"""
    
    for i, res in enumerate(results, 1):
        try:
            name = _safe_escape(res.get("name"), "Unknown")
            result_status = str(res.get("result") or "UNKNOWN")
            expected = _safe_escape(res.get("expected_result"), "N/A")
            
            # Color mapping
            if result_status == "access-granted":
                badge_class = "badge-granted"
                status_text = "GRANTED"
            elif result_status == "access-denied":
                badge_class = "badge-denied"
                status_text = "DENIED"
            else:
                badge_class = "badge-failed"
                status_text = "FAILED"

            # Payloads
            raw_sent = res.get('raw_rpc_sent')
            payload = res.get('rpc_payload')
            req_content = raw_sent if raw_sent is not None else (payload if payload is not None else "")
            req_payload = _safe_escape(req_content)
            
            reply_payload = _safe_escape(res.get('rpc_reply'))
            
            # Error Info
            err_info = res.get('error_info')
            error_short = ""
            error_msg = ""
            
            if isinstance(err_info, dict):
                error_msg = _safe_escape(err_info.get('error_message'))
                # For inline display, grab first line
                if error_msg:
                    first_line = error_msg.split('\\n')[0]
                    # Cap length if crazy long
                    if len(first_line) > 80:
                        first_line = first_line[:77] + "..."
                    error_short = first_line
            
            # IDs for clipboard
            req_id = f"req-{i}"
            res_id = f"res-{i}"
            
            html_content += f"""
                    <tr>
                        <td>{i}</td>
                        <td>{name}</td>
                        <td><code>{expected}</code></td>
                        <td>
                            <span class="badge {badge_class}">{status_text}</span>
                            {f'<div class="error-inline">(Error: {error_short})</div>' if (status_text == "FAILED" and error_short) else ''}
                        </td>
                        <td>
                            <details>
                                <summary>Show Logs</summary>
                                <div class="details-container">
                                    <div>
                                        <span class="label">RPC Request</span>
                                        <button class="copy-btn" onclick="copyToClipboard('{req_id}')">Copy</button>
                                    </div>
                                    <pre id="{req_id}">{req_payload}</pre>
                                    
                                    <div>
                                        <span class="label">RPC Reply</span>
                                        <button class="copy-btn" onclick="copyToClipboard('{res_id}')">Copy</button>
                                    </div>
                                    <pre id="{res_id}">{reply_payload}</pre>
                                    
                                    {f'<div style="color:#c0392b; margin-top:10px;"><strong>Error Details:</strong> {error_msg}</div>' if error_msg else ''}
                                </div>
                            </details>
                        </td>
                    </tr>
            """
        except Exception as e:
            logger.error(f"Error processing result {i}: {e}")
            continue

    html_content += """
            </tbody>
        </table>
    </div>
</body>
</html>
"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return os.path.abspath(output_file)
