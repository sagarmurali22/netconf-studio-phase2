# NETCONF NACM Automated Testing Tool - Architecture Design

## Overview

This document describes the architecture for a NETCONF NACM (Network Configuration Access Control Model) automated testing tool that validates implementations against RFC 8341. The tool dynamically loads NACM configuration, derives expectations, executes RPCs, and produces pass/fail reports.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Main Entry Point                         │
│                          (main.py)                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Configuration Loader                          │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  - Load config_xml (NACM rules)                          │   │
│  │  - Load license status (enabled/disabled)                │   │
│  │  │                                                        │   │
│  │  Output: Parsed NACM configuration object                │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Test Case Loader                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  - Load output_yang_testcase.xml                         │   │
│  │  - Parse all test cases                                   │   │
│  │  │                                                        │   │
│  │  Output: List of test case objects                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              RFC 8341 Rule Engine                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Components:                                              │   │
│  │  ├── NACM Config Parser                                   │   │
│  │  │   └── Parse groups, rule-lists, rules                  │   │
│  │  ├── License Handler                                       │   │
│  │  │   └── Apply default behavior (Case A/B)                │   │
│  │  ├── Rule Evaluator                                        │   │
│  │  │   ├── Group membership check                            │   │
│  │  │   ├── Rule matching (wildcards, ranges)                 │   │
│  │  │   ├── Operation type check                             │   │
│  │  │   ├── Module rule check                                 │   │
│  │  │   └── Default-deny logic                                │   │
│  │  └── Data Filter Evaluator                                 │   │
│  │      └── Determine data filtering behavior                 │   │
│  │                                                            │   │
│  │  Output: Rule evaluation results                           │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Expectation Generator                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  For each test case:                                       │   │
│  │  ├── Extract RPC name and parameters                       │   │
│  │  ├── Extract data nodes being accessed                     │   │
│  │  ├── Query Rule Engine for:                                │   │
│  │  │   ├── RPC permission (permit/deny)                      │   │
│  │  │   ├── Data access (full/filtered/none)                  │   │
│  │  │   ├── Expected error tag                                │   │
│  │  │   └── Filtering behavior                                │   │
│  │  ├── Generate explanation (RFC 8341 reasoning)            │   │
│  │  └── Create expectation entry                               │   │
│  │                                                            │   │
│  │  Output: admin_xml and oper_xml files                      │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Test Execution Engine                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  For each user (admin, oper):                             │   │
│  │  ├── Connect to device with user credentials               │   │
│  │  ├── For each test case:                                   │   │
│  │  │   ├── Execute RPC via NETCONF client                    │   │
│  │  │   ├── Capture actual response                           │   │
│  │  │   ├── Extract:                                          │   │
│  │  │   │   ├── RPC result (success/error)                    │   │
│  │  │   │   ├── Error tag (if any)                            │   │
│  │  │   │   ├── Data returned (full/filtered/none)          │   │
│  │  │   │   └── Response XML                                  │   │
│  │  │   └── Store actual result                              │   │
│  │  └── Close session                                          │   │
│  │                                                            │   │
│  │  Output: Actual results for all test cases                 │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Result Comparator                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  For each test case:                                       │   │
│  │  ├── Load expected result from admin_xml/oper_xml         │   │
│  │  ├── Load actual result from execution                     │   │
│  │  ├── Compare:                                              │   │
│  │  │   ├── RPC result match?                                 │   │
│  │  │   ├── Data result match?                                 │   │
│  │  │   ├── Error tag match?                                   │   │
│  │  │   └── Filtering behavior match?                         │   │
│  │  ├── Determine PASS/FAIL                                   │   │
│  │  └── Generate mismatch details (if FAIL)                   │   │
│  │                                                            │   │
│  │  Output: Comparison results (PASS/FAIL per test case)      │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Report Generator                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ├── Generate summary statistics                           │   │
│  │  ├── Generate detailed test case results                   │   │
│  │  ├── Include:                                               │   │
│  │  │   ├── Expected vs actual comparison                      │   │
│  │  │   ├── RFC 8341 rule explanation                          │   │
│  │  │   ├── Mismatch details (if any)                          │   │
│  │  │   └── RPC and response XML                              │   │
│  │  └── Export to HTML/Markdown                                │   │
│  │                                                            │   │
│  │  Output: Final test report                                 │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Configuration Loader

**Purpose**: Load and parse NACM configuration XML

**Inputs**:
- `config_xml`: NACM configuration file path
- `license_status`: License enabled/disabled flag

**Outputs**:
- Parsed NACM configuration object containing:
  - Groups (group-name, user-name mappings)
  - Rule-lists (ordered list of rules)
  - Rules (module-name, path, access-operations, action)
  - Global settings (enable-nacm, read-default, write-default, exec-default)

**Key Functions**:
```python
load_nacm_config(config_xml_path: str) -> NACMConfig
parse_groups(xml_root) -> List[Group]
parse_rule_lists(xml_root) -> List[RuleList]
parse_rules(rule_list_elem) -> List[Rule]
parse_global_settings(xml_root) -> GlobalSettings
```

---

### 2. RFC 8341 Rule Engine

**Purpose**: Evaluate NACM rules according to RFC 8341 logic

**Components**:

#### 2.1 NACM Config Parser
- Parse XML structure into internal objects
- Validate structure against RFC 8341 schema
- Handle namespaces and YANG paths

#### 2.2 License Handler
- **Case A (License Disabled)**:
  - Default permit: `get`, `get-config`, `close-session`
  - Default deny: All other RPCs
- **Case B (License Enabled)**:
  - Default permit: `close-session`
  - Default deny: `get`, `get-config` (unless NACM allows)
  - All RPCs subject to NACM rules

#### 2.3 Rule Evaluator
- **Group Membership Check**: Determine if user belongs to group
- **Rule Matching**:
  - Match module-name (wildcards, exact)
  - Match path (XPath, wildcards, ranges)
  - Match access-operations (create, read, update, delete, exec, all)
- **Rule Processing Order**:
  1. Check if NACM is enabled
  2. Check group membership
  3. Process rule-lists in order
  4. Process rules within rule-list
  5. Apply default-deny if no match
- **Operation Type Mapping**:
  - `get` → read operation
  - `get-config` → read operation
  - `edit-config` → create/update/delete operations
  - `copy-config` → update operation
  - `delete-config` → delete operation
  - RPC operations → exec operation

#### 2.4 Data Filter Evaluator
- Determine if data nodes should be filtered
- Handle `default-deny-write` extension
- Handle data rules vs RPC rules interaction
- Determine if RPC succeeds but returns filtered data

**Key Functions**:
```python
evaluate_rpc_permission(user: str, rpc_name: str, nacm_config: NACMConfig, license_enabled: bool) -> RPCResult
evaluate_data_access(user: str, data_path: str, operation: str, nacm_config: NACMConfig) -> DataResult
check_group_membership(user: str, group_name: str, nacm_config: NACMConfig) -> bool
match_rule(rule: Rule, module: str, path: str, operation: str) -> bool
apply_default_deny(operation: str, license_enabled: bool) -> bool
```

**RPCResult Structure**:
```python
{
    "permitted": bool,
    "error_tag": str | None,  # "access-denied", "operation-not-allowed", etc.
    "matched_rule": Rule | None,
    "reason": str  # Explanation
}
```

**DataResult Structure**:
```python
{
    "access": "full" | "filtered" | "none",
    "filtered_nodes": List[str],  # List of filtered paths
    "reason": str  # Explanation
}
```

---

### 3. Expectation Generator

**Purpose**: Generate expected results for each test case

**Process**:
1. Load test cases from `output_yang_testcase.xml`
2. For each test case:
   - Extract RPC name and type
   - Extract data nodes being accessed (from filter/config)
   - Extract operation type (read/write/exec)
   - Query Rule Engine for expected behavior
   - Generate expectation entry

**Expectation XML Structure**:
```xml
<expectations>
    <testcase id="1">
        <rpc-name>edit-config</rpc-name>
        <rpc-type>edit-config</rpc-type>
        <data-nodes>
            <node path="/router/router[number='1']/interface[if-number='1']/shutdown"/>
        </data-nodes>
        <expected-rpc-result>deny</expected-rpc-result>
        <expected-data-result>none</expected-data-result>
        <expected-error-tag>access-denied</expected-error-tag>
        <expected-error-message>Access denied</expected-error-message>
        <explanation>
            User 'oper' is member of group 'operators'.
            Rule-list 'operator-rules' contains rule 'deny-edit-router'.
            Rule matches module 'rad-configure-router_etx-2' and path '/router/router/interface/shutdown'.
            Operation 'update' is denied by rule action 'deny'.
            Default-deny-write applies to this node.
        </explanation>
        <matched-rule>
            <rule-list>operator-rules</rule-list>
            <rule-name>deny-edit-router</rule-name>
            <module-name>rad-configure-router_etx-2</module-name>
            <path>/router/router/interface/shutdown</path>
            <access-operations>update</access-operations>
            <action>deny</action>
        </matched-rule>
    </testcase>
</expectations>
```

**Key Functions**:
```python
generate_expectations(test_cases: List[TestCase], nacm_config: NACMConfig, 
                     user: str, license_enabled: bool) -> List[Expectation]
extract_rpc_info(test_case: TestCase) -> RPCInfo
extract_data_nodes(test_case: TestCase) -> List[DataNode]
generate_expectation(test_case: TestCase, rpc_result: RPCResult, 
                    data_result: DataResult) -> Expectation
save_expectations(expectations: List[Expectation], output_file: str, user: str)
```

---

### 4. Test Execution Engine

**Purpose**: Execute test cases and capture actual results

**Process**:
1. Connect to device with user credentials (admin/oper)
2. For each test case:
   - Execute RPC via NETCONF client
   - Capture response
   - Parse response for:
     - Success/error status
     - Error tag (if error)
     - Data returned (full/filtered/none)
     - Response XML
3. Store actual results

**Actual Result Structure**:
```python
{
    "testcase_id": int,
    "rpc_name": str,
    "rpc_executed": bool,
    "rpc_result": "success" | "error",
    "error_tag": str | None,
    "error_message": str | None,
    "data_returned": "full" | "filtered" | "none",
    "response_xml": str,
    "filtered_nodes": List[str]  # If data is filtered
}
```

**Key Functions**:
```python
execute_test_suite(test_cases: List[TestCase], user: str, 
                  credentials: dict) -> List[ActualResult]
execute_test_case(test_case: TestCase, client: NETCONFClient) -> ActualResult
parse_response(response: RPCReply) -> ActualResult
determine_data_status(response_xml: str, expected_nodes: List[str]) -> str
```

---

### 5. Result Comparator

**Purpose**: Compare expected vs actual results

**Comparison Logic**:
1. Load expected result from `admin_xml` or `oper_xml`
2. Load actual result from execution
3. Compare:
   - RPC result: expected permit/deny vs actual success/error
   - Data result: expected full/filtered/none vs actual
   - Error tag: expected vs actual
   - Filtering: expected filtered nodes vs actual
4. Determine PASS/FAIL

**Comparison Rules**:
- **PASS Conditions**:
  - Expected permit + Actual success = PASS
  - Expected deny + Actual error with correct error-tag = PASS
  - Expected filtered + Actual filtered with correct nodes = PASS
  - Expected none + Actual no data = PASS

- **FAIL Conditions**:
  - Expected permit + Actual error = FAIL
  - Expected deny + Actual success = FAIL
  - Expected filtered + Actual full = FAIL
  - Expected error-tag mismatch = FAIL

**Comparison Result Structure**:
```python
{
    "testcase_id": int,
    "user": str,
    "status": "PASS" | "FAIL",
    "rpc_comparison": {
        "expected": "permit" | "deny",
        "actual": "success" | "error",
        "match": bool
    },
    "data_comparison": {
        "expected": "full" | "filtered" | "none",
        "actual": "full" | "filtered" | "none",
        "match": bool
    },
    "error_comparison": {
        "expected_tag": str | None,
        "actual_tag": str | None,
        "match": bool
    },
    "mismatches": List[str],  # List of mismatch descriptions
    "explanation": str  # RFC 8341 reasoning
}
```

**Key Functions**:
```python
compare_results(expected: Expectation, actual: ActualResult) -> ComparisonResult
compare_rpc_result(expected: str, actual: str) -> bool
compare_data_result(expected: str, actual: str, expected_nodes: List[str], 
                   actual_nodes: List[str]) -> bool
compare_error_tag(expected: str, actual: str) -> bool
generate_mismatch_details(comparison: ComparisonResult) -> List[str]
```

---

### 6. Report Generator

**Purpose**: Generate comprehensive test reports

**Report Structure**:
- Summary statistics (total, pass, fail, pass rate)
- Per-user summary (admin, oper)
- Detailed test case results:
  - Test case ID and name
  - Expected results
  - Actual results
  - Comparison result (PASS/FAIL)
  - Mismatch details (if FAIL)
  - RFC 8341 explanation
  - RPC and response XML

**Key Functions**:
```python
generate_report(comparison_results: List[ComparisonResult], 
               test_cases: List[TestCase], 
               nacm_config: NACMConfig) -> Report
generate_summary(comparison_results: List[ComparisonResult]) -> Summary
generate_test_case_details(comparison: ComparisonResult, 
                          test_case: TestCase) -> TestCaseDetails
export_to_html(report: Report, output_file: str)
export_to_markdown(report: Report, output_file: str)
```

---

## Data Flow

```
1. Input Files:
   ├── config_xml (NACM configuration)
   ├── output_yang_testcase.xml (Test cases)
   └── license_status (enabled/disabled)

2. Processing:
   ├── Parse config_xml → NACMConfig object
   ├── Parse test cases → List[TestCase]
   ├── For each user (admin, oper):
   │   ├── Generate expectations → admin_xml / oper_xml
   │   ├── Execute test cases → ActualResults
   │   └── Compare expected vs actual → ComparisonResults
   └── Generate report → Final Report

3. Output Files:
   ├── admin_xml (Generated expectations for admin user)
   ├── oper_xml (Generated expectations for oper user)
   └── test_report.html / .md (Final test report)
```

---

## Key Design Decisions

### 1. Separation of Concerns
- **Rule Engine**: Pure logic, no I/O
- **Expectation Generator**: Uses Rule Engine, generates XML
- **Test Execution**: Uses existing NETCONF client
- **Comparator**: Pure comparison logic
- **Report Generator**: Formats output

### 2. RFC 8341 Compliance
- All rule evaluation strictly follows RFC 8341
- Rule processing order preserved
- Default-deny behavior implemented
- Data filtering logic compliant

### 3. Extensibility
- Rule Engine can be extended for new rule types
- Expectation format can be extended
- Report format can be customized

### 4. Error Handling
- Graceful handling of missing config
- Validation of XML structure
- Clear error messages for mismatches

---

## Implementation Phases

### Phase 1: Core Components
1. Configuration Loader
2. Basic Rule Engine (group membership, simple rules)
3. License Handler

### Phase 2: Rule Evaluation
1. Complete Rule Evaluator
2. Data Filter Evaluator
3. RFC 8341 compliance validation

### Phase 3: Expectation Generation
1. Test case parsing
2. RPC/data extraction
3. Expectation XML generation

### Phase 4: Test Execution
1. Integration with existing NETCONF client
2. Result capture and parsing
3. Data status determination

### Phase 5: Comparison and Reporting
1. Result comparator
2. Report generator
3. HTML/Markdown export

---

## File Structure

```
nacm_testing/
├── config_loader.py          # Load and parse NACM config
├── rule_engine.py            # RFC 8341 rule evaluation
│   ├── nacm_parser.py        # Parse NACM config XML
│   ├── license_handler.py    # License-based defaults
│   ├── rule_evaluator.py     # Rule matching and evaluation
│   └── data_filter.py        # Data filtering logic
├── expectation_generator.py  # Generate admin_xml and oper_xml
├── test_executor.py          # Execute test cases
├── result_comparator.py      # Compare expected vs actual
├── report_generator.py       # Generate final reports
└── models.py                  # Data models (NACMConfig, Rule, etc.)

main_nacm_test.py              # Main entry point
```

---

## Example Workflow

```
1. User runs: python main_nacm_test.py --config config.xml --license-enabled

2. System loads:
   - config.xml → NACMConfig
   - output_yang_testcase.xml → 17 test cases
   - License status → enabled

3. For admin user:
   - Rule Engine evaluates each test case
   - Expectation Generator creates admin_xml with 17 expectations
   
4. For oper user:
   - Rule Engine evaluates each test case
   - Expectation Generator creates oper_xml with 17 expectations

5. Test Execution:
   - Connect as admin, execute 17 RPCs, capture results
   - Connect as oper, execute 17 RPCs, capture results

6. Comparison:
   - Compare admin actual vs admin_xml → 17 comparison results
   - Compare oper actual vs oper_xml → 17 comparison results

7. Report Generation:
   - Generate HTML report with all results
   - Show PASS/FAIL for each test case
   - Include explanations and mismatches
```

---

## Success Criteria

✅ Loads NACM config XML correctly
✅ Generates expectations dynamically based on RFC 8341
✅ Handles license-based default behavior
✅ Maps test cases correctly (1-to-1 mapping)
✅ Executes RPCs and captures actual results
✅ Compares expected vs actual accurately
✅ Produces comprehensive PASS/FAIL reports
✅ Fully compliant with RFC 8341 logic

---

This architecture provides a solid foundation for implementing the NETCONF NACM automated testing tool while maintaining separation of concerns, extensibility, and RFC 8341 compliance.

