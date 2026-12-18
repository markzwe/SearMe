import pytest
from api.app.ingest.parser import Symbol, parse_file, parse_python


def test_multiple_functions():
    # Arrange
    source = """def add(a, b):
    return a + b
def subtract(a, b):
    return a - b"""

    # Act
    symbols = parse_python(source)

    # Assert
    assert symbols == [
        Symbol("add", "function", 1, 2),
        Symbol("subtract", "function", 3, 4),
    ]
    
def test_empty_file():
    source = ""

    symbols = parse_python(source)

    assert symbols == []
    
def test_invalid_syntax():
    source = "def broken("

    with pytest.raises(SyntaxError):
        parse_python(source)
        
def test_nested_function():
    source = """def outer():
    def inner():
        return True
    return inner()
"""

    symbols = parse_python(source)

    assert symbols == [
        Symbol("outer", "function", 1, 4),
        Symbol("outer.inner", "function", 2, 3),
    ]
    
def test_independent_parsing():
    first = parse_python("def hello(): pass")
    second = parse_python("def goodbye(): pass")

    assert first == [
        Symbol("hello", "function", 1, 1)
    ]

    assert second == [
        Symbol("goodbye", "function", 1, 1)
    ]
    
def test_parse_file(tmp_path):
    # Arrange
    file = tmp_path / "calculator.py"

    file.write_text(
        "def add(a, b):\n    return a + b\n",
        encoding="utf-8"
    )

    # Act
    symbols = parse_file(file)

    # Assert
    assert symbols == [
        Symbol("add", "function", 1, 2)
    ]
    
def test_missing_file(tmp_path):
    # Arrange
    file = tmp_path / "missing.py"

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        parse_file(file)

   