"""Тесты грамматики, вложенных значений и вычисления констант."""

from decimal import Decimal

import pytest

from configlang.parser import (
    ConfigEvaluationError,
    ConfigSyntaxError,
    parse_config,
)


def test_comments_and_primitive_values():
    """Проверяет оба вида комментариев, числа и строки."""
    values = parse_config("! line\n<!-- block --> 12.5 'hello' -2.0")
    assert values == [Decimal("12.5"), "hello", Decimal("-2.0")]


def test_arrays_and_dictionaries_can_be_nested():
    """Проверяет вложенность словарей и массивов."""
    source = """
    {
        NAME = 'root'
        ITEMS = [1.0; { CHILD = 'nested' VALUES = [2.0; 3.0] }]
    }
    """
    result = parse_config(source)
    assert result[0]["NAME"] == "root"
    assert result[0]["ITEMS"][1]["VALUES"] == [
        Decimal("2.0"), Decimal("3.0")
    ]


def test_empty_document_arrays_and_dictionaries():
    """Проверяет допустимые пустые документ, массив и словарь."""
    assert parse_config("") == []
    assert parse_config("[] {}") == [[], {}]


def test_signed_decimal_numbers():
    """Проверяет положительную и отрицательную формы десятичных чисел."""
    assert parse_config("+1.5 -0.25") == [
        Decimal("1.5"),
        Decimal("-0.25"),
    ]


def test_constant_declarations_and_all_arithmetic_operators():
    """Проверяет объявления и три арифметические операции."""
    source = """
    var A 8.0;
    var B |A + 2|;
    var C |B - 3|;
    var D |C * 2|;
    |D|
    """
    assert parse_config(source) == [Decimal("14.0")]


def test_expression_operator_precedence_and_parentheses():
    """Проверяет приоритет умножения и явную группировку."""
    assert parse_config("|2 + 3 * 4 - 5| |(2 + 3) * 4|") == [
        Decimal("9"),
        Decimal("20"),
    ]


def test_sort_accepts_array_constant_and_inline_array():
    """Проверяет сортировку массива-константы и литерала массива."""
    source = """
    var VALUES [3.0; 1.0; 2.0];
    |sort(VALUES)|
    |sort([9.0; 4.0])|
    """
    assert parse_config(source) == [
        [Decimal("1.0"), Decimal("2.0"), Decimal("3.0")],
        [Decimal("4.0"), Decimal("9.0")],
    ]


def test_sort_accepts_empty_array():
    """Проверяет сортировку пустого массива."""
    assert parse_config("|sort([])|") == [[]]


def test_constants_are_available_only_after_declaration():
    """Не допускает обращения к константе до её объявления."""
    with pytest.raises(ConfigEvaluationError, match="Неизвестная константа"):
        parse_config("|LATER + 1| var LATER 2.0;")


def test_duplicate_constants_and_object_keys_are_rejected():
    """Отклоняет повторные объявления и ключи словаря."""
    with pytest.raises(ConfigEvaluationError, match="уже объявлена"):
        parse_config("var A 1.0; var A 2.0;")
    with pytest.raises(ConfigEvaluationError, match="Повторяющийся ключ"):
        parse_config("{ A = 1.0 A = 2.0 }")


def test_sort_rejects_non_numeric_values():
    """Проверяет ограничение sort() на числовые массивы."""
    with pytest.raises(ConfigEvaluationError, match="только массивы чисел"):
        parse_config("|sort(['a'; 'b'])|")


def test_sort_rejects_unknown_constant():
    """Проверяет сообщение об неизвестной константе в sort()."""
    with pytest.raises(ConfigEvaluationError, match="Неизвестная константа"):
        parse_config("|sort(MISSING)|")


def test_invalid_syntax_reports_line_and_column():
    """Проверяет диагностику синтаксической ошибки."""
    with pytest.raises(ConfigSyntaxError, match="строка"):
        parse_config("{ HOST = }")


def test_identifiers_must_use_uppercase_latin_letters():
    """Отклоняет имена, не соответствующие выражению [A-Z]+."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("{ host = 'localhost' }")
