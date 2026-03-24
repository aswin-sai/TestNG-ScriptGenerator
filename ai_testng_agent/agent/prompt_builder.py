"""
prompt_builder.py — Assembles the final LLM prompt from TFS test case data
and Java codebase context.
"""

from tfs_client.tfs_api import TestCase
from analyzer.locator_extractor import PomSummary, to_prompt_string


# ── Core generation prompt ────────────────────────────────────────────────────

CORE_PROMPT_TEMPLATE = """\
You are an expert QA automation engineer specializing in Java, Selenium WebDriver, and TestNG.

I will give you:
1. A TFS test case (title, numbered steps, expected results)
2. A summary of the existing Java project's Page Object Model classes and available locators
3. The existing TestNG test class pattern used in the project

Your task is to generate a COMPLETE, PRODUCTION-READY TestNG test class in Java that:
- Uses the package com.company.tests (match the project structure)
- Implements every test step from the TFS test case as clear, commented code within @Test method(s)
- Uses ONLY the Page Object classes and locator fields already listed in the project context — do NOT invent new locators
- Follows the exact same class structure and naming conventions as the existing TestNG tests shown
- Includes @BeforeClass to initialize ChromeDriver (via WebDriverManager) and @AfterClass to quit it
- Uses explicit waits (WebDriverWait) instead of Thread.sleep — never use Thread.sleep
- Adds meaningful assertion messages to every Assert statement (e.g. Assert.assertEquals(actual, expected, "Login failed: …"))
- Includes JavaDoc on the class and on each @Test method describing what is being tested
- Handles the happy path AND at least one negative/edge-case if implied by the test steps
- Imports only what is actually used; do NOT include unused imports

Output ONLY the complete Java class code, starting from the package declaration.
Do NOT include any explanation, prose, or markdown fences outside the code.

--- TFS TEST CASE ---
ID    : {test_case_id}
Title : {test_case_title}
Description: {description}

Steps:
{steps_text}

--- PROJECT CONTEXT (POM Classes and Locators) ---
{pom_context}

--- EXISTING TESTNG PATTERN ---
{existing_test_pattern}
"""


# ── Optional refinement prompts (returned as ordered strings) ─────────────────

DATA_DRIVEN_PROMPT = """\
Refactor the generated TestNG test class to be data-driven using TestNG @DataProvider.
Create a @DataProvider method that supplies at least 3 sets of test data (valid, invalid, boundary).
Keep all existing structure, assertions, and WebDriverWait usage intact.
Output ONLY the updated complete Java class, starting from the package declaration.
"""

EXTENT_REPORTS_PROMPT = """\
Add the following to the generated TestNG test class:
1. Log4j2 logging statements at the start and end of each test step
2. ExtentReports annotations (@Step, @Description) on each @Test method
3. A screenshot capture in an @AfterMethod that runs only when the test fails,
   saving screenshots to test-output/screenshots/<testName>_<timestamp>.png
Output ONLY the updated complete Java class, starting from the package declaration.
"""

RETRY_PROMPT = """\
Add a TestNG IRetryAnalyzer implementation (inner class RetryAnalyzer) to the test class.
The retry count should default to 2 but be configurable by the retryCount system property.
Annotate every @Test method with  retryAnalyzer = RetryAnalyzer.class.
Output ONLY the updated complete Java class, starting from the package declaration.
"""

POM_REFACTOR_PROMPT = """\
Refactor the test class so that ALL Selenium interactions (findElement, click, sendKeys, getText, etc.)
are delegated to Page Object class methods.  The test class must NOT contain any direct
driver.findElement() calls — use only high-level methods from the POM classes.
Output ONLY the updated complete Java class, starting from the package declaration.
"""


# ── Public builders ───────────────────────────────────────────────────────────

def build(
    test_case: TestCase,
    pom_summary: PomSummary,
    existing_pattern: str = "",
) -> str:
    """
    Build the core LLM prompt from a TestCase and PomSummary.

    Args:
        test_case:        Parsed TFS test case dataclass.
        pom_summary:      Extracted POM and TestNG context from the Java project.
        existing_pattern: Raw source of a representative existing TestNG test class.

    Returns:
        Fully assembled prompt string ready to send to the LLM.
    """
    # Format steps as numbered list
    if test_case.steps:
        steps_lines = []
        for step in test_case.steps:
            steps_lines.append(f"  {step.step_num}. Action   : {step.action}")
            if step.expected:
                steps_lines.append(f"     Expected : {step.expected}")
        steps_text = "\n".join(steps_lines)
    else:
        steps_text = "  (No steps provided — generate a sensible smoke test based on the title)"

    pom_context = to_prompt_string(pom_summary) if pom_summary else "(No POM context available)"
    pattern_text = existing_pattern if existing_pattern else "(No existing test pattern available)"

    return CORE_PROMPT_TEMPLATE.format(
        test_case_id=test_case.id,
        test_case_title=test_case.title,
        description=test_case.description or "(none)",
        steps_text=steps_text,
        pom_context=pom_context,
        existing_test_pattern=pattern_text,
    )


def build_refinement_prompts(
    include_data_driven: bool = True,
    include_reports: bool = False,
    include_retry: bool = False,
    include_pom_refactor: bool = False,
) -> list[str]:
    """
    Return the ordered list of iterative refinement prompts selected by the user.
    """
    prompts: list[str] = []
    if include_data_driven:
        prompts.append(DATA_DRIVEN_PROMPT)
    if include_pom_refactor:
        prompts.append(POM_REFACTOR_PROMPT)
    if include_reports:
        prompts.append(EXTENT_REPORTS_PROMPT)
    if include_retry:
        prompts.append(RETRY_PROMPT)
    return prompts
