# RAD Device RPC Examples

This document shows how to convert RAD device RPCs into XML test case format for the NACM Testing Framework.

## Understanding the RPC Structure

When you have a complete NETCONF RPC like this:

```xml
<?xml version='1.0' encoding='UTF-8'?>
<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="0">
  <get>
    <filter type="subtree">
      <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
        <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
          <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
            <system:show-device-information/>
          </system:system>
        </configure:configure>
      </root:root>
    </filter>
  </get>
</rpc>
```

**Important:** The framework automatically handles the `<rpc>` wrapper and `message-id`. You only need to provide the **inner RPC content** (the operation and its parameters).

## Converting to XML Test Case Format

### Step 1: Identify the RPC Type

From your RPC, identify the operation:
- `<get>` → `rpc-type: get`
- `<get-config>` → `rpc-type: get-config`
- `<edit-config>` → `rpc-type: edit-config`
- etc.

### Step 2: Extract the Inner Content

Remove the outer `<rpc>` wrapper and extract:
- The operation element (`<get>`, `<get-config>`, etc.)
- The parameters inside (like `<filter>`, `<config>`, etc.)

### Step 3: Create Test Case XML

Here's your RPC converted to test case format:

```xml
<test>
    <name>Get RAD System Device Information</name>
    <description>Retrieve RAD device system information using RAD YANG modules</description>
    <rpc-type>get</rpc-type>
    <expected-result>ok</expected-result>
    <filter type="subtree">
        <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
            <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
                <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
                    <system:show-device-information/>
                </system:system>
            </configure:configure>
        </root:root>
    </filter>
</test>
```

## Key Points

### 1. Expected Result Tag

**Yes, there is an `<expected-result>` tag!** It's required and can be:
- `ok` - Operation should succeed
- `access-denied` - NACM should deny the operation
- `missing-element` - Expected missing element error
- `error` - Any error is expected

### 2. Filter Type Attribute

The `type="subtree"` attribute on `<filter>` is **preserved automatically**. The framework uses `ET.tostring()` which includes all attributes.

### 3. Namespaces

All XML namespaces are preserved exactly as you define them. The framework doesn't modify namespaces.

## Complete Examples

### Example 1: Get Operation (Your Sample)

**Original RPC:**
```xml
<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="0">
  <get>
    <filter type="subtree">
      <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
        <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
          <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
            <system:show-device-information/>
          </system:system>
        </configure:configure>
      </root:root>
    </filter>
  </get>
</rpc>
```

**Test Case XML:**
```xml
<test>
    <name>Get RAD System Device Information</name>
    <description>Test get operation to retrieve RAD device system information</description>
    <rpc-type>get</rpc-type>
    <expected-result>ok</expected-result>
    <filter type="subtree">
        <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
            <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
                <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
                    <system:show-device-information/>
                </system:system>
            </configure:configure>
        </root:root>
    </filter>
</test>
```

### Example 2: Get-Config Operation

**Original RPC:**
```xml
<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="1">
  <get-config>
    <source>
      <running/>
    </source>
    <filter type="subtree">
      <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
        <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
          <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2"/>
        </configure:configure>
      </root:root>
    </filter>
  </get-config>
</rpc>
```

**Test Case XML:**
```xml
<test>
    <name>Get RAD System Configuration</name>
    <description>Retrieve RAD system configuration from running datastore</description>
    <rpc-type>get-config</rpc-type>
    <expected-result>ok</expected-result>
    <source>running</source>
    <filter type="subtree">
        <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
            <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
                <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2"/>
            </configure:configure>
        </root:root>
    </filter>
</test>
```

### Example 3: Edit-Config Operation

**Original RPC:**
```xml
<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="2">
  <edit-config>
    <target>
      <running/>
    </target>
    <config>
      <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
        <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
          <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
            <system:hostname>test-device</system:hostname>
          </system:system>
        </configure:configure>
      </root:root>
    </config>
  </edit-config>
</rpc>
```

**Test Case XML:**
```xml
<test>
    <name>Edit RAD System Hostname</name>
    <description>Test edit-config to change RAD device hostname (should be denied for non-admin user)</description>
    <rpc-type>edit-config</rpc-type>
    <expected-result>access-denied</expected-result>
    <target>running</target>
    <rpc-payload>
        <config>
            <root:root xmlns:root="http://rad.com/ns/yang/rad-root_etx-2">
                <configure:configure xmlns:configure="http://rad.com/ns/yang/rad-configure_etx-2">
                    <system:system xmlns:system="http://rad.com/ns/yang/rad-configure-system_etx-2">
                        <system:hostname>test-device</system:hostname>
                    </system:system>
                </configure:configure>
            </root:root>
        </config>
    </rpc-payload>
</test>
```

## Quick Reference

| RPC Element | Test Case Element | Notes |
|------------|------------------|-------|
| `<rpc>` | ❌ Remove | Framework adds this automatically |
| `message-id` | ❌ Remove | Framework generates this |
| `<get>` | `<rpc-type>get</rpc-type>` | |
| `<get-config>` | `<rpc-type>get-config</rpc-type>` | |
| `<edit-config>` | `<rpc-type>edit-config</rpc-type>` | |
| `<filter type="subtree">` | `<filter type="subtree">` | Keep the type attribute |
| `<source><running/></source>` | `<source>running</source>` | Simplified format |
| `<target><running/></target>` | `<target>running</target>` | Simplified format |
| `<config>...</config>` | `<rpc-payload><config>...</config></rpc-payload>` | For edit-config |

## Testing Your RPC

1. **Add to `test_cases.xml`** - Copy your converted test case
2. **Set expected result** - Choose `ok` or `access-denied` based on your NACM test
3. **Run the framework:**
   ```bash
   python main.py --host <device_ip> --username <user> --password <pass>
   ```
4. **Check the report** - Verify the RPC was sent correctly and result matches expectation

## Tips

1. **Preserve Namespaces**: Always include all namespace declarations exactly as in your original RPC
2. **Filter Type**: The `type="subtree"` or `type="xpath"` attribute is preserved automatically
3. **Simplify Source/Target**: Use `<source>running</source>` instead of `<source><running/></source>`
4. **Test First**: Start with `expected-result: ok` to verify the RPC works, then test NACM with `access-denied`

## Need Help?

- See `test_cases.xml` for more examples (Tests 11 and 12 use your RAD RPC structure)
- Check `XML_TEST_GUIDE.md` for complete XML format documentation
- Review generated reports to see exactly what RPC was sent

