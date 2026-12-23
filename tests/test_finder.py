from collections.abc import Callable
from pathlib import Path

import pytest

from strayrepos.finder import find_repos


def test_no_repos(tmp_path: Path) -> None:
    (tmp_path / "plain").mkdir()
    assert list(find_repos(tmp_path)) == []


def test_root_is_repo(tmp_path: Path, git: Callable[..., None]) -> None:
    git(tmp_path, "init")
    git(tmp_path, "init", "sub")
    assert list(find_repos(tmp_path)) == [tmp_path]


def test_repos_in_sorted_order(tmp_path: Path, git: Callable[..., None]) -> None:
    for name in ["b", "a", "c/d"]:
        git(tmp_path, "init", name)
    assert list(find_repos(tmp_path)) == [
        tmp_path / "a",
        tmp_path / "b",
        tmp_path / "c" / "d",
    ]


def test_nested_repo_not_listed(tmp_path: Path, git: Callable[..., None]) -> None:
    git(tmp_path, "init", "outer")
    git(tmp_path, "init", "outer/inner")
    assert list(find_repos(tmp_path)) == [tmp_path / "outer"]


def test_linked_worktree_listed(tmp_path: Path, git: Callable[..., None]) -> None:
    git(tmp_path, "init", "repo")
    git(tmp_path / "repo", "commit", "--allow-empty", "--message", "initial")
    git(tmp_path / "repo", "worktree", "add", "../worktree")
    assert (tmp_path / "worktree" / ".git").is_file()
    assert list(find_repos(tmp_path)) == [tmp_path / "repo", tmp_path / "worktree"]


def test_symlink_not_followed(tmp_path: Path, git: Callable[..., None]) -> None:
    git(tmp_path, "init", "elsewhere/repo")
    scanned = tmp_path / "scanned"
    scanned.mkdir()
    (scanned / "link").symlink_to(tmp_path / "elsewhere" / "repo")
    assert list(find_repos(scanned)) == []


def test_missing_root_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        list(find_repos(tmp_path / "missing"))


def test_unreadable_directory_raises(tmp_path: Path) -> None:
    locked = tmp_path / "locked"
    locked.mkdir(mode=0o000)
    with pytest.raises(PermissionError):
        list(find_repos(tmp_path))
