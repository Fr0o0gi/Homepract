"""Проверка синтаксической корректности демонстрационных конфигураций."""

from pathlib import Path

from configlang.parser import parse_config


def test_all_domain_examples_parse_successfully():
    """Каждый пример должен разбираться без синтаксических ошибок."""
    examples = Path(__file__).parents[1] / "examples"
    for filename in ("network.conf", "ci.conf", "inventory.conf"):
        source = (examples / filename).read_text(encoding="utf-8")
        assert parse_config(source), filename
