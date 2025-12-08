"""
NETCONF Client Module
Handles connection, session management, and all NETCONF operations.
"""

import logging
import xml.dom.minidom
from typing import Optional, Dict, Any
from xml.etree import ElementTree as ET
from ncclient import manager
from ncclient.transport.errors import SessionCloseError
from ncclient.operations import RPCError
from ncclient.xml_ import to_ele


class NETCONFClient:
    """
    NETCONF client for connecting to RAD device and executing NETCONF operations.
    """
    
    def __init__(self, host: str, port: int = 830, username: str = "", 
                 password: str = "", hostkey_verify: bool = False, 
                 device_params: Optional[Dict] = None):
        """
        Initialize NETCONF client.
        
        Args:
            host: Device hostname or IP address
            port: NETCONF port (default: 830)
            username: SSH username
            password: SSH password
            hostkey_verify: Whether to verify host key (default: False)
            device_params: Device-specific parameters for ncclient
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.hostkey_verify = hostkey_verify
        self.device_params = device_params or {"name": "default"}
        self.connection: Optional[manager.Manager] = None
        self.logger = logging.getLogger(__name__)
        
    def connect(self) -> bool:
        """
        Establish SSH + NETCONF session with the device.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.logger.info(f"Connecting to {self.host}:{self.port} as {self.username}")
            self.connection = manager.connect(
                host=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                hostkey_verify=self.hostkey_verify,
                device_params=self.device_params,
                look_for_keys=False,
                allow_agent=False,
                timeout=300  # 5 minutes timeout for RPC replies
            )
            self.logger.info("NETCONF session established successfully")
            self.logger.info("RPC timeout set to 300 seconds (5 minutes)")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect: {str(e)}")
            return False
    
    def close_session(self) -> bool:
        """
        Close the NETCONF session.
        
        Returns:
            True if closed successfully, False otherwise
        """
        if self.connection is None:
            self.logger.warning("No active connection to close")
            return False
        
        try:
            self.connection.close_session()
            self.logger.info("NETCONF session closed successfully")
            self.connection = None
            return True
        except (SessionCloseError, Exception) as e:
            self.logger.error(f"Error closing session: {str(e)}")
            self.connection = None
            return False
    
    def _check_connection(self) -> bool:
        """Check if connection is active."""
        if self.connection is None:
            self.logger.error("No active NETCONF connection")
            return False
        return True
    
    def _parse_rpc_error(self, rpc_reply: ET.Element) -> Dict[str, Any]:
        """
        Parse NETCONF RPC error from reply.
        
        Args:
            rpc_reply: XML element containing RPC reply
            
        Returns:
            Dictionary with error details
        """
        error_info = {
            "error_type": None,
            "error_tag": None,
            "error_app_tag": None,
            "error_message": None,
            "error_info": None,
            "has_error": False
        }
        
        # NETCONF namespace
        ns = {"nc": "urn:ietf:params:xml:ns:netconf:base:1.0"}
        
        # Check for rpc-error
        rpc_error = rpc_reply.find(".//nc:rpc-error", ns)
        if rpc_error is None:
            return error_info
        
        error_info["has_error"] = True
        
        # Extract error-tag
        error_tag_elem = rpc_error.find("nc:error-tag", ns)
        if error_tag_elem is not None:
            error_info["error_tag"] = error_tag_elem.text
        
        # Extract error-app-tag
        error_app_tag_elem = rpc_error.find("nc:error-app-tag", ns)
        if error_app_tag_elem is not None:
            error_info["error_app_tag"] = error_app_tag_elem.text
        
        # Extract error-message
        error_msg_elem = rpc_error.find("nc:error-message", ns)
        if error_msg_elem is not None:
            error_info["error_message"] = error_msg_elem.text
        
        # Extract error-info
        error_info_elem = rpc_error.find("nc:error-info", ns)
        if error_info_elem is not None:
            error_info["error_info"] = ET.tostring(error_info_elem, encoding='unicode')
        
        # Determine error type based on error-tag
        if error_info["error_tag"]:
            if "access-denied" in error_info["error_tag"].lower():
                error_info["error_type"] = "access-denied"
            elif "missing-element" in error_info["error_tag"].lower():
                error_info["error_type"] = "missing-element"
            elif "invalid-value" in error_info["error_tag"].lower():
                error_info["error_type"] = "invalid-value"
            else:
                error_info["error_type"] = error_info["error_tag"]
        
        return error_info
    
    def _format_xml(self, xml_string: str) -> str:
        """
        Pretty-print XML string.
        
        Args:
            xml_string: Raw XML string
            
        Returns:
            Formatted XML string
        """
        try:
            root = ET.fromstring(xml_string)
            # ET.indent() is available in Python 3.9+
            try:
                ET.indent(root, space="  ")
            except AttributeError:
                # Fallback for Python < 3.9 - use manual formatting
                dom = xml.dom.minidom.parseString(xml_string)
                return dom.toprettyxml(indent="  ")
            return ET.tostring(root, encoding='unicode')
        except Exception as e:
            self.logger.warning(f"Could not format XML: {str(e)}")
            return xml_string
    
    def get(self, filter_xml: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute NETCONF get operation.
        
        Args:
            filter_xml: Optional filter XML string
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info("Executing get operation")
            if filter_xml:
                reply = self.connection.get(filter=filter_xml)
            else:
                reply = self.connection.get()
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Get operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Get operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in get operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in get operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def get_config(self, source: str = "running", filter_xml: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute NETCONF get-config operation.
        
        Args:
            source: Configuration source (running, candidate, startup)
            filter_xml: Optional filter XML string
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info(f"Executing get-config operation (source: {source})")
            if filter_xml:
                reply = self.connection.get_config(source=source, filter=filter_xml)
            else:
                reply = self.connection.get_config(source=source)
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Get-config operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Get-config operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in get-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in get-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def edit_config(self, target: str = "running", config_xml: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute NETCONF edit-config operation.
        
        Note: This is for testing purposes only. The config XML is sent to test
        NACM permissions but should not be applied to the device.
        
        Args:
            target: Configuration target (running, candidate)
            config_xml: Configuration XML string (for reference/testing only)
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info(f"Executing edit-config operation (target: {target})")
            if config_xml:
                reply = self.connection.edit_config(target=target, config=config_xml)
            else:
                # Empty config for testing
                reply = self.connection.edit_config(target=target, config="<config/>")
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Edit-config operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Edit-config operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in edit-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in edit-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def copy_config(self, target: str, source: str) -> Dict[str, Any]:
        """
        Execute NETCONF copy-config operation.
        
        Args:
            target: Target configuration datastore
            source: Source configuration datastore
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info(f"Executing copy-config operation (source: {source}, target: {target})")
            reply = self.connection.copy_config(target=target, source=source)
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Copy-config operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Copy-config operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in copy-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in copy-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def delete_config(self, target: str) -> Dict[str, Any]:
        """
        Execute NETCONF delete-config operation.
        
        Args:
            target: Target configuration datastore to delete
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info(f"Executing delete-config operation (target: {target})")
            reply = self.connection.delete_config(target=target)
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Delete-config operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Delete-config operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in delete-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in delete-config operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def commit(self) -> Dict[str, Any]:
        """
        Execute NETCONF commit operation (if supported).
        
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info("Executing commit operation")
            reply = self.connection.commit()
            
            reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
            error_info = self._parse_rpc_error(reply.data_ele)
            
            result = {
                "success": not error_info["has_error"],
                "rpc_reply": self._format_xml(reply_xml),
                "raw_reply": reply_xml,
                "error_info": error_info
            }
            
            if error_info["has_error"]:
                self.logger.warning(f"Commit operation returned error: {error_info['error_tag']}")
            else:
                self.logger.info("Commit operation completed successfully")
            
            return result
            
        except RPCError as e:
            self.logger.error(f"RPC Error in commit operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True, "error_type": "rpc-error"}
            }
        except Exception as e:
            self.logger.error(f"Error in commit operation: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": None,
                "error_info": {"has_error": True}
            }
    
    def send_raw_rpc(self, rpc_xml: str) -> Dict[str, Any]:
        """
        Send a raw RPC XML string directly to the device.
        
        This method allows sending complete RPC XML (including <rpc> wrapper)
        exactly as provided. Useful for testing with RPCs captured from other tools.
        
        Args:
            rpc_xml: Complete RPC XML string (with or without <rpc> wrapper)
            
        Returns:
            Dictionary with operation result
        """
        if not self._check_connection():
            return {"success": False, "error": "No active connection"}
        
        try:
            self.logger.info("Executing raw RPC operation")
            self.logger.debug(f"Raw RPC XML input (first 500 chars): {rpc_xml[:500] if len(rpc_xml) > 500 else rpc_xml}")
            
            # Parse the XML to extract the operation element
            # If it's a complete <rpc> element, extract the inner content
            # If it's just the operation, use it directly
            try:
                # Remove XML declaration if present (ET.fromstring doesn't handle it well)
                rpc_xml_clean = rpc_xml.strip()
                if rpc_xml_clean.startswith('<?xml'):
                    # Find the first '>' after '<?xml'
                    decl_end = rpc_xml_clean.find('?>')
                    if decl_end != -1:
                        rpc_xml_clean = rpc_xml_clean[decl_end + 2:].strip()
                
                root = ET.fromstring(rpc_xml_clean)
                
                # Log what we're about to send
                self.logger.debug(f"Parsed RPC XML, root tag: {root.tag}")
                
                # If root is <rpc>, extract the inner operation
                if root.tag.endswith('}rpc') or root.tag == 'rpc':
                    # Find the first child (the actual operation)
                    if len(root) > 0:
                        operation = root[0]
                        self.logger.debug(f"Extracted operation: {operation.tag} from <rpc> wrapper")
                        
                        # Preserve namespaces - collect all namespace declarations from root and its children
                        # This ensures namespaces like xmlns:root, xmlns:configure, etc. are preserved
                        # ncclient will handle the wrapping, but we need to ensure namespaces are in the operation tree
                        # The namespaces should already be in the operation tree if they were in the original XML
                        
                    else:
                        return {
                            "success": False,
                            "error": "RPC element is empty",
                            "rpc_reply": None,
                            "error_info": {"has_error": True}
                        }
                else:
                    # Root is already the operation element
                    operation = root
                    self.logger.debug(f"Using root as operation: {operation.tag}")
                
                # Log the operation XML that will be sent (with all namespaces)
                operation_xml = ET.tostring(operation, encoding='unicode')
                self.logger.debug(f"Operation XML to send:\n{self._format_xml(operation_xml)}")
                self.logger.info(f"Sending RPC operation: {operation.tag}")
                
                # Convert to lxml element (ncclient expects lxml objects)
                # Note: to_ele() may reformat namespaces, but preserves structure
                operation_lxml = to_ele(operation_xml)
                
                # Log what ncclient will actually send (after its processing)
                # ncclient's dispatch will wrap this in <rpc> with a new message-id
                # The actual sent RPC will have ncclient's wrapper, not the original
                try:
                    from lxml import etree as lxml_etree
                    actual_sent_xml = lxml_etree.tostring(operation_lxml, encoding='unicode', pretty_print=True)
                    self.logger.debug(f"Operation as lxml element:\n{actual_sent_xml}")
                except:
                    pass
                
                # Send using dispatch (accepts element)
                # Note: dispatch() will wrap the operation in <rpc> with its own message-id
                # This is why the sent RPC differs from your original
                reply = self.connection.dispatch(operation_lxml)
                
            except ET.ParseError as e:
                # If XML parsing fails, try sending as-is (might be operation name string)
                self.logger.warning(f"Could not parse RPC XML: {str(e)}, attempting to send as operation name")
                reply = self.connection.rpc(rpc_xml)
                operation = None  # No operation element for this case
            
            # Extract reply XML - handle different reply types
            try:
                # Try to get the reply XML - different reply types have different attributes
                if hasattr(reply, 'data_ele') and reply.data_ele is not None:
                    # For GetReply and similar types
                    reply_xml = ET.tostring(reply.data_ele, encoding='unicode')
                    reply_root = reply.data_ele
                elif hasattr(reply, 'xml'):
                    # For generic RPCReply - get the raw XML
                    reply_xml = reply.xml
                    # Parse it to get the root element for error checking
                    try:
                        reply_root = ET.fromstring(reply_xml)
                    except:
                        reply_root = None
                elif hasattr(reply, '_raw'):
                    # Fallback to raw reply
                    reply_xml = reply._raw
                    try:
                        reply_root = ET.fromstring(reply_xml)
                    except:
                        reply_root = None
                else:
                    # Last resort: convert to string
                    reply_xml = str(reply)
                    reply_root = None
                    self.logger.warning("Could not extract reply XML, using string representation")
                
                # Parse error info if we have a root element
                if reply_root is not None:
                    error_info = self._parse_rpc_error(reply_root)
                else:
                    # Check if reply indicates success
                    if hasattr(reply, 'ok'):
                        error_info = {"has_error": not reply.ok}
                    else:
                        error_info = {"has_error": False}
                
                # Store the actual RPC that was sent (for debugging/reporting)
                # Note: This is the operation element, not the complete <rpc> wrapper
                # ncclient adds its own <rpc> wrapper with a new message-id when sending
                rpc_wrapper_note = "Note: ncclient wraps this in <rpc> with a new message-id when sending"
                if operation is not None:
                    actual_rpc_sent = ET.tostring(operation, encoding='unicode')
                else:
                    actual_rpc_sent = rpc_xml  # Use original if we couldn't parse it
                    rpc_wrapper_note = ""
                
                result = {
                    "success": not error_info["has_error"],
                    "rpc_reply": self._format_xml(reply_xml) if reply_xml else "",
                    "raw_reply": reply_xml,
                    "raw_rpc_sent": self._format_xml(actual_rpc_sent) if actual_rpc_sent else rpc_xml,
                    "rpc_sent_note": rpc_wrapper_note,
                    "error_info": error_info
                }
                
                if error_info["has_error"]:
                    self.logger.warning(f"Raw RPC operation returned error: {error_info.get('error_tag', 'unknown')}")
                else:
                    self.logger.info("Raw RPC operation completed successfully")
                
                self.logger.debug(f"Reply XML length: {len(reply_xml)} chars")
                
                return result
                
            except Exception as e:
                self.logger.error(f"Error extracting reply data: {str(e)}")
                import traceback
                self.logger.debug(f"Traceback: {traceback.format_exc()}")
                # Try to get any available information from the reply
                reply_str = str(reply) if reply else "No reply object"
                return {
                    "success": False,
                    "error": f"Error extracting reply: {str(e)}",
                    "rpc_reply": reply_str[:2000] if len(reply_str) > 2000 else reply_str,  # Show reply even if parsing failed
                    "raw_reply": reply_str,
                    "error_info": {"has_error": True, "error_message": str(e)}
                }
            
        except RPCError as e:
            self.logger.error(f"RPC Error in raw RPC operation: {str(e)}")
            # Try to extract error details from the exception
            error_reply = ""
            if hasattr(e, 'rpc_error') and e.rpc_error:
                try:
                    if hasattr(e.rpc_error, 'data_ele'):
                        error_reply = ET.tostring(e.rpc_error.data_ele, encoding='unicode')
                    elif hasattr(e.rpc_error, 'xml'):
                        # Check if it's an Element (lxml or standard ET)
                        if hasattr(e.rpc_error.xml, 'tag'):
                             try:
                                from lxml import etree as lxml_etree
                                error_reply = lxml_etree.tostring(e.rpc_error.xml, encoding='unicode')
                             except:
                                error_reply = ET.tostring(e.rpc_error.xml, encoding='unicode')
                        else:
                            error_reply = str(e.rpc_error.xml)
                    else:
                        error_reply = str(e.rpc_error)
                except:
                    error_reply = str(e)
            elif hasattr(e, 'xml'):
                 # Check if it's an Element
                if hasattr(e.xml, 'tag'):
                     try:
                        from lxml import etree as lxml_etree
                        error_reply = lxml_etree.tostring(e.xml, encoding='unicode')
                     except:
                        error_reply = ET.tostring(e.xml, encoding='unicode')
                else:
                    error_reply = str(e.xml)
            else:
                error_reply = str(e)
            
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": self._format_xml(error_reply) if error_reply else "",
                "raw_reply": error_reply,
                "error_info": {"has_error": True, "error_type": "rpc-error", "error_message": str(e)}
            }
        except Exception as e:
            self.logger.error(f"Error in raw RPC operation: {str(e)}")
            import traceback
            self.logger.debug(f"Traceback: {traceback.format_exc()}")
            return {
                "success": False,
                "error": str(e),
                "rpc_reply": "",  # Empty string instead of None
                "raw_reply": "",
                "error_info": {"has_error": True, "error_message": str(e)}
            }

