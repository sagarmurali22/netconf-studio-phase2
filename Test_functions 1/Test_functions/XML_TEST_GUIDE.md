# XML Test Cases Guide

This guide explains how to define test cases in XML format for the NACM Testing Framework.

## Overview

The framework supports two ways to define test cases:
1. **Python dictionaries** in `nacm_testing/tests.py` (original method)
2. **XML files** (recommended for complex RPC payloads)

The framework automatically loads from `test_cases.xml` if it exists, otherwise falls back to Python `TESTS` list.

## XML File Structure

Create a file named `test_cases.xml` in the project root with the following structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<tests>
    <test>
        <name>Test Name</name>
        <description>Test description</description>
        <rpc-type>edit-config</rpc-type>
        <expected-result>access-denied</expected-result>
        <!-- RPC payload here -->
    </test>
</tests>
```

## Test Case Elements

### Required Elements

- **`<name>`** - Test case name
- **`<rpc-type>`** - NETCONF operation type: `get`, `get-config`, `edit-config`, `copy-config`, `delete-config`, `close-session`

### Optional Elements

- **`<description>`** - Human-readable test description
- **`<expected-result>`** - Expected outcome: `ok`, `access-denied`, `missing-element`, `error` (optional - if not provided, test will show actual result without PASS/FAIL evaluation)
- **`<rpc-payload>`** - RPC payload container (for edit-config)
- **`<config>`** - Configuration XML (for edit-config)
- **`<filter>`** - Filter XML (for get/get-config)
- **`<source>`** - Source datastore (for get-config, copy-config)
- **`<target>`** - Target datastore (for edit-config, copy-config, delete-config)

## Examples by RPC Type

### 1. edit-config

**Simple edit-config (config in rpc-payload):**
```xml
<test>
    <name>User cannot edit interface</name>
    <description>Verify NACM denies edit-config on interface</description>
    <rpc-type>edit-config</rpc-type>
    <!-- expected-result is optional - remove to see actual result -->
    <!-- <expected-result>access-denied</expected-result> -->
    <rpc-payload>
        <config>
            <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
                <interface>
                    <name>eth0</name>
                    <enabled>true</enabled>
                </interface>
            </interfaces>
        </config>
    </rpc-payload>
</test>
```

**edit-config with target specified:**
```xml
<test>
    <name>Edit config to candidate</name>
    <description>Test edit-config targeting candidate datastore</description>
    <rpc-type>edit-config</rpc-type>
    <expected-result>access-denied</expected-result>
    <target>candidate</target>
    <rpc-payload>
        <config>
            <system xmlns="urn:example:system">
                <hostname>test</hostname>
            </system>
        </config>
    </rpc-payload>
</test>
```

**Alternative: config directly in test element:**
```xml
<test>
    <name>Edit system config</name>
    <rpc-type>edit-config</rpc-type>
    <expected-result>access-denied</expected-result>
    <config>
        <system xmlns="urn:example:system">
            <hostname>test</hostname>
        </system>
    </config>
</test>
```

### 2. get-config

**get-config with filter:**
```xml
<test>
    <name>Read interface configuration</name>
    <description>User can read interface config</description>
    <rpc-type>get-config</rpc-type>
    <expected-result>ok</expected-result>
    <source>running</source>
    <filter>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
            <interface>
                <name>eth0</name>
            </interface>
        </interfaces>
    </filter>
</test>
```

**get-config without filter (full config):**
```xml
<test>
    <name>Read full configuration</name>
    <rpc-type>get-config</rpc-type>
    <expected-result>ok</expected-result>
    <source>running</source>
</test>
```

**get-config with XPath filter:**
```xml
<test>
    <name>Get config with XPath</name>
    <rpc-type>get-config</rpc-type>
    <expected-result>ok</expected-result>
    <source>running</source>
    <filter-xml>
        <filter type="xpath" select="/interfaces/interface[name='eth0']"/>
    </filter-xml>
</test>
```

### 3. get

**get with filter:**
```xml
<test>
    <name>Get interface status</name>
    <rpc-type>get</rpc-type>
    <expected-result>ok</expected-result>
    <filter>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
    </filter>
</test>
```

### 4. copy-config

```xml
<test>
    <name>Copy running to candidate</name>
    <description>User cannot copy configuration</description>
    <rpc-type>copy-config</rpc-type>
    <expected-result>access-denied</expected-result>
    <source>running</source>
    <target>candidate</target>
</test>
```

### 5. delete-config

```xml
<test>
    <name>Delete candidate datastore</name>
    <description>User cannot delete configuration</description>
    <rpc-type>delete-config</rpc-type>
    <expected-result>access-denied</expected-result>
    <target>candidate</target>
</test>
```

## Complete Example File

See `test_cases.xml` in the project root for a complete example with multiple test cases.

## Running Tests from XML

### Automatic Detection

The framework automatically loads from `test_cases.xml` if it exists:

```bash
python main.py --host 192.168.1.100 --username admin --password secret
```

### Specify Custom XML File

```bash
python main.py --host 192.168.1.100 --username admin --password secret --test-file my_tests.xml
```

### Force Python TESTS List

To disable XML loading and use Python `TESTS` list:

```bash
python main.py --host 192.168.1.100 --username admin --password secret --no-xml
```

## XML vs Python: When to Use What?

### Use XML when:
- ✅ You have complex, multi-line RPC payloads
- ✅ You want to version control test cases separately
- ✅ You prefer XML syntax for NETCONF operations
- ✅ You need to share test cases with non-Python users
- ✅ You want better XML editing support in your IDE

### Use Python when:
- ✅ You need programmatic test case generation
- ✅ You want to use Python variables/functions in test definitions
- ✅ You prefer Python syntax
- ✅ You need dynamic test case creation

## Tips

1. **XML Validation**: Use an XML validator to check your file syntax
2. **Namespaces**: Always include proper YANG module namespaces in your XML
3. **Indentation**: Use consistent indentation for readability
4. **Comments**: Use XML comments (`<!-- -->`) to document test cases
5. **Reusability**: Extract common XML snippets if needed

## Troubleshooting

### XML file not found
- Ensure `test_cases.xml` is in the project root directory
- Check file permissions
- Verify the file name is exactly `test_cases.xml`

### Test cases not loading from XML
- Check XML syntax with a validator
- Review logs for parsing errors
- Ensure required elements (`name`, `rpc-type`, `expected-result`) are present

### RPC payload not working
- Verify XML structure matches examples
- Check YANG namespaces are correct
- Ensure `<config>` or `<filter>` elements are properly nested

## Schema Reference

While there's no formal XSD schema, the structure follows this pattern:

```xml
<tests>
    <test>
        <name>string</name>
        <description>string (optional)</description>
        <rpc-type>get|get-config|edit-config|copy-config|delete-config|close-session</rpc-type>
        <expected-result>ok|access-denied|missing-element|error</expected-result>
        
        <!-- For edit-config -->
        <target>running|candidate (optional)</target>
        <rpc-payload>
            <config>...</config>
        </rpc-payload>
        
        <!-- For get-config -->
        <source>running|candidate|startup (optional, default: running)</source>
        <filter>...</filter>
        
        <!-- For get -->
        <filter>...</filter>
        
        <!-- For copy-config -->
        <source>...</source>
        <target>...</target>
        
        <!-- For delete-config -->
        <target>...</target>
    </test>
</tests>
```

