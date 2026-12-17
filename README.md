# SearMe

**You built it. Now defend it.**

SearMe is an open-source technical interview project in development. The goal is to ask questions about your GitHub repository, check your answers against the code, and show the evidence behind each follow-up.

## Day 1 — find the code behind a question

This first milestone is a Python command-line parser. It lists classes, functions, methods and nested definitions with inclusive line ranges. It works offline without model credentials. The web app, GitHub importer and AI interviewer are planned.

From the extracted project folder, use Python 3.12:

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m api.app.ingest.parser examples/cart.py
python -m pytest -q
~~~

Open examples/cart.py beside the output. Look at Cart.total. What happens if the discount is greater than the subtotal? What if the discount is negative? Which line proves each answer?

## How it works

Read api/app/ingest/parser.py starting at parse_file. Python's ast.parse turns source text into an abstract syntax tree. SymbolVisitor walks the tree, keeping track of the current class or function. That lets it distinguish Cart.total from another class's total method. Line numbers start at 1 and include decorators. The target code is never imported. For this local prototype, use small files you trust.

## Next exercise

Add a function that returns the exact source for one symbol. If a symbol spans lines 9–11, the corresponding Python list slice is lines[8:11]. Test a decorated method and a nested function. This will let the interviewer show the actual lines behind a question.

## Roadmap

1. Index public Python repos at a fixed commit and keep source references stable.
2. Compare keyword and vector retrieval using manually labeled examples.
3. Verify claims, ask follow-ups and give one 0–5 score per question.
4. Build a FastAPI backend, web interview and MCP integration.
5. Measure citation support, grading agreement, latency and cost.
6. Publish a sample interview, benchmarks and a reproducible setup.

## License

MIT. Use fictional data in examples and keep credentials out of commits.
