"""Проверка XML-представления всех типов значений."""

from decimal import Decimal
from xml.etree import ElementTree as ET

from configlang.xml_writer import to_xml


def test_xml_contains_nested_objects_arrays_numbers_and_strings():
    xml_text = to_xml([
        {
            "TITLE": "A & B",
            "COUNT": Decimal("2.0"),
            "ITEMS": [Decimal("1.0"), {"LABEL": "<node>"}],
        }
    ])
    root = ET.fromstring(xml_text)
    assert root.tag == "configuration"
    assert root.findtext(".//entry[@name='TITLE']/string") == "A & B"
    assert root.findtext(".//entry[@name='COUNT']/number") == "2.0"
    assert root.findtext(".//entry[@name='ITEMS']/array/item/number") == "1.0"
    assert root.findtext(".//entry[@name='LABEL']/string") == "<node>"


def test_empty_document_is_valid_xml():
    assert ET.fromstring(to_xml([])).tag == "configuration"
