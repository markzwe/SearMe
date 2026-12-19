import base64
from dataclasses import dataclass
from pathlib import PurePosixPath
from urllib.parse import quote, urlparse

import httpx
    
SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".md",
}
EXCLUDED_DIRECTORIES = {
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    "dist",
    "build",
    "coverage",
    "vendor",
    ".next",
}
MAX_FILE_SIZE = 100_000
MAX_FILES = 300
MAX_TOTAL_SIZE = 5_000_000


@dataclass(frozen=True)
class Repository:
    owner: str
    name: str
    default_branch: str
    description: str | None
    language: str | None
    stars: int
    
# To find repository owner and repository itself
def parse_github_url(url: str) -> tuple[str, str]:
    
    parsed = urlparse(url)

    # Validate the protocol
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS URLs are supported")

    # Validate the domain
    if parsed.netloc.lower() != "github.com":
        raise ValueError("Only GitHub repositories are supported")

    # Extract path components
    path = parsed.path.removeprefix("/").removesuffix("/")   
    parts = path.split("/")

    # Validate the number of components
    if len(parts) != 2:
        raise ValueError("Expected a GitHub repository URL")

    # Extract owner and repository
    owner, repo = parts

    # Remove optional .git suffix
    repo = repo.removesuffix(".git")

    # Validate both names
    if not owner or not repo:
        raise ValueError("Owner and repository cannot be empty")

    return owner, repo

#Fetch repository metadata from the GitHub REST API.
def get_repository(url: str) -> Repository:

    # Step 1: Validate URL and extract owner and repo
    owner, repo = parse_github_url(url)

    # Step 2: Construct the GitHub API URL
    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    # Step 3: Make an HTTP GET request with a timeout
    response = httpx.get(api_url, timeout=10)

    # Step 4: Raise an exception for unsuccessful responses
    if response.is_success != True:
        response.raise_for_status()

    # Step 5: Convert JSON into a Python dictionary
    data = response.json()
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object from GitHub")

    # Step 6: Return a Repository object

    return Repository(
        owner=data["owner"]["login"],
        name=data["name"],
        default_branch=data["default_branch"],
        description=data.get("description"),
        language=data.get("language"),
        stars=data["stargazers_count"],
    )

def should_include_file(path: str, size: int) -> bool:
    """Determine whether a file should be included in repository ingestion."""

    file = PurePosixPath(path)

    # Reject empty or oversized files
    if size <= 0 or size > MAX_FILE_SIZE:
        return False

    # Reject unsupported file extensions
    if file.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return False

    # Reject files inside excluded directories
    if any(part in EXCLUDED_DIRECTORIES for part in file.parts[:-1]):
        return False

    # Reject minified JavaScript files
    if file.name.lower().endswith(".min.js"):
        return False

    return True

@dataclass(frozen=True)
class RepositoryFile:
    path: str
    size: int
    sha: str
    
def file_priority(file: RepositoryFile) -> int:
    """Assign a priority to repository files."""

    path = PurePosixPath(file.path)

    # Documentation directories
    documentation_dirs = {
        "docs",
        "docs_src",
        "documentation",
        "examples",
        "tutorials",
    }

    if any(part in documentation_dirs for part in path.parts[:-1]):
        return 4

    # Test files
    if "tests" in path.parts or path.name.startswith("test_"):
        return 2

    # Python implementation
    if path.suffix.lower() == ".py":
        return 0

    # JavaScript and TypeScript implementation
    if path.suffix.lower() in {".js", ".jsx", ".ts", ".tsx"}:
        return 1

    # Root README
    if file.path.lower() == "readme.md":
        return 3

    # Other files
    return 5
    
def list_repository_files(repo: Repository) -> list[RepositoryFile]:
    """Discover eligible source files in a GitHub repository."""

    branch = quote(repo.default_branch, safe="")

    api_url = (
        f"https://api.github.com/repos/"
        f"{repo.owner}/{repo.name}/git/trees/{branch}"
    )
    response = httpx.get(
        api_url,
        params={"recursive": "1"},
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("truncated"):
        raise ValueError(
            "Repository tree exceeds GitHub's recursive listing limit"
        )
    files: list[RepositoryFile] = []
    candidates: list[RepositoryFile] = []

    # Phase 1: Collect eligible file metadata
    for item in data["tree"]:

        if item["type"] != "blob":
            continue

        if item["mode"] not in {"100644", "100755"}:
            continue

        path = item["path"]
        size = item.get("size", 0)

        if not should_include_file(path, size):
            continue

        candidates.append(
            RepositoryFile(
                path=path,
                size=size,
                sha=item["sha"]
            )
        )

    # Phase 2: Prioritize files
    candidates.sort(key=file_priority)

    # Phase 3: Apply resource limits
    files: list[RepositoryFile] = []
    total_size = 0

    for file in candidates:

        if len(files) >= MAX_FILES:
            break

        if total_size + file.size > MAX_TOTAL_SIZE:
            continue

        files.append(file)
        total_size += file.size

    return files


def download_file(repo: Repository, file: RepositoryFile) -> str:
    """Download and decode a repository file."""

    # Construct the GitHub blob API endpoint
    url = (
        f"https://api.github.com/repos/"
        f"{repo.owner}/{repo.name}/git/blobs/{file.sha}"
    )

    # Retrieve the file
    response = httpx.get(url, timeout=20)
    response.raise_for_status()

    # Convert JSON into a dictionary
    data = response.json()

    # Validate encoding
    if data.get("encoding") != "base64":
        raise ValueError("Unsupported file encoding")

    # Decode Base64 into raw bytes
    raw_bytes = base64.b64decode(data["content"])

    # Convert bytes into a Python string
    return raw_bytes.decode("utf-8")

