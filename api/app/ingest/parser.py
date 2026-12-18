"""Find Python definitions without importing or executing the target file."""

import argparse
import ast
from dataclasses import dataclass
from pathlib import Path
import tokenize


@dataclass(frozen=True)
class Symbol:
    name: str
    kind: str
    start: int
    end: int

class SymbolVisitor(ast.NodeVisitor):

    def __init__(self):
        self.symbols: list[Symbol] = []
        self.scope: list[str] = []

    def record(self, node, kind: str) -> None:
        # Build qualified names for nested definitions.
        self.scope.append(node.name)

        self.symbols.append(
            Symbol(
                name=".".join(self.scope),
                kind=kind,
                start=node.lineno,
                end=node.end_lineno or node.lineno
            )
        )

        # Include definitions nested inside this class or function.
        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node):
        self.record(node, "class")

    def visit_FunctionDef(self, node):
        self.record(node, "function")

    def visit_AsyncFunctionDef(self, node):
        self.record(node, "async_function")

def parse_python(source: str, filename: str = "<unknown>") -> list[Symbol]:
    tree = ast.parse(source, filename=filename)

    visitor = SymbolVisitor()
    visitor.visit(tree)

    return visitor.symbols


def parse_file(path: Path) -> list[Symbol]:
    # Honor any encoding declaration in the source file.
    with tokenize.open(path) as source:
        return parse_python(source.read(), filename=str(path))

def test_empty_file():
    source = ""

    symbols = parse_python(source)

    assert symbols == []

    
def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path", type=Path)
    args = cli.parse_args()
    try:
        symbols = parse_file(args.path)
    except (OSError, SyntaxError, UnicodeError, ValueError) as error:
        cli.error(str(error))
    if not symbols:
        print("No function or class definitions found.")
    for symbol in symbols:
        print(f"{symbol.kind:8} {symbol.name}  {args.path}:{symbol.start}-{symbol.end}")


if __name__ == "__main__":
    main()
