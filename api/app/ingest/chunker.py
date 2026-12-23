from dataclasses import dataclass

from api.app.ingest.parser import Symbol


@dataclass(frozen=True)
class CodeChunk:
    file_path: str
    name: str
    kind: str
    start: int
    end: int
    content: str
    
def extract_source(lines: list[str], symbol: Symbol) -> str:
    return "\n".join(lines[symbol.start - 1: symbol.end])

def split_chunk(
    chunk: CodeChunk,
    max_lines: int = MAX_CHUNK_LINES,
    overlap: int = CHUNK_OVERLAP
) -> list[CodeChunk]:
    """Split oversized chunks while preserving source line numbers."""

    if max_lines <= 0:
        raise ValueError("max_lines must be positive")

    if overlap < 0 or overlap >= max_lines:
        raise ValueError("overlap must be between 0 and max_lines - 1")

    lines = chunk.content.splitlines()

    if len(lines) <= max_lines:
        return [chunk]

    chunks: list[CodeChunk] = []
    start = 0

    while start < len(lines):
        end = min(start + max_lines, len(lines))

        content = "\n".join(lines[start:end])

        chunks.append(
            CodeChunk(
                file_path=chunk.file_path,
                name=chunk.name,
                kind=chunk.kind,
                start=chunk.start + start,
                end=chunk.start + end - 1,
                content=content
            )
        )

        if end == len(lines):
            break

        start = end - overlap

    return chunks

def contains_symbol(parent: Symbol, child: Symbol) -> bool:
    """Determine whether a symbol is nested inside another symbol."""

    return (
        parent.start < child.start
        and child.end <= parent.end
    )
    
# def should_skip_symbol(symbol: Symbol, symbols: list[Symbol]) -> bool:
#     for other in symbols:

#         # Skip classes containing other definitions
#         if symbol.kind == "class" and contains_symbol(symbol, other):
#             return True

#         # Skip definitions nested inside functions
#         if other.kind in {"function", "async_function"}:
#             if contains_symbol(other, symbol):
#                 return True

#     return False

def create_chunks(
    file_path: str,
    source: str,
    symbols: list[Symbol]
) -> list[CodeChunk]:

    lines = source.splitlines()

    chunks: list[CodeChunk] = []

    for symbol in symbols:

        # if should_skip_symbol(symbol, symbols):
        #     continue    
        # Extract the source code
        content = extract_source(lines, symbol)

        # Create a CodeChunk object
        chunk = CodeChunk(
            file_path=file_path,
            name=symbol.name,
            kind=symbol.kind,
            start=symbol.start,
            end=symbol.end,
            content=content
        )

        # Append the chunk to our list
        chunks.extend(split_chunk(chunk))

    return chunks

