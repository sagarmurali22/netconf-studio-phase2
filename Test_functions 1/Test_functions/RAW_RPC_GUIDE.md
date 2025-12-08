# Raw RPC XML Support

The framework now supports storing and sending **complete RPC XML** exactly as captured from devices or other NETCONF clients. This allows you to keep your original RPCs without modification.

## Overview

You can now use two approaches:

1. **Structured RPC** (original method) - Define RPCs using structured elements
2. **Raw RPC** (new method) - Store complete RPC XML as-is with `<rpc>` wrapper

## Raw RPC Format

### Method 1: Using `<raw-rpc>` with CDATA (Recommended)

Use CDATA to preserve the exact XML format:

```xml
<test>
    <name>Get RAD System Information</name>
    <description>Test using complete RPC XML</description>
    <rpc-type>raw-rpc</rpc-type>
    <expected-result>ok</expected-result>
    <raw-rpc><![CDATA[<?xml version='1.0' encoding='UTF-8'?>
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
</rpc>]]></raw-rpc>
</test>
```

### Method 2: Using `<rpc-xml>` Element (Alternative)

Nest the RPC XML directly:

```xml
<test>
    <name>Get Config from Running</name>
    <description>Raw RPC without CDATA</description>
    <rpc-type>raw-rpc</rpc-type>
    <expected-result>ok</expected-result>
    <rpc-xml>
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
    </rpc-xml>
</test>
```

## Key Points

### 1. RPC Type

When using raw RPC, set:
```xml
<rpc-type>raw-rpc</rpc-type>
```

### 2. Expected Result

Still required:
```xml
<expected-result>ok</expected-result>
```

### 3. Complete RPC XML

You can include:
- ✅ `<rpc>` wrapper with `xmlns` and `message-id`
- ✅ XML declaration `<?xml version='1.0' encoding='UTF-8'?>`
- ✅ All namespaces
- ✅ All attributes (like `type="subtree"`)

### 4. Message ID

The framework will:
- Extract the operation from inside `<rpc>`
- Generate a new `message-id` automatically
- Send the RPC properly via NETCONF

## Examples

### Example 1: Your Original RPC

**Your RPC:**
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

**Test Case:**
```xml
<test>
    <name>Get RAD System Device Information</name>
    <description>Test using original RPC XML</description>
    <rpc-type>raw-rpc</rpc-type>
    <expected-result>ok</expected-result>
    <raw-rpc><![CDATA[<?xml version='1.0' encoding='UTF-8'?>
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
</rpc>]]></raw-rpc>
</test>
```

### Example 2: Edit-Config RPC

```xml
<test>
    <name>Edit System Hostname</name>
    <description>Test edit-config with raw RPC</description>
    <rpc-type>raw-rpc</rpc-type>
    <expected-result>access-denied</expected-result>
    <raw-rpc><![CDATA[<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="2">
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
</rpc>]]></raw-rpc>
</test>
```

## Benefits

1. **No Conversion Needed** - Copy-paste RPCs directly from captures
2. **Preserve Exact Format** - Keep all namespaces, attributes, and structure
3. **Easy Migration** - Convert existing RPC libraries easily
4. **Flexible** - Use either structured or raw format as needed

## When to Use Raw RPC

✅ **Use Raw RPC when:**
- You have RPCs captured from other tools
- You want to preserve exact XML format
- You're migrating from other test frameworks
- You have complex RPCs with many namespaces

✅ **Use Structured RPC when:**
- You want cleaner, more readable test cases
- You need to parameterize test cases
- You prefer the structured approach

## Supported Element Names

The framework recognizes these element names for raw RPC:
- `<raw-rpc>` (recommended)
- `<rpc-xml>` (alternative)
- `<rawRpc>` (alternative)

## How It Works

1. Framework extracts the raw RPC XML from the test case
2. Parses the XML to find the operation element (`<get>`, `<get-config>`, etc.)
3. If `<rpc>` wrapper exists, extracts the inner operation
4. Sends the operation via NETCONF using ncclient
5. Captures and reports the result

## See Also

- `test_cases.xml` - Examples (Tests 13 and 14)
- `XML_TEST_GUIDE.md` - Complete XML format documentation
- `RAD_DEVICE_EXAMPLES.md` - RAD device specific examples

