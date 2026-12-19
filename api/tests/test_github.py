import httpx
import pytest

from api.app.ingest.github import (
    Repository,
    get_repository,
    parse_github_url,
    should_include_file,
)


@pytest.mark.parametrize(
    "url, expected",
    [
        ("https://github.com/markzwe/searme", ("markzwe", "searme")),
        ("https://github.com/markzwe/searme/", ("markzwe", "searme")),
        ("https://github.com/markzwe/searme.git", ("markzwe", "searme")),
        ("https://github.com/fastapi/fastapi", ("fastapi", "fastapi")),
    ],
)
def test_valid_github_url(url, expected):
    assert parse_github_url(url) == expected
    
@pytest.mark.parametrize(
    "url",
    [
        "http://github.com/markzwe/searme",
        "https://google.com/markzwe/searme",
        "https://github.com/markzwe",
        "https://github.com/markzwe/searme/issues",
        "https://github.com/markzwe/.git",
        "https://github.com//markzwe/searme",
        "",
    ],
)
def test_invalid_github_url(url):
    with pytest.raises(ValueError):
        parse_github_url(url)
        
def test_get_repository(monkeypatch):
    # Arrange
    def fake_get(url, timeout):
        assert url == "https://api.github.com/repos/markzwe/searme"
        assert timeout == 10

        return httpx.Response(
            status_code=200,
            request=httpx.Request("GET", url),
            json={
                "name": "searme",
                "owner": {
                    "login": "markzwe"
                },
                "default_branch": "main",
                "description": "AI technical interview platform",
                "language": "Python",
                "stargazers_count": 100
            }
        )

    monkeypatch.setattr(httpx, "get", fake_get)

    # Act
    repo = get_repository("https://github.com/markzwe/searme")

    # Assert
    assert repo == Repository(
        owner="markzwe",
        name="searme",
        default_branch="main",
        description="AI technical interview platform",
        language="Python",
        stars=100
    )
    
@pytest.mark.parametrize(
    "path, size, expected",
    [
        ("src/auth.py", 1500, True),
        ("README.md", 800, True),
        ("node_modules/react/index.js", 500, False),
        (".env", 100, False),
        ("src/large.py", 200000, False),
        ("src/app.min.js", 500, False),
        ("src/empty.py", 0, False),
        ("src/main.py", 100000, True),
        ("src/main.py", 100001, False),
    ],
)
def test_should_include_file(path, size, expected):
    # Write your assertion here
    assert should_include_file(path, size) == expected