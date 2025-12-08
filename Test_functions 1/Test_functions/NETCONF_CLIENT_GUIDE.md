# NETCONF Client Testing Framework - Complete Guide

## Table of Contents
1. [Overview](#overview)
2. [Architecture](#architecture)
3. [NETCONF Client Implementation](#netconf-client-implementation)
4. [RPC Communication Flow](#rpc-communication-flow)
5. [Test Execution Process](#test-execution-process)
6. [Test Case Loading](#test-case-loading)
7. [Result Evaluation](#result-evaluation)
8. [Reporting](#reporting)
9. [Usage Examples](#usage-examples)

---

## Overview

This framework is a comprehensive NETCONF client testing tool designed to validate Network Configuration Access Control Model (NACM) implementations. It connects to NETCONF-enabled devices, executes RPC operations, and evaluates access control policies.

### Key Features
- **NETCONF Client**: Full-featured client using `ncclient` library
- **Multiple RPC Types**: Supports get, get-config, edit-config, copy-config, delete-config, and raw RPCs
- **XML Test Cases**: Load test cases from XML files or Python dictionaries
- **Automatic Evaluation**: Determines access-granted, access-denied, or failed status
- **Comprehensive Reporting**: Generates Markdown and HTML reports with detailed results

---

## Architecture

The framework consists of several key components:

```
main.py
├── NETCONFClient (nacm_testing/client.py)
│   └── Handles connection, session management, RPC execution
├── TestRunner (nacm_testing/test_runner.py)
│   └── Executes tests and evaluates results
├── XMLTestParser (nacm_testing/xml_parser.py)
│   └── Parses test cases from XML files
└── TestReporter (nacm_testing/reporter.py)
    └── Generates test reports
```

### Component Responsibilities

1. **main.py**: Entry point, argument parsing, orchestration
2. **NETCONFClient**: Low-level NETCONF communication
3. **TestRunner**: Test execution logic and result evaluation
4. **XMLTestParser**: Test case loading from XML
5. **TestReporter**: Report generation

---

## NETCONF Client Implementation

### Connection Establishment

The `NETCONFClient` class (`nacm_testing/client.py`) manages the NETCONF session:

```python
# Connection process
1. Initialize client with connection parameters:
   - host: Device IP/hostname
   - port: NETCONF port (default: 830)
   - username: SSH username
   - password: SSH password
   - hostkey_verify: Whether to verify SSH host key

2. Establish SSH + NETCONF session:
   - Uses ncclient.manager.connect()
   - Creates secure SSH tunnel
   - Initiates NETCONF session (hello exchange)
   - Sets timeout to 300 seconds (5 minutes)
```

**Key Connection Details:**
- Uses SSH as transport protocol (NETCONF over SSH)
- Disables SSH key lookup (`look_for_keys=False`)
- Disables SSH agent (`allow_agent=False`)
- Connection timeout: 300 seconds for RPC replies

### Session Management

The client maintains a persistent connection throughout test execution:
- Single session for all test cases (unless terminated)
- Automatic reconnection if session is closed by `close-session` or `kill-session` RPCs
- Graceful cleanup on exit

---

## RPC Communication Flow

### How RPCs are Sent

The framework supports multiple RPC types, each with specific handling:

#### 1. Standard RPC Operations

**Get Operation:**
```python
# Client method: get(filter_xml=None)
1. Check connection status
2. Call connection.get(filter=filter_xml)
3. Extract reply XML from reply.data_ele
4. Parse for errors
5. Return formatted result
```

**Get-Config Operation:**
```python
# Client method: get_config(source="running", filter_xml=None)
1. Check connection status
2. Call connection.get_config(source=source, filter=filter_xml)
3. Extract reply XML
4. Parse for errors
5. Return formatted result
```

**Edit-Config Operation:**
```python
# Client method: edit_config(target="running", config_xml=None)
1. Check connection status
2. Call connection.edit_config(target=target, config=config_xml)
3. Extract reply XML
4. Parse for errors
5. Return formatted result
```

**Copy-Config Operation:**
```python
# Client method: copy_config(target, source)
1. Check connection status
2. Call connection.copy_config(target=target, source=source)
3. Extract reply XML
4. Parse for errors
5. Return formatted result
```

**Delete-Config Operation:**
```python
# Client method: delete_config(target)
1. Check connection status
2. Call connection.delete_config(target=target)
3. Extract reply XML
4. Parse for errors
5. Return formatted result
```

#### 2. Raw RPC Operations

The `send_raw_rpc()` method handles complete RPC XML strings:

```python
# Process flow:
1. Parse input XML string
   - Remove XML declaration if present
   - Extract operation element from <rpc> wrapper (if present)
   - Preserve all namespace declarations

2. Convert to lxml element
   - ncclient requires lxml elements
   - Uses to_ele() for conversion

3. Send via dispatch()
   - ncclient.dispatch() wraps operation in <rpc> with new message-id
   - Sends over SSH connection
   - Waits for reply (up to 300 seconds)

4. Extract reply
   - Handles different reply types (GetReply, RPCReply, etc.)
   - Extracts XML from reply.data_ele or reply.xml
   - Parses for error information
```

**Important Note:** When sending raw RPCs, ncclient automatically:
- Wraps the operation in a new `<rpc>` element
- Generates a new `message-id` attribute
- The actual sent RPC may differ from the original XML

### How RPCs are Received

All RPC operations follow this reply handling pattern:

```python
1. Receive reply from device
   - ncclient handles transport layer
   - Receives XML over SSH connection

2. Extract reply XML
   - Get XML from reply.data_ele (for structured replies)
   - Or from reply.xml (for generic RPCReply)
   - Or from reply._raw (fallback)

3. Parse for errors
   - Check for <rpc-error> elements
   - Extract error-tag, error-app-tag, error-message
   - Determine error type (access-denied, missing-element, etc.)

4. Format response
   - Pretty-print XML for readability
   - Return structured dictionary with:
     - success: Boolean
     - rpc_reply: Formatted XML string
     - raw_reply: Raw XML string
     - error_info: Parsed error details
```

### Error Parsing

The framework parses NETCONF error responses according to RFC 6241:

```xml
<rpc-error>
  <error-type>protocol|application|transport</error-type>
  <error-tag>access-denied|operation-not-allowed|...</error-tag>
  <error-severity>error|warning</error-severity>
  <error-app-tag>optional-application-specific-tag</error-app-tag>
  <error-path>optional-xpath</error-path>
  <error-message>Human-readable error message</error-message>
  <error-info>Optional additional error information</error-info>
</rpc-error>
```

**Error Detection:**
- Checks for `rpc-error` elements in reply
- Extracts standard error fields
- Categorizes errors (access-denied, missing-element, invalid-value, etc.)

---

## Test Execution Process

### High-Level Flow

```
1. Load Test Cases
   ├── From XML file (test_cases.xml or yang_test_cases.xml)
   └── Or from Python TESTS list (fallback)

2. Initialize Test Runner
   └── Pass NETCONF client instance

3. Execute Each Test Case
   ├── Parse test case parameters
   ├── Execute RPC via client
   ├── Evaluate result
   └── Store test result

4. Generate Reports
   ├── Markdown report
   └── HTML report

5. Print Summary
   └── Statistics and exit code
```

### Test Runner Logic

The `TestRunner` class (`nacm_testing/test_runner.py`) orchestrates test execution:

#### 1. RPC Execution (`_execute_rpc`)

```python
# Maps RPC types to client methods:
- "get" → client.get(filter_xml=...)
- "get-config" → client.get_config(source=..., filter_xml=...)
- "edit-config" → client.edit_config(target=..., config_xml=...)
- "copy-config" → client.copy_config(target=..., source=...)
- "delete-config" → client.delete_config(target=...)
- "raw-rpc" → client.send_raw_rpc(rpc_xml=...)
```

#### 2. Status Determination (`_determine_status`)

Determines test status from RPC result:

```python
# Status values:
- "access-granted": No error in reply
- "access-denied": Error indicates access control denial
- "failed": Other errors (missing-element, invalid-value, etc.)

# Access-denied detection:
1. Check error-tag for "access-denied" or "operation-not-allowed"
2. Check error-app-tag for access control keywords
3. Check error-message for access control keywords
```

**Access-Denied Patterns:**
- `access-denied`, `access denied`, `accessdenied`
- `operation-not-allowed`, `operation not allowed`
- `permission-denied`, `permission denied`
- `unauthorized`, `forbidden`
- `nacm`, `not-authorized`, `not authorized`

#### 3. Result Evaluation (`_evaluate_result`)

Compares expected vs actual results:

```python
# Expected result mapping:
- "access-granted", "ok", "success", "granted" → access-granted
- "access-denied", "denied", "unauthorized", "forbidden" → access-denied
- "failed", "error", "fail" → failed

# If no expected result:
- Returns actual status without comparison
- Useful for exploratory testing
```

#### 4. Test Execution (`run_test`)

Executes a single test case:

```python
1. Extract test parameters:
   - name, description
   - rpc_type, rpc_payload
   - expected_result

2. Parse RPC payload:
   - If dict: use directly
   - If string: create params based on RPC type

3. Execute RPC:
   - Call _execute_rpc()
   - Get result dictionary

4. Evaluate result:
   - Call _evaluate_result()
   - Determine final status

5. Build test result:
   - Include all test metadata
   - Include RPC reply
   - Include error information
   - Include actual RPC sent (for raw-rpc)
```

#### 5. Batch Execution (`run_tests`)

Executes multiple test cases:

```python
1. Iterate through test cases
2. Execute each test:
   - Call run_test()
   - Handle exceptions
   - Store result

3. Check for session termination:
   - Detect close-session or kill-session RPCs
   - Reconnect if needed

4. Generate summary statistics
```

---

## Test Case Loading

### XML Test Cases

Test cases can be defined in XML files (`test_cases.xml` or `yang_test_cases.xml`):

```xml
<tests>
    <test>
        <name>Test Name</name>
        <description>Test description</description>
        <rpc-type>raw-rpc</rpc-type>
        <raw-rpc><![CDATA[
            <?xml version='1.0' encoding='UTF-8'?>
            <rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="0">
                <get>
                    <filter type="subtree">
                        <!-- Filter XML -->
                    </filter>
                </get>
            </rpc>
        ]]></raw-rpc>
        <expected-result>access-granted</expected-result>
    </test>
</tests>
```

**XML Parser Process:**

1. **Parse XML File** (`XMLTestParser.parse_xml_file`):
   - Loads XML file
   - Finds all `<test>` elements
   - Parses each test case

2. **Parse Single Test** (`_parse_single_test`):
   - Extracts: name, description, expected-result
   - Checks for `<raw-rpc>` element (takes precedence)
   - Or extracts RPC type and payload

3. **Extract RPC Payload** (`_extract_rpc_payload`):
   - For raw-rpc: Extract CDATA content
   - For structured RPCs: Extract parameters based on type
   - Returns string or dictionary

### Python Test Cases

Fallback to Python `TESTS` list in `nacm_testing/tests.py`:

```python
TESTS = [
    {
        "name": "Test Name",
        "description": "Test description",
        "rpc_type": "edit-config",
        "rpc_payload": "<config>...</config>",
        "expected_result": "access-denied"
    }
]
```

### Test Case Priority

1. XML file (if exists and `use_xml=True`)
2. Python TESTS list (fallback)

---

## Result Evaluation

### Result Status Values

Each test result has a `result` field with one of:

- **`access-granted`**: RPC succeeded, no errors
- **`access-denied`**: RPC failed due to access control
- **`failed`**: RPC failed for other reasons
- **`N/A`**: No expected result specified (exploratory)

### Evaluation Logic

```python
# Step 1: Determine actual status from RPC reply
status = _determine_status(rpc_result)

# Step 2: Compare with expected (if provided)
if expected_result:
    expected_status = map_expected_to_status(expected_result)
    # Status is the actual result, not a boolean comparison
    # Reports show both expected and actual
else:
    # No comparison, just show actual status
    status = "N/A"
```

### Test Result Structure

Each test result contains:

```python
{
    "name": "Test name",
    "description": "Test description",
    "rpc_type": "get|get-config|edit-config|...",
    "rpc_payload": "Original RPC payload from test case",
    "expected_result": "Expected result string",
    "actual_result": "Actual result description",
    "rpc_reply": "Formatted XML reply",
    "raw_rpc_sent": "Actual RPC sent to device (for raw-rpc)",
    "error_info": {
        "has_error": bool,
        "error_tag": "error-tag value",
        "error_app_tag": "error-app-tag value",
        "error_message": "error-message text",
        "error_type": "categorized error type"
    },
    "result": "access-granted|access-denied|failed",
    "rpc_success": bool
}
```

---

## Reporting

### Report Generation

The `TestReporter` class generates two report formats:

#### 1. Markdown Report

**Features:**
- Summary statistics
- Detailed test results
- XML code blocks for RPCs and replies
- Error details
- Status badges

**Structure:**
```
# NACM Test Report
## Summary
- Total Tests, Access Granted, Access Denied, Failed

## Test Details
### Test 1: Name
- Description
- RPC Type
- RPC Payload
- Expected/Actual Results
- RPC Reply (XML)
- Error Details (if any)
```

#### 2. HTML Report

**Features:**
- Interactive collapsible test cases
- Tree view for XML replies
- Color-coded status badges
- Responsive design
- Syntax highlighting

**Interactive Elements:**
- Click to expand/collapse test details
- Expandable XML tree nodes
- Color-coded status indicators

### Report Location

Reports are saved in the `reports/` directory (configurable via `--report-dir`):
- `nacm_test_report_YYYYMMDD_HHMMSS.md`
- `nacm_test_report_YYYYMMDD_HHMMSS.html`

---

## Usage Examples

### Basic Usage

```bash
python main.py \
    --host 192.168.1.100 \
    --port 830 \
    --username admin \
    --password secret \
    --test-file test_cases.xml
```

### Using YANG Test Cases

```bash
python main.py \
    --host 192.168.1.100 \
    --username admin \
    --password secret \
    --use-yang
```

### Custom Report Format

```bash
python main.py \
    --host 192.168.1.100 \
    --username admin \
    --password secret \
    --report-format html \
    --report-dir custom_reports
```

### Debug Mode

```bash
python main.py \
    --host 192.168.1.100 \
    --username admin \
    --password secret \
    --log-level DEBUG
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--host` | NETCONF server hostname/IP | Required |
| `--port` | NETCONF port | 830 |
| `--username` | SSH username | Required |
| `--password` | SSH password | Required |
| `--hostkey-verify` | Verify SSH host key | False |
| `--log-level` | Logging level | INFO |
| `--report-format` | Report format (markdown/html/both) | both |
| `--report-dir` | Report directory | reports |
| `--test-file` | Path to XML test file | test_cases.xml |
| `--use-yang` | Use yang_test_cases.xml | False |
| `--no-xml` | Disable XML loading | False |

---

## Technical Details

### NETCONF Protocol

The framework uses NETCONF over SSH (RFC 6241):
- **Transport**: SSH (port 830)
- **Encoding**: XML
- **Capabilities**: Standard NETCONF 1.0/1.1
- **Session**: Persistent throughout test execution

### ncclient Library

The framework uses `ncclient` for NETCONF operations:
- Handles SSH connection
- Manages NETCONF session
- Provides RPC methods
- Handles message framing

### XML Processing

- Uses `xml.etree.ElementTree` for parsing
- Uses `lxml` (via ncclient) for sending
- Preserves namespaces
- Handles CDATA sections

### Error Handling

- Connection errors: Logged and exit
- RPC errors: Parsed and categorized
- Test errors: Captured in test results
- Session errors: Automatic reconnection

---

## Best Practices

### Test Case Design

1. **Use XML for complex RPCs**: Easier to maintain and read
2. **Include descriptions**: Helps understand test purpose
3. **Set expected results**: Enables automatic evaluation
4. **Use raw-rpc for exact RPCs**: Preserves original XML structure

### Testing Strategy

1. **Start with read operations**: Verify connectivity
2. **Test access control**: Verify denied operations
3. **Test allowed operations**: Verify granted access
4. **Use exploratory tests**: Omit expected-result to see actual behavior

### Debugging

1. **Use DEBUG log level**: See detailed RPC exchanges
2. **Check reports**: Review actual RPCs sent and received
3. **Verify XML format**: Ensure proper namespace declarations
4. **Test connectivity**: Verify SSH and NETCONF access

---

## Troubleshooting

### Connection Issues

- **SSH connection fails**: Check host, port, credentials
- **NETCONF not enabled**: Verify device supports NETCONF
- **Timeout errors**: Increase timeout or check network

### RPC Issues

- **XML parse errors**: Check XML syntax and namespaces
- **Operation not supported**: Verify device capabilities
- **Unexpected errors**: Check device logs and NETCONF capabilities

### Test Execution Issues

- **No test cases loaded**: Check XML file path and format
- **Tests fail unexpectedly**: Review RPC payloads and device state
- **Session terminated**: Framework auto-reconnects, but check for close-session RPCs

---

## Summary

This NETCONF client testing framework provides:

1. **Complete NETCONF Client**: Full-featured client with all standard operations
2. **Flexible Test Cases**: XML or Python-based test definitions
3. **Automatic Evaluation**: Determines access control results
4. **Comprehensive Reporting**: Detailed Markdown and HTML reports
5. **Robust Error Handling**: Graceful handling of connection and RPC errors
6. **Session Management**: Automatic reconnection and cleanup

The framework is designed for testing NACM implementations but can be used for any NETCONF testing scenario.

