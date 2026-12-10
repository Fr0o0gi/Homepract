"""Интеграционные тесты командной строки."""

from configlang.cli import main


def test_cli_reads_stdin_and_writes_requested_file(monkeypatch, tmp_path):
    output = tmp_path / "result.xml"
    monkeypatch.setattr("sys.stdin.read", lambda: "{ NAME = 'demo' }")
    assert main(["--output", str(output)]) == 0
    assert "<configuration>" in output.read_text(encoding="utf-8")
    assert 'name="NAME"' in output.read_text(encoding="utf-8")


def test_cli_does_not_create_output_on_syntax_error(monkeypatch, tmp_path):
    output = tmp_path / "invalid.xml"
    monkeypatch.setattr("sys.stdin.read", lambda: "{ NAME = }")
    assert main(["-o", str(output)]) == 1
    assert not output.exists()
