"""
testng_parser.py — Extract the raw source of the "best" existing TestNG test class
to use as a pattern reference in the LLM prompt.
"""

from pathlib import Path

from analyzer.java_reader import collect_java_files, read_java_file
from analyzer.locator_extractor import _is_testng_class  # reuse helper


def get_representative_test_pattern(root: str | Path, max_lines: int = 120) -> str:
    """
    Return the source of the most feature-rich TestNG test class found under *root*.

    Heuristic: prefer files that contain both @BeforeClass and @AfterClass
    and have the most @Test annotations.  Falls back to the first TestNG file found.

    Args:
        root:      Java source root.
        max_lines: Truncate the returned source at this many lines to keep the
                   prompt concise.

    Returns:
        A (possibly truncated) Java source string, or an empty string if none found.
    """
    best_source = ""
    best_score = -1

    for java_file in collect_java_files(root):
        source = read_java_file(java_file)
        if not _is_testng_class(source):
            continue

        score = source.count("@Test")
        if "@BeforeClass" in source:
            score += 5
        if "@AfterClass" in source:
            score += 5
        if score > best_score:
            best_score = score
            best_source = source

    if not best_source:
        return ""

    lines = best_source.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"// ... (truncated at {max_lines} lines for brevity)"]
    return "\n".join(lines)
