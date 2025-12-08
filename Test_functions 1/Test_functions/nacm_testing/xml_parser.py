"""
XML Test Case Parser
Reads test cases from XML files and converts them to test case dictionaries.
"""

import logging
import os
from typing import List, Dict, Any, Optional
from xml.etree import ElementTree as ET


class XMLTestParser:
    """
    Parses test cases from XML files.
    """
    
    def __init__(self):
        """Initialize XML parser."""
        self.logger = logging.getLogger(__name__)
    
    def parse_xml_file(self, xml_file_path: str) -> List[Dict[str, Any]]:
        """
        Parse test cases from an XML file.
        
        Args:
            xml_file_path: Path to XML file containing test cases
            
        Returns:
            List of test case dictionaries
        """
        if not os.path.exists(xml_file_path):
            self.logger.error(f"XML file not found: {xml_file_path}")
            return []
        
        try:
            tree = ET.parse(xml_file_path)
            root = tree.getroot()
            
            self.logger.debug(f"Parsing XML file: {xml_file_path}, root element: {root.tag}")
            
            # Handle different root element names
            if root.tag in ['tests', 'testcases', 'nacm-tests']:
                test_cases = self._parse_test_cases(root)
            else:
                # Assume root is a single test case container
                test_cases = self._parse_test_cases(root)
            
            if not test_cases:
                self.logger.warning(f"No test cases found in XML file: {xml_file_path}")
            else:
                self.logger.info(f"Successfully parsed {len(test_cases)} test case(s) from XML file")
            
            return test_cases
                
        except ET.ParseError as e:
            self.logger.error(f"XML parse error in file '{xml_file_path}': {str(e)}")
            self.logger.error("Please check XML syntax and ensure file is well-formed")
            self.logger.error("Common issues:")
            self.logger.error("  - Nested comments (XML does not support nested <!-- -->)")
            self.logger.error("  - Unclosed tags")
            self.logger.error("  - Invalid characters")
            return []
        except Exception as e:
            self.logger.error(f"Unexpected error reading XML file '{xml_file_path}': {str(e)}")
            import traceback
            self.logger.debug(traceback.format_exc())
            return []
    
    def _parse_test_cases(self, root: ET.Element) -> List[Dict[str, Any]]:
        """
        Parse test cases from XML root element.
        
        Args:
            root: XML root element
            
        Returns:
            List of test case dictionaries
        """
        test_cases = []
        
        # Find all test case elements
        # Support multiple tag names: test, testcase, test-case
        test_elements = root.findall('.//test') + root.findall('.//testcase') + root.findall('.//test-case')
        
        if not test_elements and root.tag in ['test', 'testcase', 'test-case']:
            # Root itself is a test case
            test_elements = [root]
        
        for idx, test_elem in enumerate(test_elements, 1):
            try:
                test_case = self._parse_single_test(test_elem, idx)
                if test_case:
                    test_cases.append(test_case)
                    self.logger.debug(f"Successfully parsed test case {idx}: {test_case.get('name', 'Unnamed')}")
                else:
                    self.logger.warning(f"Test case {idx} returned None (likely missing required fields)")
            except Exception as e:
                self.logger.error(f"Error parsing test case {idx}: {str(e)}")
                import traceback
                self.logger.debug(traceback.format_exc())
                continue
        
        self.logger.info(f"Parsed {len(test_cases)} test case(s) from XML")
        return test_cases
    
    def _parse_single_test(self, test_elem: ET.Element, index: int) -> Optional[Dict[str, Any]]:
        """
        Parse a single test case element.
        
        Args:
            test_elem: XML element representing a test case
            index: Test case index (for default naming)
            
        Returns:
            Test case dictionary or None if parsing fails
        """
        # Extract name
        name_elem = test_elem.find('name')
        name = name_elem.text.strip() if name_elem is not None and name_elem.text else f"Test {index}"
        
        # Extract description
        desc_elem = test_elem.find('description')
        description = desc_elem.text.strip() if desc_elem is not None and desc_elem.text else ""
        
        # Extract expected result (optional - can be None) - do this early so it's available for raw-rpc
        expected_elem = test_elem.find('expected-result')
        if expected_elem is None:
            expected_elem = test_elem.find('expectedResult')
        expected_result = expected_elem.text.strip() if expected_elem is not None and expected_elem.text else None
        
        # Check for raw RPC XML first (takes precedence)
        raw_rpc_elem = test_elem.find('raw-rpc')
        if raw_rpc_elem is None:
            raw_rpc_elem = test_elem.find('rpc-xml')
        if raw_rpc_elem is None:
            raw_rpc_elem = test_elem.find('rawRpc')
        
        if raw_rpc_elem is not None:
            # Extract raw RPC XML (complete RPC with wrapper)
            # ElementTree preserves CDATA content in .text attribute
            raw_rpc_xml = raw_rpc_elem.text.strip() if raw_rpc_elem.text else ""
            
            # If no text content, try to get inner XML elements
            if not raw_rpc_xml:
                # Get all child elements as XML string
                inner_elements = ''.join(ET.tostring(child, encoding='unicode') for child in raw_rpc_elem)
                if inner_elements:
                    raw_rpc_xml = inner_elements
                else:
                    # Last resort: get the entire element as XML
                    raw_rpc_xml = ET.tostring(raw_rpc_elem, encoding='unicode', method='xml')
            
            # Log extracted RPC for debugging
            self.logger.debug(f"Extracted raw RPC XML (length: {len(raw_rpc_xml)} chars)")
            
            return {
                "name": name,
                "description": description,
                "rpc_type": "raw-rpc",  # Special type for raw RPC
                "rpc_payload": raw_rpc_xml,
                "expected_result": expected_result
            }
        
        # Extract RPC type (for structured RPCs)
        rpc_type_elem = test_elem.find('rpc-type')
        if rpc_type_elem is None:
            rpc_type_elem = test_elem.find('rpcType')  # Alternative naming
        rpc_type = rpc_type_elem.text.strip() if rpc_type_elem is not None and rpc_type_elem.text else ""
        
        if not rpc_type:
            self.logger.warning(f"Test '{name}' missing rpc-type, skipping")
            return None
        
        # Extract RPC payload
        rpc_payload = self._extract_rpc_payload(test_elem, rpc_type)
        
        # Build test case dictionary
        test_case = {
            "name": name,
            "description": description,
            "rpc_type": rpc_type,
            "rpc_payload": rpc_payload,
            "expected_result": expected_result
        }
        
        return test_case
    
    def _extract_rpc_payload(self, test_elem: ET.Element, rpc_type: str) -> Any:
        """
        Extract RPC payload from test element.
        
        Args:
            test_elem: Test case XML element
            rpc_type: Type of RPC operation
            
        Returns:
            RPC payload (string or dict)
        """
        rpc_type_lower = rpc_type.lower()
        
        # Look for rpc-payload or rpcPayload element
        rpc_payload_elem = test_elem.find('rpc-payload')
        if rpc_payload_elem is None:
            rpc_payload_elem = test_elem.find('rpcPayload')
        if rpc_payload_elem is None:
            rpc_payload_elem = test_elem.find('rpc')
        
        if rpc_payload_elem is not None:
            # Get XML content as string
            payload_xml = ET.tostring(rpc_payload_elem, encoding='unicode')
            # Remove the wrapper element if it exists
            if rpc_payload_elem.tag in ['rpc-payload', 'rpcPayload', 'rpc']:
                # Get inner content
                inner_content = ''.join(ET.tostring(child, encoding='unicode') for child in rpc_payload_elem)
                if inner_content:
                    return inner_content
                else:
                    return payload_xml
            return payload_xml
        
        # For structured RPCs, look for specific parameter elements
        if rpc_type_lower in ['get-config', 'getconfig']:
            return self._extract_get_config_params(test_elem)
        elif rpc_type_lower == 'get':
            return self._extract_get_params(test_elem)
        elif rpc_type_lower in ['edit-config', 'editconfig']:
            return self._extract_edit_config_params(test_elem)
        elif rpc_type_lower in ['copy-config', 'copyconfig']:
            return self._extract_copy_config_params(test_elem)
        elif rpc_type_lower in ['delete-config', 'deleteconfig']:
            return self._extract_delete_config_params(test_elem)
        else:
            # Default: return empty string
            return ""
    
    def _extract_get_config_params(self, test_elem: ET.Element) -> Dict[str, Any]:
        """Extract parameters for get-config operation."""
        params = {}
        
        source_elem = test_elem.find('source')
        params['source'] = source_elem.text.strip() if source_elem is not None and source_elem.text else "running"
        
        filter_elem = test_elem.find('filter')
        if filter_elem is not None:
            # Preserve filter with all attributes (like type="subtree" or type="xpath")
            params['filter_xml'] = ET.tostring(filter_elem, encoding='unicode')
        else:
            filter_elem = test_elem.find('filter-xml')
            if filter_elem is not None:
                params['filter_xml'] = filter_elem.text.strip() if filter_elem.text else ""
        
        return params
    
    def _extract_get_params(self, test_elem: ET.Element) -> Dict[str, Any]:
        """Extract parameters for get operation."""
        params = {}
        
        filter_elem = test_elem.find('filter')
        if filter_elem is not None:
            # Preserve filter with all attributes (like type="subtree")
            params['filter_xml'] = ET.tostring(filter_elem, encoding='unicode')
        else:
            filter_elem = test_elem.find('filter-xml')
            if filter_elem is not None:
                params['filter_xml'] = filter_elem.text.strip() if filter_elem.text else ""
        
        return params
    
    def _extract_edit_config_params(self, test_elem: ET.Element) -> Dict[str, Any]:
        """Extract parameters for edit-config operation."""
        params = {}
        
        # Extract target
        target_elem = test_elem.find('target')
        if target_elem is not None and target_elem.text:
            params['target'] = target_elem.text.strip()
        
        # Extract config XML
        config_elem = test_elem.find('config')
        if config_elem is not None:
            params['config_xml'] = ET.tostring(config_elem, encoding='unicode')
        else:
            config_elem = test_elem.find('config-xml')
            if config_elem is not None:
                params['config_xml'] = config_elem.text.strip() if config_elem.text else ""
        
        # If no config found but we have rpc-payload, use that
        if 'config_xml' not in params:
            rpc_payload_elem = test_elem.find('rpc-payload')
            if rpc_payload_elem is not None:
                config_elem = rpc_payload_elem.find('config')
                if config_elem is not None:
                    params['config_xml'] = ET.tostring(config_elem, encoding='unicode')
        
        # Return string if only config_xml, dict if target is also present
        if 'target' not in params and 'config_xml' in params:
            return params['config_xml']  # Return as string for backward compatibility
        elif 'config_xml' not in params:
            return ""  # Return empty string if no config
        else:
            return params  # Return dict with both target and config_xml
    
    def _extract_copy_config_params(self, test_elem: ET.Element) -> Dict[str, Any]:
        """Extract parameters for copy-config operation."""
        params = {}
        
        source_elem = test_elem.find('source')
        if source_elem is not None and source_elem.text:
            params['source'] = source_elem.text.strip()
        
        target_elem = test_elem.find('target')
        if target_elem is not None and target_elem.text:
            params['target'] = target_elem.text.strip()
        
        return params
    
    def _extract_delete_config_params(self, test_elem: ET.Element) -> Dict[str, Any]:
        """Extract parameters for delete-config operation."""
        params = {}
        
        target_elem = test_elem.find('target')
        if target_elem is not None and target_elem.text:
            params['target'] = target_elem.text.strip()
        
        return params

