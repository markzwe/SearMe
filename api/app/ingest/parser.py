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
        self.scope: list[str] = []
        self.symbols: list[Symbol] = []

    def record(self, node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
        # Include decorators in the span so later citations show the whole definition.
        start = node.decorator_list[0].lineno if node.decorator_list else node.lineno
        self.scope.append(node.name)
        self.symbols.append(Symbol(
            name=".".join(self.scope),
            kind="class" if isinstance(node, ast.ClassDef) else "function",
            start=start,
            end=node.end_lineno or node.lineno,
        ))
        self.generic_visit(node)
        self.scope.pop()

    visit_ClassDef = record
    visit_FunctionDef = record
    visit_AsyncFunctionDef = record


def parse_file(path: Path) -> list[Symbol]:
    with tokenize.open(path) as source:
        tree = ast.parse(source.read(), filename=str(path))
    visitor = SymbolVisitor()
    visitor.visit(tree)
    return visitor.symbols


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
