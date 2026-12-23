"""Find the git repos in a directory."""

from collections.abc import Iterator
from pathlib import Path
from typing import NoReturn


def find_repos(root: Path) -> Iterator[Path]:
    """Yield the root directory of each git repo under `root`, in sorted order.

    A directory is a repo root when it has a `.git` entry: a directory in a
    regular repo, or a file in a linked worktree or a submodule checkout.
    The walk doesn't descend into repos, so nested repos and submodules
    aren't listed, and it doesn't follow symlinks.

    Raises:
        OSError: if a directory can't be read, such as a missing `root` or a
            directory without read permission.
    """
    for dirpath, dirnames, filenames in root.walk(on_error=_reraise):
        if ".git" in dirnames or ".git" in filenames:
            yield dirpath
            dirnames.clear()
        else:
            dirnames.sort()


def _reraise(error: OSError) -> NoReturn:
    # Path.walk() skips unreadable directories by default, which could hide
    # a repo that needs attention.
    raise error
