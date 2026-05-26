import importlib
import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest
from lxml import etree as real_etree


MODULE_NAME = "XmlToJson_demo"


@pytest.fixture
def module_under_test():
    """Import and reload the target module to provide a clean module object for each test."""
    if MODULE_NAME in sys.modules:
        del sys.modules[MODULE_NAME]
    module = importlib.import_module(MODULE_NAME)
    return importlib.reload(module)


@pytest.fixture
def reloaded_module_with_env():
    """Reload the module with controlled environment variables for environment-dependent assertions."""
    def _loader(process_name="XmlToJson_demo", output_encoding="utf-8"):
        with patch.dict(
            os.environ,
            {
                "BOOMI_PROCESS_NAME": process_name,
                "OUTPUT_ENCODING": output_encoding,
            },
            clear=False,
        ):
            if MODULE_NAME in sys.modules:
                del sys.modules[MODULE_NAME]
            module = importlib.import_module(MODULE_NAME)
            return importlib.reload(module)
    return _loader


def test_xml_to_json_demo_happy_path_writes_expected_json_and_flushes(module_under_test):
    """Verify the main process converts the embedded XML into the expected JSON and flushes stdout."""
    stdout_mock = MagicMock()

    with patch.object(module_under_test.sys, "stdout", stdout_mock):
        module_under_test.xml_to_json_demo()

    assert stdout_mock.write.call_count == 1
    written_output = stdout_mock.write.call_args[0][0]
    parsed = json.loads(written_output)

    assert parsed == [
        {
            "shipmentId": "SHP-88901",
            "orderId": "ORD-2024-0042",
            "carrierCode": "FEDEX",
            "trackingNumber": "7489203847561",
            "status": "IN_TRANSIT",
            "estimatedDelivery": "2024-12-20",
        },
        {
            "shipmentId": "SHP-88902",
            "orderId": "ORD-2024-0043",
            "carrierCode": "UPS",
            "trackingNumber": "1Z999AA10123456784",
            "status": "DELIVERED",
            "estimatedDelivery": "2024-12-18",
        },
    ]
    assert written_output.endswith("\n")
    stdout_mock.flush.assert_called_once_with()


def test_xml_to_json_demo_logs_start_and_completion_with_environment_process_name(reloaded_module_with_env):
    """Verify the process logs the configured process name from environment variables at start and completion."""
    module = reloaded_module_with_env(process_name="CustomProcessName", output_encoding="utf-8")
    stdout_mock = MagicMock()

    with patch.object(module.sys, "stdout", stdout_mock), patch.object(module, "logger") as logger_mock:
        module.xml_to_json_demo()

    info_calls = [call.args for call in logger_mock.info.call_args_list]
    assert ("Starting process: %s", "CustomProcessName") in info_calls
    assert ("Completed process: %s", "CustomProcessName") in info_calls


def test_xml_to_json_demo_uses_configured_output_encoding_when_parsing_xml(reloaded_module_with_env):
    """Verify the XML string is encoded using the configured OUTPUT_ENCODING before parsing."""
    module = reloaded_module_with_env(output_encoding="utf-16")
    stdout_mock = MagicMock()
    captured = {}

    def fake_fromstring(data):
        captured["data"] = data
        return real_etree.fromstring(data)

    with patch.object(module.sys, "stdout", stdout_mock), patch.object(module.etree, "fromstring", side_effect=fake_fromstring):
        module.xml_to_json_demo()

    assert isinstance(captured["data"], bytes)
    assert captured["data"].startswith("<ShipmentNotifications>".encode("utf-16")[:4])


def test_xml_to_json_demo_with_no_shipment_elements_outputs_empty_json_array(module_under_test):
    """Verify the process outputs an empty JSON array when the XML contains no Shipment elements."""
    empty_root = real_etree.fromstring(b"<ShipmentNotifications></ShipmentNotifications>")
    stdout_mock = MagicMock()

    with patch.object(module_under_test.etree, "fromstring", return_value=empty_root), patch.object(module_under_test.sys, "stdout", stdout_mock):
        module_under_test.xml_to_json_demo()

    written_output = stdout_mock.write.call_args[0][0]
    assert json.loads(written_output) == []
    stdout_mock.flush.assert_called_once_with()


def test_xml_to_json_demo_missing_fields_are_serialized_as_null(module_under_test):
    """Verify missing XML child elements are converted to JSON null values via findtext returning None."""
    xml_with_missing_fields = b"""
    <ShipmentNotifications>
      <Shipment>
        <ShipmentId>SHP-100</ShipmentId>
        <OrderId>ORD-100</OrderId>
      </Shipment>
    </ShipmentNotifications>
    """
    root = real_etree.fromstring(xml_with_missing_fields)
    stdout_mock = MagicMock()

    with patch.object(module_under_test.etree, "fromstring", return_value=root), patch.object(module_under_test.sys, "stdout", stdout_mock):
        module_under_test.xml_to_json_demo()

    parsed = json.loads(stdout_mock.write.call_args[0][0])
    assert parsed == [
        {
            "shipmentId": "SHP-100",
            "orderId": "ORD-100",
            "carrierCode": None,
            "trackingNumber": None,
            "status": None,
            "estimatedDelivery": None,
        }
    ]


def test_xml_to_json_demo_raises_and_logs_when_xml_parsing_fails(module_under_test):
    """Verify parse errors are logged and re-raised when XML parsing fails."""
    stdout_mock = MagicMock()
    parse_error = ValueError("bad xml")

    with patch.object(module_under_test.sys, "stdout", stdout_mock), patch.object(module_under_test.etree, "fromstring", side_effect=parse_error), patch.object(module_under_test, "logger") as logger_mock:
        with pytest.raises(ValueError, match="bad xml"):
            module_under_test.xml_to_json_demo()

    logger_mock.exception.assert_called_once()
    assert "Parse XML string to element tree" in logger_mock.exception.call_args[0][0]
    stdout_mock.write.assert_not_called()
    stdout_mock.flush.assert_not_called()


def test_xml_to_json_demo_raises_and_logs_when_mapping_over_shipments_fails(module_under_test):
    """Verify mapping errors are logged and re-raised when iterating shipment elements fails."""
    stdout_mock = MagicMock()
    root_mock = MagicMock()
    root_mock.findall.return_value = [object()]

    with patch.object(module_under_test.etree, "fromstring", return_value=root_mock), patch.object(module_under_test.sys, "stdout", stdout_mock), patch.object(module_under_test, "logger") as logger_mock:
        with pytest.raises(AttributeError):
            module_under_test.xml_to_json_demo()

    logger_mock.exception.assert_called_once()
    assert "Convert each Shipment element to JSON object" in logger_mock.exception.call_args[0][0]
    stdout_mock.write.assert_not_called()
    stdout_mock.flush.assert_not_called()


def test_xml_to_json_demo_raises_and_logs_when_json_serialization_fails(module_under_test):
    """Verify output-stage errors are logged and re-raised when JSON serialization fails."""
    stdout_mock = MagicMock()

    with patch.object(module_under_test.sys, "stdout", stdout_mock), patch.object(module_under_test.json, "dumps", side_effect=TypeError("serialize fail")), patch.object(module_under_test, "logger") as logger_mock:
        with pytest.raises(TypeError, match="serialize fail"):
            module_under_test.xml_to_json_demo()

    logger_mock.exception.assert_called_once()
    assert "Print JSON array to stdout" in logger_mock.exception.call_args[0][0]
    stdout_mock.write.assert_not_called()
    stdout_mock.flush.assert_not_called()


def test_xml_to_json_demo_raises_and_logs_when_stdout_write_fails(module_under_test):
    """Verify write failures are logged and re-raised during the stdout output step."""
    stdout_mock = MagicMock()
    stdout_mock.write.side_effect = OSError("write failed")

    with patch.object(module_under_test.sys, "stdout", stdout_mock), patch.object(module_under_test, "logger") as logger_mock:
        with pytest.raises(OSError, match="write failed"):
            module_under_test.xml_to_json_demo()

    logger_mock.exception.assert_called_once()
    assert "Print JSON array to stdout" in logger_mock.exception.call_args[0][0]
    stdout_mock.flush.assert_not_called()


def test_xml_to_json_demo_raises_and_logs_when_stdout_flush_fails(module_under_test):
    """Verify flush failures are logged and re-raised during the stdout output step."""
    stdout_mock = MagicMock()
    stdout_mock.flush.side_effect = OSError("flush failed")

    with patch.object(module_under_test.sys, "stdout", stdout_mock), patch.object(module_under_test, "logger") as logger_mock:
        with pytest.raises(OSError, match="flush failed"):
            module_under_test.xml_to_json_demo()

    logger_mock.exception.assert_called_once()
    assert "Print JSON array to stdout" in logger_mock.exception.call_args[0][0]
    stdout_mock.write.assert_called_once()


def test_XmlToJson_demo_wrapper_calls_xml_to_json_demo(module_under_test):
    """Verify the public wrapper function delegates directly to xml_to_json_demo."""
    with patch.object(module_under_test, "xml_to_json_demo") as inner_mock:
        module_under_test.XmlToJson_demo()

    inner_mock.assert_called_once_with()
