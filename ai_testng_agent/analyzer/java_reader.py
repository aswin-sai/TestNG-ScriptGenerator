"""
java_reader.py — Walk a Java source tree and return all .java file paths.
"""

import os
from pathlib import Path


def collect_java_files(root: str | Path) -> list[Path]:
    """
    Recursively collect all .java files under *root*.

    Args:
        root: Folder path that may contain Java source files at any depth.

    Returns:
        Sorted list of absolute Path objects for every .java file found.

    Raises:
        FileNotFoundError: If *root* does not exist or is not a directory.
    """
    root = Path(root)
    if not root.is_dir():
        raise FileNotFoundError(f"Java source root not found or is not a directory: {root}")

    java_files = sorted(root.rglob("*.java"))
    return java_files


def read_java_file(path: str | Path) -> str:
    """
    Read and return the text content of a single .java file.
    Tries UTF-8 first, falls back to latin-1 to handle any encoding quirks.
    """
    path = Path(path)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")
