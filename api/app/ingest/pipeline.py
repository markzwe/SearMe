from api.app.ingest.github import (
    get_repository,
    list_repository_files,
    download_file,
)

from api.app.ingest.parser import parse_python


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

        for symbol in symbols:
            print(
                f"  {symbol.kind}: {symbol.name} "
                f"({symbol.start}-{symbol.end})"
            )


if __name__ == "__main__":
    ingest_repository("https://github.com/fastapi/fastapi")