# YANG-Based Test Cases Guide

This guide explains how to use YANG schema files to automatically generate test cases for the NACM Testing Framework.

## Overview

The framework now supports two types of test case XML files:

1. **`test_cases.xml`** - Manually created test cases with custom RPCs
2. **`yang_test_cases.xml`** - Auto-generated test cases from YANG schema definitions

Both files use the same XML format and can be used interchangeably.

## Generating YANG Test Cases

### Step 1: Ensure YANG Files are Available

Place all your YANG files in the `yangdoc` folder. The generator will parse these files to extract RPC definitions.

### Step 2: Generate the XML File

Run the generator script:

```bash
python generate_yang_test_cases.py
```

This will create `yang_test_cases.xml` in the project root.

### Step 3: Customize (Optional)

You can customize the output:

```bash
# Specify output file
python generate_yang_test_cases.py --output my_test_cases.xml

# Specify YANG directory
python generate_yang_test_cases.py --yang-dir /path/to/yang/files
```

## Using YANG Test Cases

### Option 1: Use `--use-yang` Flag (Recommended)

The simplest way to use YANG-generated test cases:

```bash
python main.py --host 192.168.1.1 --username admin --password admin --use-yang
```

### Option 2: Specify File Explicitly

```bash
python main.py --host 192.168.1.1 --username admin --password admin --test-file yang_test_cases.xml
```

### Option 3: Use "yang" Shortcut

```bash
python main.py --host 192.168.1.1 --username admin --password admin --test-file yang
```

## Switching Between Test Case Files

You can easily switch between manually created and auto-generated test cases:

```bash
# Use manually created test cases (default)
python main.py --host 192.168.1.1 --username admin --password admin

# Use YANG-generated test cases
python main.py --host 192.168.205.65 --username su --password 1234 --use-yang

# Use a custom test case file
python main.py --host 192.168.1.1 --username admin --password admin --test-file custom_cases.xml
```

## RPC List

The generator creates test cases for all RPCs defined in the provided list, including:

- **Standard NETCONF Operations**: `get`, `get-config`, `edit-config`, `copy-config`, `delete-config`, `lock`, `unlock`, `close-session`, `kill-session`, `commit`, `discard-changes`, `cancel-commit`, `validate`
- **NETCONF Monitoring**: `get-schema`
- **RAD Admin Operations**: `reboot`, `factory-default`, `user-default`, etc.
- **RAD Configure Operations**: Various port, router, system, and management RPCs

## Generated RPC Structure

The generator creates RPC XML based on:

1. **YANG Schema Analysis** - Parses YANG files to understand RPC input/output structures
2. **Standard Templates** - Uses predefined templates for common NETCONF operations
3. **Namespace Mapping** - Automatically maps module names to correct XML namespaces

### Example Generated Test Case

```xml
<test>
    <name>Ietf Netconf: Get Config</name>
    <description>Test get-config RPC from ietf-netconf module (access-operations: exec read)</description>
    <rpc-type>get-config</rpc-type>
    <raw-rpc><![CDATA[<?xml version='1.0' encoding='UTF-8'?>
<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="0">
  <get-config>
    <source>
      <running/>
    </source>
    <filter type="subtree">
      <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
        <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2"/>
      </root:root>
    </filter>
  </get-config>
</rpc>]]></raw-rpc>
</test>
```

## Customizing Generated RPCs

After generation, you can manually edit `yang_test_cases.xml` to:

- Add `expected-result` tags for specific test cases
- Modify RPC parameters (e.g., change datastore targets, add filters)
- Add or remove test cases
- Customize descriptions

**Note:** If you regenerate the file, manual edits will be lost. Consider keeping a backup or modifying the generator script.

## Regenerating Test Cases

When YANG files are updated, regenerate the test cases:

```bash
python generate_yang_test_cases.py
```

This will overwrite the existing `yang_test_cases.xml` file.

## Troubleshooting

### No RPCs Found

If the generator reports "0 RPC definitions", check:

1. YANG files are in the `yangdoc` directory
2. YANG files have valid `rpc` statements
3. File encoding is UTF-8

### Invalid XML Generated

If the generated XML has errors:

1. Check YANG file syntax
2. Verify namespace declarations
3. Review generator logs for parsing errors

### RPC Not Working

Generated RPCs are templates. You may need to:

1. Add required input parameters
2. Specify correct datastore targets
3. Add filters or configuration data
4. Adjust namespaces if they differ from expected

## Integration with Existing Workflow

The YANG test cases integrate seamlessly with the existing framework:

- Same XML format as `test_cases.xml`
- Same reporting and evaluation
- Same status system (access-granted, access-denied, failed)
- Same HTML/Markdown report generation

## Best Practices

1. **Version Control**: Commit both `test_cases.xml` and `yang_test_cases.xml` to track changes
2. **Documentation**: Document any manual modifications to generated test cases
3. **Regular Updates**: Regenerate when YANG schemas change
4. **Testing**: Test generated RPCs before running full NACM test suite
5. **Customization**: Keep custom test cases in `test_cases.xml`, use `yang_test_cases.xml` for schema-based testing

## Summary

- **Generate**: `python generate_yang_test_cases.py`
- **Use**: `--use-yang` or `--test-file yang_test_cases.xml`
- **Format**: Same as `test_cases.xml`
- **Purpose**: Automated test case generation from YANG schemas

