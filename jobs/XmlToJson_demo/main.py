"""Process: XmlToJson_demo
Source: Boomi
Converts embedded shipment XML into a JSON array and prints it.
Inputs: embedded XML string
Outputs: JSON array to stdout

This module demonstrates a simple Boomi-style integration flow implemented in
Python. It reads an embedded XML payload containing shipment notifications,
parses the XML into an element tree, maps each ``Shipment`` element into a
JSON-serializable dictionary, and writes the resulting JSON array to standard
output.

Environment Variables:
    BOOMI_PROCESS_NAME: Logical process name used in log messages. Defaults to
        ``"XmlToJson_demo"``.
    OUTPUT_ENCODING: Character encoding used when converting the embedded XML
        string to bytes for parsing. Defaults to ``"utf-8"``.
"""

import json
import logging
import os
import sys
from typing import Any, Dict, List

from lxml import etree

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

# Environment reads grouped at top per runtime contract
BOOMI_PROCESS_NAME = os.environ.get("BOOMI_PROCESS_NAME", "XmlToJson_demo")
OUTPUT_ENCODING = os.environ.get("OUTPUT_ENCODING", "utf-8")


def xml_to_json_demo() -> None:
    """Run the XML-to-JSON demonstration process.

    This function executes the full integration flow:

    1. Logs process startup.
    2. Defines an embedded XML payload containing shipment notifications.
    3. Parses the XML string into an ``lxml`` element tree.
    4. Extracts each ``Shipment`` element.
    5. Maps shipment fields from XML element names to JSON field names.
    6. Serializes the mapped records as a formatted JSON array.
    7. Writes the JSON output to standard output.
    8. Logs process completion.

    The function mirrors a simple Boomi process with explicit logging around
    each conceptual shape. Any exception raised during parsing, mapping, or
    output is logged and re-raised.

    Raises:
        Exception: Re-raises any exception encountered during XML parsing,
            shipment mapping, or JSON output.
    """
    logger.info("Starting process: %s", BOOMI_PROCESS_NAME)

    # Boomi shape: Start [start]
    logger.info("Shape start: Start")
    input_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-88901</ShipmentId>
    <OrderId>ORD-2024-0042</OrderId>
    <CarrierCode>FEDEX</CarrierCode>
    <TrackingNumber>7489203847561</TrackingNumber>
    <Status>IN_TRANSIT</Status>
    <EstimatedDelivery>2024-12-20</EstimatedDelivery>
  </Shipment>
  <Shipment>
    <ShipmentId>SHP-88902</ShipmentId>
    <OrderId>ORD-2024-0043</OrderId>
    <CarrierCode>UPS</CarrierCode>
    <TrackingNumber>1Z999AA10123456784</TrackingNumber>
    <Status>DELIVERED</Status>
    <EstimatedDelivery>2024-12-18</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>"""

    # Boomi shape: Parse XML string to element tree [dataProcess]
    logger.info("Shape start: Parse XML string to element tree")
    try:
        root = etree.fromstring(input_xml.encode(OUTPUT_ENCODING))
        shipment_elements = root.findall("Shipment")
    except Exception as exc:
        logger.exception("Error in shape 'Parse XML string to element tree': %s", exc)
        raise

    # Boomi shape: Convert each Shipment element to JSON object [map]
    logger.info("Shape start: Convert each Shipment element to JSON object")
    try:
        shipments_json: List[Dict[str, Any]] = []
        for shipment_element in shipment_elements:
            # Map source XML element names to target JSON field names from Boomi mappings.
            shipment_record: Dict[str, Any] = {
                "shipmentId": shipment_element.findtext("ShipmentId"),
                "orderId": shipment_element.findtext("OrderId"),
                "carrierCode": shipment_element.findtext("CarrierCode"),
                "trackingNumber": shipment_element.findtext("TrackingNumber"),
                "status": shipment_element.findtext("Status"),
                "estimatedDelivery": shipment_element.findtext("EstimatedDelivery"),
            }
            shipments_json.append(shipment_record)
    except Exception as exc:
        logger.exception("Error in shape 'Convert each Shipment element to JSON object': %s", exc)
        raise

    # Boomi shape: Print JSON array to stdout [stop]
    logger.info("Shape start: Print JSON array to stdout")
    try:
        output_json = json.dumps(shipments_json, indent=2)
        sys.stdout.write(output_json + "\n")
        sys.stdout.flush()
    except Exception as exc:
        logger.exception("Error in shape 'Print JSON array to stdout': %s", exc)
        raise

    logger.info("Completed process: %s", BOOMI_PROCESS_NAME)


def XmlToJson_demo() -> None:
    """Provide a Boomi-style entry point wrapper for the demo process.

    This function delegates directly to :func:`xml_to_json_demo` and exists to
    preserve the process-style naming convention expected by some generated or
    externally referenced runtimes.

    Raises:
        Exception: Propagates any exception raised by :func:`xml_to_json_demo`.
    """
    xml_to_json_demo()


if __name__ == "__main__":
    xml_to_json_demo()