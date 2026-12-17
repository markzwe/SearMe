import pytest

from api.app.ingest.parser import Symbol, parse_file


def test_scopes_and_decorators(tmp_path):
    source = tmp_path / "demo.py"
    source.write_text("""class Client:
    @staticmethod
    async def run():
        def format_result():
            return 42
        return format_result()

def run():
    pass
""")
    assert parse_file(source) == [
        Symbol("Client", "class", 1, 6),
        Symbol("Client.run", "function", 2, 6),
        Symbol("Client.run.format_result", "function", 4, 5),
        Symbol("run", "function", 8, 9),
    ]


def test_does_not_execute_target(tmp_path):
    source = tmp_path / "demo.py"
    source.write_text("raise RuntimeError()")
    assert parse_file(source) == []


def test_invalid_source_reports_location(tmp_path):
    source = tmp_path / "broken.py"
    source.write_text("def broken(:")
    with pytest.raises(SyntaxError) as error:
        parse_file(source)
    assert error.value.filename == str(source)
    assert error.value.lineno == 1
