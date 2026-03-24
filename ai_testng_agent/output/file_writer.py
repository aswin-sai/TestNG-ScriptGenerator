"""
file_writer.py — Saves generated Java test class source to disk.
"""

import os
import re
from datetime import datetime
from pathlib import Path

from config.settings import OUTPUT_DIR


def _sanitize_class_name(title: str) -> str:
    """
    Convert a TFS test case title to a valid Java CamelCase class name.
    e.g. "Login with valid credentials" → "LoginWithValidCredentials"
    """
    words = re.split(r"[\s\-_/\\]+", title)
    camel = "".join(w.capitalize() for w in words if w.isalnum() or w)
    # Ensure starts with a letter
    camel = re.sub(r"^[^A-Za-z]+", "", camel) or "GeneratedTest"
    return camel + "Test"


def save(
    java_code: str,
    test_case_title: str,
    output_dir: str | Path = OUTPUT_DIR,
    add_timestamp: bool = False,
) -> str:
    """
    Write *java_code* to a .java file inside *output_dir*.

    Args:
        java_code:        The complete Java source to save.
        test_case_title:  TFS test case title used to derive the file name.
        output_dir:       Directory where the file will be saved.
        add_timestamp:    If True, append a timestamp to avoid overwrites.

    Returns:
        Absolute path of the saved file.

    Raises:
        ValueError: If java_code is empty.
        IOError:    If the file cannot be written.
    """
    if not java_code or not java_code.strip():
        raise ValueError("java_code is empty — nothing to save.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    class_name = _sanitize_class_name(test_case_title)
    if add_timestamp:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{class_name}_{ts}.java"
    else:
        file_name = f"{class_name}.java"

    file_path = output_dir / file_name
    file_path.write_text(java_code, encoding="utf-8")
    return str(file_path.resolve())
