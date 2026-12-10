"""Преобразование значений конфигурации в XML."""

from decimal import Decimal
from xml.etree import ElementTree as ET


def _value_tag(value):
    """Возвращает имя XML-тега для поддерживаемого типа значения."""
    if isinstance(value, Decimal):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    raise TypeError(f"Неподдерживаемый тип значения: {type(value).__name__}")


def _append_value(parent, value):
    """Добавляет значение и его вложенные элементы к XML-родителю."""
    element = ET.SubElement(parent, _value_tag(value))
    if isinstance(value, Decimal):
        element.text = str(value)
    elif isinstance(value, str):
        element.text = value
    elif isinstance(value, list):
        for item in value:
            wrapper = ET.SubElement(element, "item")
            _append_value(wrapper, item)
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
        wrapper = ET.SubElement(root, "item")
        _append_value(wrapper, value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"
