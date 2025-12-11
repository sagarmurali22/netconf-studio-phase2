"""
Test Runner Module
Executes test cases and evaluates results.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from .client import NETCONFClient


class TestRunner:
    """
    Executes NACM test cases and evaluates results.
    """
    
    def __init__(self, client: NETCONFClient):
        """
        Initialize test runner.
        
        Args:
            client: NETCONF client instance
        """
        self.client = client
        self.logger = logging.getLogger(__name__)
    
    def _execute_rpc(self, rpc_type: str, rpc_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute NETCONF RPC based on type.
        
        Args:
            rpc_type: Type of RPC (get, get-config, edit-config, etc.)
            rpc_params: Parameters for the RPC
            
        Returns:
            RPC execution result
        """
        rpc_type_lower = rpc_type.lower()
        
        if rpc_type_lower == "get":
            filter_xml = rpc_params.get("filter_xml")
            return self.client.get(filter_xml=filter_xml)
        
        elif rpc_type_lower == "get-config":
            source = rpc_params.get("source", "running")
            filter_xml = rpc_params.get("filter_xml")
            return self.client.get_config(source=source, filter_xml=filter_xml)
        
        elif rpc_type_lower == "edit-config":
            target = rpc_params.get("target", "running")
            config_xml = rpc_params.get("config_xml")
            # If config_xml is not in params, check if rpc_params itself is a string
            if not config_xml:
                if isinstance(rpc_params, str):
                    config_xml = rpc_params
                elif isinstance(rpc_params, dict) and len(rpc_params) == 0:
                    config_xml = None
            return self.client.edit_config(target=target, config_xml=config_xml)
        
        elif rpc_type_lower == "copy-config":
            target = rpc_params.get("target")
            source = rpc_params.get("source")
            if not target or not source:
                return {"success": False, "error": "target and source required for copy-config"}
            return self.client.copy_config(target=target, source=source)
        
        elif rpc_type_lower == "delete-config":
            target = rpc_params.get("target")
            if not target:
                return {"success": False, "error": "target required for delete-config"}
            return self.client.delete_config(target=target)
        
        elif rpc_type_lower == "close-session":
            return {"success": self.client.close_session(), "rpc_reply": "Session closed"}
        
        elif rpc_type_lower == "raw-rpc":
            # Handle raw RPC XML (complete RPC with wrapper)
            raw_rpc_xml = rpc_params.get("rpc_xml") or rpc_params.get("raw_rpc")
            if not raw_rpc_xml:
                # If rpc_params is a string, use it directly
                if isinstance(rpc_params, str):
                    raw_rpc_xml = rpc_params
                else:
                    return {"success": False, "error": "raw-rpc requires rpc_xml parameter"}
            return self.client.send_raw_rpc(raw_rpc_xml)
        
        else:
            return {"success": False, "error": f"Unknown RPC type: {rpc_type}"}
    
    def _determine_status(self, rpc_result: Dict[str, Any]) -> str:
        """
        Determine test status based on RPC result.
        
        Args:
            rpc_result: RPC execution result dictionary
            
        Returns:
            Status string: "access-granted", "access-denied", or "failed"
        """
        error_info = rpc_result.get("error_info", {})
        
        # If no error, it's access-granted (implied by Phase-1 reqs for successful RPC)
        if not error_info.get("has_error", False):
            return "access-granted"
        
        # Check for access-denied error tag
        error_tag = error_info.get("error_tag", "")
        # Using strict NETCONF error-tag check as per cleanup request
        if error_tag == "access-denied":
            return "access-denied"
            
        # Any other error is a failure of the test interaction itself
        return "failed"
    
    def _evaluate_result(self, expected_result: Optional[str], rpc_result: Dict[str, Any]) -> tuple:
        """
        Evaluate if test result matches expected result.
        
        Args:
            expected_result: Expected result string (e.g., "access-denied", "access-granted") or None
            rpc_result: RPC execution result dictionary
            
        Returns:
            Tuple of (status: str, actual_result: str)
            - status: "access-granted", "access-denied", "failed", or None (if no expected result)
            - actual_result: Description of the actual result
        """
        error_info = rpc_result.get("error_info", {})
        
        # Determine status
        status = self._determine_status(rpc_result)
        
        # Determine actual result description
        if error_info.get("has_error"):
            error_tag = error_info.get("error_tag", "")
            error_app_tag = error_info.get("error_app_tag", "")
            error_message = error_info.get("error_message", "")
            
            if error_tag:
                actual_result = error_tag
                if error_app_tag:
                    actual_result += f" ({error_app_tag})"
            elif error_message:
                actual_result = error_message
            else:
                actual_result = "rpc-error"
        else:
            actual_result = "ok"
        
        # If no expected result provided, return status without evaluation
        if expected_result is None or expected_result.strip() == "":
            return None, actual_result
        
        # Compare expected vs actual status
        expected_lower = expected_result.lower().strip()
        
        # Map various expected result formats to status
        expected_status = None
        if expected_lower in ["access-granted", "ok", "success", "granted"]:
            expected_status = "access-granted"
        elif expected_lower in ["access-denied", "denied", "unauthorized", "forbidden"]:
            expected_status = "access-denied"
        elif expected_lower in ["failed", "error", "fail"]:
            expected_status = "failed"
        else:
            # Try to match directly
            if expected_lower == status.lower():
                expected_status = status
            else:
                # Default: treat as access-granted if it's a positive term
                expected_status = "access-granted"
        
        # Return the determined status (not a boolean comparison)
        # The status itself indicates the result
        return status, actual_result
    
    def run_test(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run a single test case.
        
        Args:
            test_case: Test case dictionary with:
                - name: Test name
                - description: Test description
                - rpc_type: Type of RPC
                - rpc_payload: RPC payload (can be XML string or dict with params)
                - expected_result: Expected result (e.g., "access-denied", "ok")
        
        Returns:
            Test result dictionary
        """
        test_name = test_case.get("name", "Unnamed Test")
        self.logger.info(f"Running test: {test_name}")
        
        # Extract test parameters
        rpc_type = test_case.get("rpc_type", "")
        rpc_payload = test_case.get("rpc_payload", "")
        expected_result = test_case.get("expected_result", "")
        
        # Parse RPC payload
        # If rpc_payload is a string, try to extract parameters
        # If it's a dict, use it directly
        if isinstance(rpc_payload, dict):
            rpc_params = rpc_payload
        else:
            # For string payloads, create appropriate params based on RPC type
            rpc_params = {}
            if rpc_payload:
                rpc_type_lower = rpc_type.lower()
                if rpc_type_lower == "raw-rpc":
                    # For raw RPC, store the complete XML
                    rpc_params["rpc_xml"] = rpc_payload
                elif rpc_type_lower in ['edit-config', 'editconfig']:
                    rpc_params["config_xml"] = rpc_payload
                elif rpc_type_lower in ['get', 'get-config', 'getconfig']:
                    rpc_params["filter_xml"] = rpc_payload
                else:
                    # Store as config_xml for other types
                    rpc_params["config_xml"] = rpc_payload
        
        # Execute RPC
        rpc_result = self._execute_rpc(rpc_type, rpc_params)
        
        # Store the actual RPC sent for reporting (if available)
        if "raw_rpc_sent" not in rpc_result and rpc_type.lower() == "raw-rpc":
            # For raw-rpc, we can show what was actually sent
            if isinstance(rpc_payload, str):
                rpc_result["raw_rpc_sent"] = rpc_payload
        
        # Evaluate result and determine status
        status, actual_result = self._evaluate_result(expected_result, rpc_result)
        
        # If no expected result, use the determined status
        if status is None:
            status = self._determine_status(rpc_result)
        
        # Build test result
        test_result = {
            "name": test_name,
            "description": test_case.get("description", ""),
            "rpc_type": rpc_type,
            "rpc_payload": rpc_payload if isinstance(rpc_payload, str) else str(rpc_payload),
            "expected_result": expected_result if expected_result else "Not specified",
            "actual_result": actual_result,
            "rpc_reply": rpc_result.get("rpc_reply", ""),
            "raw_rpc_sent": rpc_payload if isinstance(rpc_payload, str) and rpc_payload else rpc_result.get("raw_rpc_sent", ""),
            "error_info": rpc_result.get("error_info", {}),
            "result": status,  # Use status: "access-granted", "access-denied", or "failed"
            "rpc_success": rpc_result.get("success", False)
        }
        
        self.logger.info(f"Test '{test_name}' result: {status}")
        
        return test_result
    
    def _is_session_terminating_rpc(self, rpc_type: str, rpc_payload: Any) -> bool:
        """
        Check if an RPC will terminate the NETCONF session.
        
        Args:
            rpc_type: RPC type string
            rpc_payload: RPC payload (can be string or dict)
            
        Returns:
            True if RPC terminates session (close-session or kill-session)
        """
        rpc_type_lower = rpc_type.lower()
        
        # Check explicit RPC type
        if rpc_type_lower in ["close-session", "kill-session"]:
            return True
        
        # Check raw RPC XML for close-session or kill-session
        if isinstance(rpc_payload, str):
            payload_lower = rpc_payload.lower()
            if "<close-session" in payload_lower or "<kill-session" in payload_lower:
                return True
        
        # Check if rpc_payload is a dict with raw-rpc
        if isinstance(rpc_payload, dict):
            raw_rpc = rpc_payload.get("rpc_xml") or rpc_payload.get("raw_rpc", "")
            if isinstance(raw_rpc, str):
                raw_rpc_lower = raw_rpc.lower()
                if "<close-session" in raw_rpc_lower or "<kill-session" in raw_rpc_lower:
                    return True
        
        return False
    
    def run_tests(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Run multiple test cases.
        
        Args:
            test_cases: List of test case dictionaries
        
        Returns:
            List of test result dictionaries
        """
        results = []
        
        self.logger.info(f"Starting test execution: {len(test_cases)} test(s)")
        
        for idx, test_case in enumerate(test_cases, 1):
            self.logger.info(f"Executing test {idx}/{len(test_cases)}")
            try:
                result = self.run_test(test_case)
                results.append(result)
                
                # Check if this RPC terminates the session
                # Check both the original test case and the actual RPC sent
                rpc_type = test_case.get("rpc_type", "")
                rpc_payload = test_case.get("rpc_payload", "")
                
                # Also check the actual RPC sent (for raw-rpc cases)
                actual_rpc_sent = result.get("raw_rpc_sent", "")
                if actual_rpc_sent:
                    rpc_payload = actual_rpc_sent
                
                if self._is_session_terminating_rpc(rpc_type, rpc_payload):
                    self.logger.info("Session-terminating RPC detected (close-session or kill-session)")
                    self.logger.info("Reconnecting before next test case...")
                    
                    # Reconnect for next test case
                    if not self.client.connect():
                        self.logger.error("Failed to reconnect after session termination. Subsequent tests may fail.")
                    else:
                        self.logger.info("Successfully reconnected. Continuing with next test case.")
                
            except Exception as e:
                self.logger.error(f"Error executing test '{test_case.get('name', 'Unknown')}': {str(e)}")
                # Create error result
                error_result = {
                    "name": test_case.get("name", f"Test {idx}"),
                    "description": test_case.get("description", ""),
                    "rpc_type": test_case.get("rpc_type", ""),
                    "rpc_payload": str(test_case.get("rpc_payload", "")),
                    "expected_result": test_case.get("expected_result", ""),
                    "actual_result": "EXCEPTION",
                    "rpc_reply": "",
                    "error_info": {"has_error": True, "error_message": str(e)},
                    "result": "failed",
                    "rpc_success": False
                }
                results.append(error_result)
                
                # Check if we need to reconnect after exception
                rpc_type = test_case.get("rpc_type", "")
                rpc_payload = test_case.get("rpc_payload", "")
                if self._is_session_terminating_rpc(rpc_type, rpc_payload):
                    self.logger.info("Reconnecting after session-terminating RPC exception...")
                    self.client.connect()
        
        # Summary
        access_granted = sum(1 for r in results if r["result"] == "access-granted")
        access_denied = sum(1 for r in results if r["result"] == "access-denied")
        failed = sum(1 for r in results if r["result"] == "failed")
        self.logger.info(f"Test execution completed: {access_granted} access-granted, {access_denied} access-denied, {failed} failed")
        
        return results

