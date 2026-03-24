"""
locator_extractor.py — Regex-based extractor for Selenium Page Object Model (POM)
classes and TestNG test patterns from a Java source tree.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

from analyzer.java_reader import collect_java_files, read_java_file


# ── Data models ───────────────────────────────────────────────────────────────

@dataclass
class LocatorInfo:
    """A single @FindBy locator extracted from a POM class."""
    field_name: str
    strategy: str   # id | xpath | css | name | className | linkText | tagName
    value: str


@dataclass
class PomMethod:
    """A public method in a POM class that operates on WebElements."""
    name: str
    return_type: str
    params: str


@dataclass
class PomClass:
    """Full summary of a Page Object Model class."""
    class_name: str
    file_path: str
    locators: list[LocatorInfo] = field(default_factory=list)
    methods: list[PomMethod] = field(default_factory=list)


@dataclass
class TestClassInfo:
    """Summary of an existing TestNG test class."""
    class_name: str
    file_path: str
    test_methods: list[str] = field(default_factory=list)
    setup_methods: list[str] = field(default_factory=list)
    teardown_methods: list[str] = field(default_factory=list)


@dataclass
class PomSummary:
    """Top-level container returned to the pipeline."""
    pom_classes: list[PomClass] = field(default_factory=list)
    test_classes: list[TestClassInfo] = field(default_factory=list)


# ── Internal helpers ──────────────────────────────────────────────────────────

# Matches: @FindBy(how = How.ID, using = "someId")  OR  @FindBy(id = "someId")
_FINDBY_SHORTCUT = re.compile(
    r'@FindBy\s*\(\s*(\w+)\s*=\s*"([^"]+)"',
    re.IGNORECASE,
)
_FINDBY_HOW_USING = re.compile(
    r'@FindBy\s*\(.*?how\s*=\s*How\.(\w+).*?using\s*=\s*"([^"]+)"',
    re.IGNORECASE | re.DOTALL,
)

# Matches field declaration after @FindBy:  WebElement myField;  OR  List<WebElement> myFields;
_WEBELEMENT_FIELD = re.compile(
    r"(?:List<WebElement>|WebElement)\s+(\w+)\s*;",
    re.IGNORECASE,
)

# Matches public methods: public ReturnType methodName(params)
_PUBLIC_METHOD = re.compile(
    r"public\s+([\w<>\[\]]+)\s+(\w+)\s*\(([^)]*)\)\s*\{",
)

_CLASS_NAME_RE = re.compile(r"\bclass\s+(\w+)")
_TEST_METHOD_RE = re.compile(r"@Test\b.*?\bvoid\s+(\w+)\s*\(", re.DOTALL)
_BEFORE_RE = re.compile(r"@Before(?:Class|Method)\b.*?\bvoid\s+(\w+)\s*\(", re.DOTALL)
_AFTER_RE = re.compile(r"@After(?:Class|Method)\b.*?\bvoid\s+(\w+)\s*\(", re.DOTALL)

_IS_POM_RE = re.compile(
    r"PageFactory\.initElements|@FindBy|WebDriver\s+driver",
    re.IGNORECASE,
)
_IS_TESTNG_RE = re.compile(r"import\s+org\.testng\.", re.IGNORECASE)


def _is_pom_class(source: str) -> bool:
    return bool(_IS_POM_RE.search(source))


def _is_testng_class(source: str) -> bool:
    return bool(_IS_TESTNG_RE.search(source))


def _extract_class_name(source: str) -> str:
    m = _CLASS_NAME_RE.search(source)
    return m.group(1) if m else "Unknown"


def _extract_locators(source: str) -> list[LocatorInfo]:
    """
    Walk through the source pairing each @FindBy annotation with the field
    name that follows it.
    """
    locators: list[LocatorInfo] = []

    # Split into lines so we can look ahead for the field declaration
    lines = source.splitlines()
    for i, line in enumerate(lines):
        # Check for shortcut style:  @FindBy(id = "…")
        m_short = _FINDBY_SHORTCUT.search(line)
        m_how = _FINDBY_HOW_USING.search(line)

        if m_short:
            strategy, value = m_short.group(1), m_short.group(2)
        elif m_how:
            strategy, value = m_how.group(1), m_how.group(2)
        else:
            continue

        # Look ahead up to 5 lines for the WebElement declaration
        for j in range(i + 1, min(i + 6, len(lines))):
            fm = _WEBELEMENT_FIELD.search(lines[j])
            if fm:
                locators.append(
                    LocatorInfo(
                        field_name=fm.group(1),
                        strategy=strategy.lower(),
                        value=value,
                    )
                )
                break

    return locators


def _extract_methods(source: str) -> list[PomMethod]:
    methods = []
    for m in _PUBLIC_METHOD.finditer(source):
        ret, name, params = m.group(1), m.group(2), m.group(3).strip()
        # Skip constructor-like hits and well-known Object methods
        if name in {"class", "interface", "enum"}:
            continue
        methods.append(PomMethod(name=name, return_type=ret, params=params))
    return methods


def _extract_test_info(source: str, class_name: str, file_path: str) -> TestClassInfo:
    test_methods = [m.group(1) for m in _TEST_METHOD_RE.finditer(source)]
    setup_methods = [m.group(1) for m in _BEFORE_RE.finditer(source)]
    teardown_methods = [m.group(1) for m in _AFTER_RE.finditer(source)]
    return TestClassInfo(
        class_name=class_name,
        file_path=file_path,
        test_methods=test_methods,
        setup_methods=setup_methods,
        teardown_methods=teardown_methods,
    )


# ── Public API ────────────────────────────────────────────────────────────────

def extract(root: str | Path) -> PomSummary:
    """
    Recursively scan *root* for Java files and return a PomSummary.

    Args:
        root: Path to the Java project root (extracted from ZIP or direct folder).

    Returns:
        PomSummary with all POM classes and TestNG test class patterns found.
    """
    summary = PomSummary()

    for java_file in collect_java_files(root):
        source = read_java_file(java_file)
        class_name = _extract_class_name(source)
        fp = str(java_file)

        if _is_pom_class(source) and not _is_testng_class(source):
            # It's a Page Object class
            pom = PomClass(
                class_name=class_name,
                file_path=fp,
                locators=_extract_locators(source),
                methods=_extract_methods(source),
            )
            summary.pom_classes.append(pom)

        if _is_testng_class(source):
            # It's a TestNG test class (may also be a POM if it extends one)
            ti = _extract_test_info(source, class_name, fp)
            summary.test_classes.append(ti)

    return summary


def to_prompt_string(summary: PomSummary) -> str:
    """
    Render *summary* as a compact, human-readable string suitable for injecting
    into the LLM prompt as context.
    """
    lines: list[str] = []

    lines.append("=== PAGE OBJECT MODEL CLASSES ===")
    if not summary.pom_classes:
        lines.append("  (none found)")
    for pom in summary.pom_classes:
        lines.append(f"\n[POM] {pom.class_name}  ({pom.file_path})")
        if pom.locators:
            lines.append("  Locators:")
            for loc in pom.locators:
                lines.append(f"    • {loc.field_name}  → @FindBy({loc.strategy}=\"{loc.value}\")")
        if pom.methods:
            lines.append("  Public methods:")
            for meth in pom.methods:
                lines.append(f"    • {meth.return_type} {meth.name}({meth.params})")

    lines.append("\n=== EXISTING TESTNG TEST PATTERNS ===")
    if not summary.test_classes:
        lines.append("  (none found)")
    for tc in summary.test_classes:
        lines.append(f"\n[TEST] {tc.class_name}  ({tc.file_path})")
        if tc.setup_methods:
            lines.append(f"  @BeforeClass/Method : {', '.join(tc.setup_methods)}")
        if tc.teardown_methods:
            lines.append(f"  @AfterClass/Method  : {', '.join(tc.teardown_methods)}")
        if tc.test_methods:
            lines.append(f"  @Test methods       : {', '.join(tc.test_methods)}")

    return "\n".join(lines)
