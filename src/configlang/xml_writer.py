"""Преобразование значений конфигурации в XML."""

from decimal import Decimal
from xml.etree import ElementTree as ET


def _value_tag(value):
    if isinstance(value, Decimal):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    raise TypeError(f"Неподдерживаемый тип значения: {type(value).__name__}")


def _append_value(parent, value, tag=None, name=None):
    element = ET.SubElement(parent, tag or _value_tag(value))
    if name is not None:
        element.set("name", name)
    if isinstance(value, Decimal):
        element.text = str(value)
    elif isinstance(value, str):
        element.text = value
    elif isinstance(value, list):
        for item in value:
            _append_value(element, item, tag="item")
    elif isinstance(value, dict):
        for key, item in value.items():
            entry = ET.SubElement(element, "entry", {"name": key})
            _append_value(entry, item)
    return element


def to_xml(values):
    """Сериализует список значений в XML-документ.

    Args:
        values: Значения, полученные от parse_config().

    Returns:
        XML-документ в кодировке Unicode с декларацией.
    """
    root = ET.Element("configuration")
    for value in values:
        _append_value(root, value, tag="item")
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"
