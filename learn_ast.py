import ast
from pathlib import Path
from dataclasses import dataclass

# code = """def add(a, b):
#     return a + b

# def subtract(a, b):
#     return a - b
# """

# tree = ast.parse(code)


# class FunctionFinder(ast.NodeVisitor):

#     def visit_FunctionDef(self, node):
#         print("Function:", node.name)
#         print("Start:", node.lineno)
#         print("End:", node.end_lineno)

#         self.generic_visit(node)


# visitor = FunctionFinder()
# visitor.visit(tree)

# code = """
# class Calculator:
#     def add(self, a, b):
#         return a + b

#     def subtract(self, a, b):
#         return a - b

# def greet():
#     print("Hello")
# """

file = Path("learn_ast.py")
code = file.read_text(encoding="utf-8")

@dataclass(frozen=True)
class Symbol:
    name: str
    kind: str
    start: int
    end: int

# class FunctionFinder(ast.NodeVisitor):

#     def __init__(self):
#         self.symbols = []
#         self.scope = []  # Stack

#     def visit_ClassDef(self, node):

#         # Enter the class
#         self.scope.append(node.name)

#         self.symbols.append(Symbol(
#             name=".".join(self.scope),
#             kind="class",
#             start=node.lineno,
#             end=node.end_lineno
#         ))

#         # Visit everything inside the class
#         self.generic_visit(node)

#         # Exit the class

#     def visit_FunctionDef(self, node):

#         # Enter the function
#         self.scope.append(node.name)

#         self.symbols.append(Symbol(
#             name=".".join(self.scope),
#             kind="function",
#             start=node.lineno,
#             end=node.end_lineno
#         ))

#         # Visit everything inside the function
#         self.generic_visit(node)

#         # Exit the function
#         self.scope.pop()
class FunctionFinder(ast.NodeVisitor):

    def __init__(self):
        self.symbols = []
        self.scope = []

    def record(self, node, kind):
        self.scope.append(node.name)

        self.symbols.append(
            Symbol(
                name=".".join(self.scope),
                kind=kind,
                start=node.lineno,
                end=node.end_lineno
            )
        )

        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node):
        self.record(node, "class")

    def visit_FunctionDef(self, node):
        self.record(node, "function") 
tree = ast.parse(code)
visitor = FunctionFinder()
visitor.visit(tree)

for symbol in visitor.symbols:
    print(symbol)

