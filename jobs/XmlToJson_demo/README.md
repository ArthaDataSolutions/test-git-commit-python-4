# XmlToJson_demo Module Reference

## Purpose

`XmlToJson_demo` is a small Python module that simulates a Boomi integration process. It converts an embedded XML document containing shipment notifications into a JSON array and writes the result to standard output.

The module is intended as a demonstration of a simple extract-transform-output flow:

- **Extract** shipment data from XML
- **Transform** XML elements into JSON-friendly dictionaries
- **Output** the transformed data as formatted JSON

## Data Flow

The module follows a linear process:

1. **Start process**
   - Logs the configured process name.
2. **Load embedded XML**
   - Uses a hard-coded XML string representing shipment notifications.
3. **Parse XML**
   - Encodes the XML string using `OUTPUT_ENCODING`.
   - Parses the bytes into an `lxml.etree` element tree.
4. **Extract shipment nodes**
   - Finds all `Shipment` child elements under the root node.
5. **Map XML to JSON records**
   - Converts each shipment element into a dictionary with camelCase keys.
6. **Serialize output**
   - Uses `json.dumps(..., indent=2)` to create formatted JSON.
7. **Write to stdout**
   - Prints the JSON array followed by a newline.
8. **Complete process**
   - Logs successful completion.

## Function Reference

| Name | Signature | Description |
|---|---|---|
| `xml_to_json_demo` | `() -> None` | Executes the full XML-to-JSON conversion flow and prints the result to stdout. |
| `XmlToJson_demo` | `() -> None` | Compatibility wrapper that delegates to `xml_to_json_demo`. |

## Configuration / Environment Variables

The module reads configuration from environment variables at import time.

| Variable | Default | Description |
|---|---|---|
| `BOOMI_PROCESS_NAME` | `XmlToJson_demo` | Process name included in log messages. |
| `OUTPUT_ENCODING` | `utf-8` | Encoding used when converting the embedded XML string to bytes before parsing. |

## Logging

Logging is configured globally with `logging.basicConfig` at `INFO` level using the format:

`%(asctime)s %(levelname)s %(name)s %(message)s`

The module logs:

- Process start and completion
- Start of each conceptual Boomi shape
- Exceptions during parsing, mapping, and output

## Error Handling

Each major processing stage is wrapped in a `try`/`except` block:

- XML parsing
- Shipment mapping
- JSON output

If an error occurs:

1. The exception is logged with `logger.exception(...)`
2. The original exception is re-raised

This behavior makes the module easy to test while preserving failure visibility.

## Input Schema

The embedded XML payload is expected to follow this structure:

```xml
<ShipmentNotifications>
  <Shipment>
    <ShipmentId>...</ShipmentId>
    <OrderId>...</OrderId>
    <CarrierCode>...</CarrierCode>
    <TrackingNumber>...</TrackingNumber>
    <Status>...</Status>
    <EstimatedDelivery>...</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>
```

## Output Schema

Each `Shipment` element is mapped to a JSON object with the following fields:

| JSON Field | Source XML Element |
|---|---|
| `shipmentId` | `ShipmentId` |
| `orderId` | `OrderId` |
| `carrierCode` | `CarrierCode` |
| `trackingNumber` | `TrackingNumber` |
| `status` | `Status` |
| `estimatedDelivery` | `EstimatedDelivery` |

Example output:

```json
[
  {
    "shipmentId": "SHP-88901",
    "orderId": "ORD-2024-0042",
    "carrierCode": "FEDEX",
    "trackingNumber": "7489203847561",
    "status": "IN_TRANSIT",
    "estimatedDelivery": "2024-12-20"
  },
  {
    "shipmentId": "SHP-88902",
    "orderId": "ORD-2024-0043",
    "carrierCode": "UPS",
    "trackingNumber": "1Z999AA10123456784",
    "status": "DELIVERED",
    "estimatedDelivery": "2024-12-18"
  }
]
```

## Usage Example

### Run as a script

```bash
python XmlToJson_demo.py
```

### Run with custom environment variables

```bash
BOOMI_PROCESS_NAME=ShipmentTransform OUTPUT_ENCODING=utf-8 python XmlToJson_demo.py
```

### Import and call from Python

```python
from XmlToJson_demo import xml_to_json_demo

xml_to_json_demo()
```

## Notes

- The XML input is embedded directly in the function rather than read from a file or external stream.
- The module writes output to standard output, which is convenient for demos, tests, and pipeline-style execution.
- The wrapper function `XmlToJson_demo()` exists for naming compatibility with process-oriented runtimes or generated entry points.