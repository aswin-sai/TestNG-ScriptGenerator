"""
zip_utils.py — Utilities for handling ZIP uploads in the Streamlit UI.
"""

import io
import shutil
import tempfile
import zipfile
from pathlib import Path


def extract_zip(zip_bytes: bytes, dest_dir: str | Path | None = None) -> Path:
    """
    Extract a ZIP archive from raw bytes into a temporary (or specified) directory.

    Args:
        zip_bytes: Raw bytes of the uploaded .zip file.
        dest_dir:  Optional destination path. If None, a system temp dir is used.

    Returns:
        Path to the directory where the ZIP was extracted.

    Raises:
        ValueError: If the bytes are not a valid ZIP archive.
        RuntimeError: If extraction fails.
    """
    if not zipfile.is_zipfile(io.BytesIO(zip_bytes)):
        raise ValueError("Uploaded file is not a valid ZIP archive.")

    if dest_dir is None:
        dest_dir = Path(tempfile.mkdtemp(prefix="ai_testng_"))
    else:
        dest_dir = Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zf.extractall(dest_dir)
    except Exception as exc:
        raise RuntimeError(f"ZIP extraction failed: {exc}") from exc

    return dest_dir


def cleanup_temp_dir(path: str | Path) -> None:
    """Remove a temporary extraction directory and all its contents."""
    try:
        shutil.rmtree(path, ignore_errors=True)
    except Exception:  # noqa: BLE001
        pass  # best-effort cleanup


def find_java_root(extracted_root: Path) -> Path:
    """
    Heuristic: if the ZIP contains a single top-level folder, descend into it
    (common when zipping a project folder). Otherwise return the root itself.
    """
    children = list(extracted_root.iterdir())
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return extracted_root
