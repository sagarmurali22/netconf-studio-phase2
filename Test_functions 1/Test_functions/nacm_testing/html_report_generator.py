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
        context: Optional dictionary with 'customer', 'suite', 'device', 'user'.
        
    Returns:
        Absolute path to the generated file.
    """
    
    # Defaults
    ctx = context or {}
    customer = html.escape(ctx.get('customer', 'Unknown'))
    suite = html.escape(ctx.get('suite', 'Unknown'))
    device = html.escape(ctx.get('device', 'Unknown'))
    user = html.escape(ctx.get('user', 'Unknown'))
    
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
            max-width: 1400px;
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
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        h1 {{ margin: 0; color: #2c3e50; }}
        .meta {{ color: #7f8c8d; font-size: 0.9em; }}
        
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

        /* Filter Buttons & Actions */
        .controls {{
            margin-bottom: 15px;
            display: flex;
            justify-content: spave-between;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .filters {{
            flex-grow: 1;
        }}
        .filter-btn {{
            background-color: #e0e0e0;
            border: none;
            padding: 8px 15px;
            border-radius: 20px;
            cursor: pointer;
            font-size: 0.9em;
            margin-right: 5px;
            color: #555;
            transition: all 0.2s;
        }}
        .filter-btn:hover {{ background-color: #d0d0d0; }}
        .filter-btn.active {{
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }}
        
        /* Table Styles */
        table {{
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
        }}
        th, td {{
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #e5e5e5;
            word-wrap: break-word;
            vertical-align: top;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: 600;
            color: #2c3e50;
        }}
        
        /* Striping */
        tbody tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        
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
        
        /* Modal Styles */
        .modal-overlay {{
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.6);
            z-index: 1000;
            justify-content: center;
            align-items: center;
        }}
        .modal-content {{
            background-color: white;
            padding: 25px;
            border-radius: 8px;
            width: 90%;
            max-width: 1000px;
            max-height: 90vh;
            overflow-y: auto;
            position: relative;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .close-modal {{
            position: absolute;
            top: 15px;
            right: 20px;
            font-size: 1.5em;
            cursor: pointer;
            color: #999;
            background: none;
            border: none;
        }}
        .close-modal:hover {{ color: #333; }}
        
        .view-log-btn {{
            background-color: #3498db;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.85em;
        }}
        .view-log-btn:hover {{ background-color: #2980b9; }}
        
        /* Hidden content for modal */
        .log-storage {{ display: none; }}
        
        /* Log Content Styling */
        pre {{
            white-space: pre-wrap;
            word-wrap: break-word;
            overflow-x: auto;
            max-width: 100%;
            border-radius: 6px;
            padding: 12px;
            background: #1e1e1e;
            color: #f8f8f2;
            margin: 5px 0 20px 0;
            font-size: 0.85em;
            font-family: 'Consolas', 'Monaco', monospace;
        }}
        
        .label {{
            font-weight: bold;
            color: #555;
            font-size: 0.85em;
            text-transform: uppercase;
            margin-bottom: 5px;
            display: inline-block;
        }}
        
        .copy-btn {{
            background-color: #e0e0e0;
            color: #333;
            border: 1px solid #ccc;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 0.75em;
            cursor: pointer;
            margin-left: 10px;
            vertical-align: middle;
            transition: all 0.2s;
        }}
        .copy-btn:hover {{ background-color: #d0d0d0; }}
        
        .error-inline {{
            color: #c0392b;
            font-size: 0.85em;
            margin-top: 6px;
            background-color: #fdeaea;
            padding: 4px 8px;
            border-radius: 4px;
            display: inline-block;
            border: 1px solid #fadbd8;
        }}
        
        .error-detail-box {{
            background-color: #fdeaea;
            color: #c0392b;
            padding: 10px;
            border-radius: 4px;
            border: 1px solid #fadbd8;
            margin-top: 10px;
        }}
        
        /* Column Widths */
        .col-id {{ width: 60px; }}
        .col-name {{ width: 35%; }}
        .col-exp {{ width: 15%; }}
        .col-status {{ width: 20%; }}
        .col-actions {{ width: 100px; text-align: center; }}
        
        /* Visibility Classes */
        .hidden-row {{ display: none; }}
        
    </style>
    <script>
    function copyToClipboard(id) {{
        const el = document.getElementById(id);
        if (!el) return;
        const text = el.innerText;
        navigator.clipboard.writeText(text).then(function() {{
            // alert('Copied!');
        }}, function(err) {{
            console.error('Could not copy text: ', err);
        }});
    }}
    
    // Modal Logic
    function openModal(id) {{
        const content = document.getElementById('log-' + id).innerHTML;
        const modalBody = document.getElementById('modal-body-content');
        modalBody.innerHTML = content;
        
        // Update IDs in the modal to ensure unique IDs for copy buttons work? 
        // Actually copyToClipboard uses the ID passed to it.
        // We need to ensure the copied IDs inside the modal are valid. 
        // Since we copy HTML, IDs are duplicated. 
        // Fix: Update IDs in the cloned content or just rely on text mapping.
        // EASIER: The copyToClipboard implementation inside the stored HTML uses unique IDs (req-1, res-1).
        // Since the original hidden div is NOT visible, duplicate IDs strictly speaking exist but 
        // `document.getElementById` returns the first one (hidden). 
        // We must ensure the Modal uses NEW IDs or we search relative to the button.
        
        // Better Approach for Copy in Modal:
        // rewrite the onclicks or find siblings.
        // Let's rely on a helper that finds the PRE relative to the button.
        
        document.getElementById('log-modal').style.display = 'flex';
        document.body.style.overflow = 'hidden'; // prevent scrolling background
    }}
    
    function copySiblingPre(btn) {{
        // Assumes Structure: <div>... <button>...</div> <pre>...</pre>
        // The PRE is the next element after the parent DIV of the button.
        const parentDiv = btn.parentElement;
        const pre = parentDiv.nextElementSibling;
        if (pre && pre.tagName === 'PRE') {{
            navigator.clipboard.writeText(pre.innerText);
            const originalText = btn.innerText;
            btn.innerText = 'Copied!';
            setTimeout(() => btn.innerText = originalText, 1500);
        }}
    }}
    
    function closeModal() {{
        document.getElementById('log-modal').style.display = 'none';
        document.body.style.overflow = 'auto';
    }}
    
    // Filter Logic
    function filterStatus(status, btn) {{
        // Reset buttons
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const rows = document.querySelectorAll('tbody tr');
        rows.forEach(row => {{
            if (status === 'all') {{
                row.classList.remove('hidden-row');
            }} else {{
                if (row.classList.contains('status-' + status)) {{
                    row.classList.remove('hidden-row');
                }} else {{
                    row.classList.add('hidden-row');
                }}
            }}
        }});
    }}
    
    // Close on overlay click
    window.onclick = function(event) {{
        const modal = document.getElementById('log-modal');
        if (event.target == modal) {{
            closeModal();
        }}
    }}
    </script>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>NACM Test Report</h1>
                <div class="meta">Generated: {timestamp}</div>
            </div>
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
            <div class="context-item">
                <span class="context-label">User:</span> {user}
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
        
        <div class="controls">
            <div class="filters">
                <button class="filter-btn active" onclick="filterStatus('all', this)">Show All</button>
                <button class="filter-btn" onclick="filterStatus('granted', this)">Granted</button>
                <button class="filter-btn" onclick="filterStatus('denied', this)">Denied</button>
                <button class="filter-btn" onclick="filterStatus('failed', this)">Failed</button>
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
                    <th class="col-actions">Logs</th>
                </tr>
            </thead>
            <tbody>
"""
    
    for i, res in enumerate(results, 1):
        try:
            name = _safe_escape(res.get("name"), "Unknown")
            result_status = str(res.get("result") or "UNKNOWN")
            expected = _safe_escape(res.get("expected_result"), "N/A")
            
            # CSS Classes & Text
            if result_status == "access-granted":
                badge_class = "badge-granted"
                row_class = "status-granted"
                status_text = "GRANTED"
            elif result_status == "access-denied":
                badge_class = "badge-denied"
                row_class = "status-denied"
                status_text = "DENIED"
            else:
                badge_class = "badge-failed"
                row_class = "status-failed"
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
                if error_msg:
                    first_line = error_msg.split('\\n')[0]
                    if len(first_line) > 60:
                        first_line = first_line[:57] + "..."
                    error_short = first_line
            
            # We use a RELATIVE strategy for copy buttons in the modal to avoid ID duplications issues
            # The hidden div content will be cloned into the modal.
            
            html_content += f"""
                    <tr class="{row_class}">
                        <td>{i}</td>
                        <td>{name}</td>
                        <td><code>{expected}</code></td>
                        <td>
                            <span class="badge {badge_class}">{status_text}</span>
                            {f'<div class="error-inline">Error: {error_short}</div>' if (status_text == "FAILED" and error_short) else ''}
                        </td>
                        <td class="col-actions">
                            <button class="view-log-btn" onclick="openModal({i})">View Logs</button>
                            
                            <!-- Hidden Log Content for Modal -->
                            <div id="log-{i}" class="log-storage">
                                <h3 style="margin-top:0;">{name}</h3>
                                <div style="margin-bottom: 20px;">
                                    <span class="badge {badge_class}">{status_text}</span>
                                </div>
                                
                                <div>
                                    <span class="label">RPC Request</span>
                                    <button class="copy-btn" onclick="copySiblingPre(this)">Copy</button>
                                </div>
                                <pre>{req_payload}</pre>
                                
                                <div>
                                    <span class="label">RPC Reply</span>
                                    <button class="copy-btn" onclick="copySiblingPre(this)">Copy</button>
                                </div>
                                <pre>{reply_payload}</pre>
                                
                                {f'<div class="error-detail-box"><strong>Error Details:</strong><br>{error_msg}</div>' if error_msg else ''}
                            </div>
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
    
    <!-- Shared Modal -->
    <div id="log-modal" class="modal-overlay">
        <div class="modal-content">
            <button class="close-modal" onclick="closeModal()">&times;</button>
            <div id="modal-body-content">
                <!-- Content injected via JS -->
            </div>
        </div>
    </div>
    
</body>
</html>
"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return os.path.abspath(output_file)
