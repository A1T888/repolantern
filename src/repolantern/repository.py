"""Safe, read-only access to a repository working tree."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

IGNORED_DIRECTORIES = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".nox",
    ".pytest_cache",
    ".ruff_cache",
    ".svn",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}
TEXT_SUFFIXES = {
    "",
    ".cfg",
    ".conf",
    ".css",
    ".csv",
    ".go",
    ".html",
    ".ini",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".php",
    ".properties",
    ".py",
    ".rb",
    ".rs",
    ".rst",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}


class Repository:
    """A small cached view over repository files; no network access is used."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self._files: tuple[str, ...] | None = None
        self._text_cache: dict[str, str] = {}

    @property
    def files(self) -> tuple[str, ...]:
        if self._files is None:
            discovered: list[str] = []
            for current, directories, filenames in os.walk(self.root, followlinks=False):
                directories[:] = sorted(
                    name
                    for name in directories
                    if name not in IGNORED_DIRECTORIES and not name.endswith(".egg-info")
                )
                current_path = Path(current)
                for filename in sorted(filenames):
                    path = current_path / filename
                    if path.is_symlink() or not path.is_file():
                        continue
                    discovered.append(path.relative_to(self.root).as_posix())
            self._files = tuple(sorted(discovered))
        return self._files

    def first_file(self, candidates: tuple[str, ...]) -> str | None:
        for candidate in candidates:
            path = self.root / candidate
            if path.is_file() and not path.is_symlink():
                return candidate
        return None

    def read_text(self, relative_path: str | None, max_bytes: int | None = None) -> str:
        if relative_path is None:
            return ""
        if relative_path in self._text_cache and max_bytes is None:
            return self._text_cache[relative_path]
        path = self.root / relative_path
        try:
            if max_bytes is None:
                text = path.read_text(encoding="utf-8", errors="replace")
            else:
                with path.open("rb") as handle:
                    payload = handle.read(max_bytes + 1)
                if b"\x00" in payload:
                    return ""
                text = payload[:max_bytes].decode("utf-8", errors="replace")
        except OSError:
            return ""
        if max_bytes is None:
            self._text_cache[relative_path] = text
        return text

    def iter_text_files(self, max_bytes: int = 1_000_000) -> Iterator[tuple[str, str]]:
        """Yield likely text files, bounding each read to avoid huge memory use."""

        for relative_path in self.files:
            path = self.root / relative_path
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > max_bytes:
                    continue
            except OSError:
                continue
            text = self.read_text(relative_path, max_bytes=max_bytes)
            if text:
                yield relative_path, text
