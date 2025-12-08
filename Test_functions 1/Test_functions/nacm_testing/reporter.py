"""
Report Generation Module
Handles test report summary generation for console output.
"""

from typing import List, Dict, Any, Optional

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False

class Colors:
    """Helper for color formatting."""
    GREEN = Fore.GREEN if HAS_COLOR else ""
    RED = Fore.RED if HAS_COLOR else ""
    YELLOW = Fore.YELLOW if HAS_COLOR else ""
    RESET = Style.RESET_ALL if HAS_COLOR else ""
    BOLD = Style.BRIGHT if HAS_COLOR else ""

class TestReporter:
    """
    Generates text summaries for console output.
    """

    def format_single_result(self, result: Dict[str, Any]) -> str:
        """
        Format a single test result for display.
        
        Args:
            result: Test result dictionary
            
        Returns:
            Formatted string
        """
        status = result.get("result", "UNKNOWN").upper()
        
        # Determine color
        if status == "ACCESS-GRANTED":
            color = Colors.GREEN
            status_display = "GRANTED"
        elif status == "ACCESS-DENIED":
            color = Colors.RED
            status_display = "DENIED"
        elif status == "FAILED":
            color = Colors.YELLOW
            status_display = "FAILED"
        else:
            color = Colors.RESET
            status_display = status

        lines = []
        lines.append("-" * 40)
        lines.append(f"RPC Name   : {result.get('name', 'Unknown')}")
        # Assuming 'username' might be available in result or passed globally, 
        # but 'result' dict usually only has test data. 
        # If not present, we skip or print 'N/A'.
        # Phase-1 requirement: "User : oper" in example. 
        # We'll just print status for now if user isn't in result dict.
        lines.append(f"Status     : {color}{status_display}{Colors.RESET}")
        lines.append("-" * 40)
        lines.append("")
        lines.append("RPC Request:")
        lines.append("-" * 40)
        lines.append(str(result.get('raw_rpc_sent') or result.get('rpc_payload') or ""))
        lines.append("")
        lines.append("RPC Reply:")
        lines.append("-" * 40)
        lines.append(str(result.get('rpc_reply') or ""))
        lines.append("-" * 40)
        
        return "\n".join(lines)
    
    def format_summary(self, test_results: List[Dict[str, Any]]) -> str:
        """
        Format test results as a text summary.
        
        Args:
            test_results: List of test result dictionaries
            
        Returns:
            Formatted text summary string
        """
        total_tests = len(test_results)
        access_granted = sum(1 for r in test_results if r.get("result") == "access-granted")
        access_denied = sum(1 for r in test_results if r.get("result") == "access-denied")
        failed_tests = sum(1 for r in test_results if r.get("result") == "failed")
        
        summary = []
        summary.append("-" * 40)
        summary.append(f"{Colors.BOLD}             Test Summary{Colors.RESET}")
        summary.append("-" * 40)
        summary.append(f"Total Tests    : {total_tests}")
        summary.append(f"Granted        : {Colors.GREEN}{access_granted}{Colors.RESET}")
        summary.append(f"Denied         : {Colors.RED}{access_denied}{Colors.RESET}")
        summary.append(f"Failed         : {Colors.YELLOW}{failed_tests}{Colors.RESET}")
        summary.append("-" * 40)
        
        # Add brief details for failed tests
        if failed_tests > 0:
            summary.append(f"\n{Colors.YELLOW}FAILED TESTS:{Colors.RESET}")
            for result in test_results:
                if result.get("result") == "failed":
                    name = result.get("name", "Unknown")
                    error = result.get("error_info", {}).get("error_message", "Unknown error")
                    summary.append(f"  - {name}: {error}")
            summary.append("-" * 40)
            
        return "\n".join(summary)

    def print_html_path(self, path: str):
        """
        Print the location of the generated HTML report.
        """
        print(f"\n{Colors.GREEN}HTML report generated at: {path}{Colors.RESET}")
