from api.app.ingest.github import (
    get_repository,
    list_repository_files,
    download_file,
)

from api.app.ingest.parser import parse_python
from api.app.ingest.chunker import create_chunks

def ingest_repository(url: str) -> None:
    # Retrieve repository metadata
    repo = get_repository(url)

    # Discover eligible files
    files = list_repository_files(repo)

    # Select Python files
    python_files = [
        file for file in files
        if file.path.endswith(".py")
    ]

    print(f"Repository: {repo.name}")
    print(f"Eligible files: {len(files)}")
    print(f"Python files: {len(python_files)}")

    # Process only three files during development
    for file in python_files[:3]:
        source = download_file(repo, file)

        symbols = parse_python(source, filename=file.path)

        print(f"\nFile: {file.path}")

        chunks = create_chunks(file.path, source, symbols)

    for chunk in chunks:
        print(f"\nName: {chunk.name}")
        print(f"Type: {chunk.kind}")
        print(f"Lines: {chunk.start}-{chunk.end}")
        print(f"File: {chunk.file_path}")
        print(chunk.content)
        print("-" * 50)


if __name__ == "__main__":
    ingest_repository("https://github.com/fastapi/fastapi")