import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

GIT_CONFIG = {
    "user.name": "Test User",
    "user.email": "test@example.com",
    "init.defaultBranch": "main",
}


@pytest.fixture
def git(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Return a function that runs git in a directory.

    Git reads only GIT_CONFIG, passed through environment variables, so
    the user's config can't change the results. It also runs without the
    GIT_* variables that git passes to its hooks: when the tests run from
    a pre-commit hook, variables such as GIT_INDEX_FILE point at the repo
    being committed, and the tests' git commands would write to its index.
    """
    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_COUNT", str(len(GIT_CONFIG)))
    for index, (key, value) in enumerate(GIT_CONFIG.items()):
        monkeypatch.setenv(f"GIT_CONFIG_KEY_{index}", key)
        monkeypatch.setenv(f"GIT_CONFIG_VALUE_{index}", value)

    def run(cwd: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=cwd, check=True)

    return run
