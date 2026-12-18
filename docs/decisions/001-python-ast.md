# ADR-001 — Python Source Code Parsing

## Status

Accepted

## Context

SearMe requires structured source code information to generate
repository-specific interview questions and provide accurate
source citations.

The ingestion pipeline must identify classes, functions, nested
definitions, and their corresponding source locations without
executing repository code.

## Decision

Use Python's built-in Abstract Syntax Tree (AST) module for
Python source code analysis.

Implement a custom NodeVisitor to extract definitions and
maintain qualified names through stack-based scope tracking.

## Alternatives Considered

| Approach | Advantages | Limitations |
|---|---|---|
| Regular expressions | Simple implementation | Unreliable for nested syntax |
| Python AST | Native Python grammar support | Python-specific |
| Tree-sitter | Multi-language support | Additional dependencies and grammars |
| LLM-based extraction | Flexible interpretation | Cost and inconsistent output |

## Consequences

### Benefits

- Deterministic symbol extraction.
- No external API costs for parsing.
- Accurate definition line numbers.
- No execution of target source code.
- No additional parsing dependencies.

### Limitations

- Limited to Python source code.
- Invalid syntax requires explicit error handling.
- Static analysis cannot fully determine runtime behavior.
- Large or deeply nested inputs require resource limits.

## Future Considerations

Introduce language-specific parsers through a shared interface
to support additional programming languages.