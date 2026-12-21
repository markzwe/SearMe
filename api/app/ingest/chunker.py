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

def create_chunks(
    file_path: str,
    source: str,
    symbols: list[Symbol]
) -> list[CodeChunk]:

    lines = source.splitlines()

    chunks: list[CodeChunk] = []

    for symbol in symbols:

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
        chunks.append(chunk)

    return chunks

