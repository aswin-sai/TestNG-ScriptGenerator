# AI Agent for TestNG Selenium Test Script Generation — Project Prompt Guide

> **Purpose:** This document defines all the structured prompts you need to use with Claude (or any LLM) to build an AI Agent that auto-generates **TestNG + Selenium Java automation scripts** from TFS test cases and your codebase context.

---

## 1. Technology Stack Decision

### Prompt 1 — Stack Selection
```
You are a senior automation architect. I am building an AI agent that:
- Reads test cases from TFS (Azure DevOps) via REST API
- Analyzes an existing Java web application codebase to understand page elements and business flows
- Uses an LLM to generate TestNG + Selenium Java test scripts
- Has a simple UI (Streamlit or Flask) for user interaction

Recommend the best technology stack for:
1. Backend language (Python preferred for LLM orchestration)
2. LLM framework (LangChain, direct API, LlamaIndex, etc.)
3. Java integration approach (should the output be pure Java, or can the agent generate and compile it?)
4. TFS/Azure DevOps API client
5. UI framework

Output a concise comparison table with tradeoffs for each option, then give your final recommended stack with justification.
```

---

## 2. Project Structure

### Prompt 2 — Full Project Scaffold
```
You are a senior software architect. Design the complete folder and file structure for a Python-based AI agent that generates TestNG + Selenium Java test scripts. The project must include:

1. A Streamlit (or Flask) UI where users input:
   - TFS Test Case IDs (comma-separated)
   - Upload or path to the Java project codebase (ZIP or folder)
   - LLM model selection (OpenAI GPT-4 / local Ollama / Hugging Face)
2. A TFS API client module to fetch test case details (title, steps, expected results)
3. A Java codebase analyzer module that extracts:
   - Page Object class names and locators (By.id, By.xpath, By.css, etc.)
   - WebDriver method names (click, sendKeys, getText, etc.)
   - Existing TestNG test class patterns
4. A prompt builder that assembles context from (2) and (3)
5. An LLM caller module that sends the prompt and returns the generated Java test script
6. An output handler that saves the test class as a .java file
7. A config module for API keys, base URLs, and model settings

Output the complete folder tree using ASCII art, with a one-line description for each file.
```

**Expected Output Structure:**
```
ai_testng_agent/
├── app.py                        # Streamlit UI entrypoint
├── config/
│   └── settings.py               # API keys, TFS URL, LLM model config
├── tfs_client/
│   └── tfs_api.py                # TFS REST API calls (fetch test cases)
├── analyzer/
│   ├── java_reader.py            # Read .java files from uploaded project
│   ├── locator_extractor.py      # Extract Selenium locators and POM classes
│   └── testng_parser.py          # Parse existing TestNG test patterns
├── agent/
│   ├── prompt_builder.py         # Build the final LLM prompt
│   └── script_generator.py       # Call LLM and return Java test script
├── output/
│   └── file_writer.py            # Save generated .java test classes
├── utils/
│   └── zip_utils.py              # Handle ZIP uploads, extract files
├── sample_project/               # Sample Java project for local testing
├── requirements.txt
└── README.md
```

---

## 3. TFS Integration

### Prompt 3 — TFS API Client
```
You are a senior Python developer. Write a Python module `tfs_api.py` that:
1. Authenticates to Azure DevOps / TFS using a Personal Access Token (PAT)
2. Fetches a test case by ID using the Azure DevOps REST API
3. Extracts from the response:
   - Test case title
   - Test steps (Action + Expected Result for each step)
   - Any attached requirements or description
4. Returns a structured Python dict or dataclass with these fields:
   {
     "id": int,
     "title": str,
     "steps": [{"step_num": int, "action": str, "expected": str}],
     "description": str
   }
5. Handles errors gracefully (invalid ID, unauthorized, network timeout)

Use the `requests` library. Include inline comments and a usage example at the bottom.
Base URL format: https://dev.azure.com/{organization}/{project}/_apis/test/cases/{testCaseId}?api-version=7.1
```

---

## 4. Java Codebase Analyzer

### Prompt 4 — Locator and POM Extractor
```
You are a senior Python developer with expertise in Java code analysis. Write a Python module `locator_extractor.py` that:

1. Accepts a root folder path containing Java source files (.java)
2. Scans all .java files recursively
3. For each file, detects if it is a Page Object Model (POM) class by looking for:
   - Class-level WebDriver field declarations
   - @FindBy annotations
   - PageFactory.initElements usage
4. Extracts from POM classes:
   - Class name
   - Each @FindBy locator: (field name, strategy, value) e.g. ("usernameField", "id", "username")
   - Any public methods that use these locators (method name + simple description)
5. Scans all TestNG test classes (annotated with @Test) for:
   - Class name
   - Existing test method names
   - Any setup (@BeforeClass/@BeforeMethod) or teardown patterns
6. Returns a structured summary dict containing all extracted POM classes and test class info

Use Python's `re` module for regex parsing. Do NOT use external Java parsers. 
Output the structured summary as a Python dict and also as a formatted string for use in LLM prompts.
```

---

## 5. Prompt Engineering

### Prompt 5 — Core LLM Prompt Template (Most Important)
```
You are an expert QA automation engineer specializing in Java, Selenium WebDriver, and TestNG.

I will give you:
1. A TFS test case (title, numbered steps, expected results)
2. A summary of the existing Java project's Page Object Model classes and available locators
3. The existing TestNG test class patterns being used in the project

Your task is to generate a complete, production-ready TestNG test class in Java that:
- Implements every test step from the TFS test case as a TestNG @Test method or as ordered steps within one @Test method
- Uses ONLY the Page Object classes and locator fields already listed in the project context (do NOT invent new locators)
- Follows the exact same class structure and naming conventions as the existing TestNG tests in the project
- Includes @BeforeClass to initialize WebDriver and @AfterClass to quit it, matching the project pattern
- Uses explicit waits (WebDriverWait) instead of Thread.sleep
- Adds meaningful assertion messages to each Assert statement
- Includes JavaDoc comments on the class and test method explaining what is being tested
- Handles the happy path AND at least one negative/edge case if implied by the test case steps

Output ONLY the complete Java class code, starting from package declaration. No explanation outside the code block.

--- TFS TEST CASE ---
{test_case_content}

--- PROJECT CONTEXT (POM Classes and Locators) ---
{pom_context}

--- EXISTING TESTNG PATTERN ---
{existing_test_pattern}
```

### Prompt 6 — Iterative Refinement Prompts
After the initial script is generated, use these follow-up prompts in sequence:

**Step 1 — Add Data-Driven Support:**
```
Refactor the generated TestNG test class to be data-driven using TestNG @DataProvider.
Create a @DataProvider method that supplies at least 3 sets of test data (valid, invalid, boundary).
Keep all existing structure, assertions, and WebDriverWait usage intact.
Output only the updated Java class.
```

**Step 2 — Add Page Object Refactoring (if missing):**
```
Refactor the test class so that ALL Selenium interactions are delegated to the Page Object classes.
The test class should call only high-level methods on Page Object instances.
No driver.findElement() calls should exist directly in the test class.
Output only the updated Java class.
```

**Step 3 — Add Reporting & Logging:**
```
Add the following to the generated TestNG test class:
1. Log4j2 (or SLF4J) logging statements at the start and end of each test step
2. Extent Reports or Allure annotations (@Step, @Description) on each method
3. A screenshot capture in the @AfterMethod that runs only when a test fails, saving to /test-output/screenshots/
Output only the updated Java class.
```

**Step 4 — Add Retry Logic:**
```
Add a TestNG IRetryAnalyzer implementation to the test class.
The retry count should be configurable via testng.xml.
Annotate the @Test methods with retryAnalyzer = RetryAnalyzer.class.
Output only the updated Java class.
```

---

## 6. Maven Project Structure for Generated Tests

### Prompt 7 — Full Maven Project Scaffold
```
You are a Java architect. Generate the complete Maven project structure for a TestNG + Selenium automation framework that the AI agent will output test classes into. The framework must include:

1. Maven pom.xml with dependencies:
   - Selenium Java (4.x)
   - TestNG (7.x)
   - WebDriverManager (for browser driver auto-management)
   - Log4j2
   - ExtentReports (or Allure)
   - Apache POI (for Excel data-driven testing, optional)
2. Base test class (BaseTest.java):
   - @BeforeClass: sets up ChromeDriver using WebDriverManager, configures implicit/explicit wait
   - @AfterClass: quits WebDriver
   - Utility method: takeScreenshot(String testName)
3. Page Object base class (BasePage.java):
   - Constructor accepting WebDriver
   - Protected WebDriverWait field
   - Protected helper methods: click(By), sendKeys(By, String), getText(By), isDisplayed(By)
4. A sample generated test class (LoginTest.java) showing the pattern
5. testng.xml with suite and test groupings
6. log4j2.xml or log4j2.properties configuration
7. .gitignore for Java/Maven projects

Output the full folder tree, then provide the COMPLETE code for pom.xml, BaseTest.java, BasePage.java, and testng.xml.
```

**Expected Maven Structure:**
```
selenium-testng-framework/
├── pom.xml
├── testng.xml
├── src/
│   ├── main/
│   │   └── java/
│   │       └── com/company/framework/
│   │           ├── base/
│   │           │   ├── BaseTest.java
│   │           │   └── BasePage.java
│   │           └── utils/
│   │               ├── DriverFactory.java
│   │               └── ScreenshotUtil.java
│   └── test/
│       └── java/
│           └── com/company/tests/
│               └── LoginTest.java       # sample AI-generated test
├── resources/
│   ├── log4j2.xml
│   └── config.properties
├── test-output/
│   └── screenshots/
└── README.md
```

---

## 7. Streamlit UI

### Prompt 8 — Streamlit App UI
```
You are a Python developer. Build the complete Streamlit UI (`app.py`) for an AI-powered TestNG + Selenium test script generator. The UI must have:

1. Sidebar with configuration:
   - TFS Organization URL (text input)
   - TFS Personal Access Token (password input, masked)
   - Project name (text input)
   - LLM selection (dropdown: GPT-4, GPT-3.5, Ollama/Local, Hugging Face)
   - Model API key (password input, shown only if GPT-4/3.5 selected)
2. Main area:
   - Section title: "Generate TestNG Selenium Test Script"
   - Text input: "Enter TFS Test Case IDs (comma-separated)"
   - File uploader: "Upload Java Project ZIP" (accepts .zip files only)
   - Checkbox: "Include data-driven @DataProvider" (default: checked)
   - Checkbox: "Include ExtentReports annotations" (default: unchecked)
   - Button: "Generate Script"
3. After clicking Generate:
   - Show a spinner ("Fetching test cases and analyzing codebase...")
   - Display the generated Java code in a st.code block with language="java"
   - Show a "Download .java File" button using st.download_button
   - Show a collapsible section (st.expander) "Extracted POM Context" showing what the agent found
4. Error handling: show st.error() messages for invalid IDs, API failures, or no POM classes found

Use session_state to preserve inputs across reruns. Include all imports.
```

---

## 8. End-to-End Flow Summary

### Prompt 9 — Full Integration Wiring
```
You are a senior Python engineer. Write the integration layer that connects all modules of the AI TestNG agent into a single pipeline. The pipeline function should:

1. Accept inputs: tfs_test_case_ids (list[int]), java_project_zip (bytes), config (dict)
2. Step 1: For each test case ID, call tfs_api.fetch_test_case(id) → returns TestCase dataclass
3. Step 2: Extract the ZIP to a temp folder, call locator_extractor.extract(folder) → returns POmSummary
4. Step 3: Call prompt_builder.build(test_case, pom_summary, existing_pattern) → returns str prompt
5. Step 4: Call script_generator.generate(prompt, config) → returns str (Java code)
6. Step 5: Call file_writer.save(java_code, test_case.title) → returns saved file path
7. Return a result dict: {"test_case_id": id, "file_path": path, "java_code": code, "pom_context": summary}

Use Python dataclasses for TestCase and PomSummary. Include error propagation using try/except.
Output only the complete pipeline.py module with full inline comments.
```

---

## 9. Prompt Engineering Best Practices for This Use Case

| Practice | Guidance for TestNG Selenium Prompts |
|---|---|
| **Role assignment** | Always start with "You are an expert QA automation engineer specializing in Java, Selenium, TestNG" |
| **Language specificity** | Always say "Java" and "TestNG" — never leave it ambiguous |
| **Locator constraint** | Always tell the LLM to use ONLY locators from the provided POM context |
| **Output boundary** | Say "Output ONLY the Java class code. No explanation outside the code block." |
| **Pattern matching** | Always include an existing test class as a pattern reference so the LLM mirrors structure |
| **Iterative refinement** | Never try to get everything in one prompt — use 4-step refinement (see Prompt 6) |
| **Assertion quality** | Explicitly ask for meaningful assertion messages, not just `assertTrue(true)` |
| **Wait strategy** | Explicitly ban `Thread.sleep` and require `WebDriverWait` in every prompt |
| **TestNG annotations** | List required annotations explicitly: `@Test`, `@BeforeClass`, `@AfterClass`, `@DataProvider` |
| **Negative test cases** | Ask for at least one negative/edge case if the test steps imply one |

---

## 10. Required Dependencies

### Python (AI Agent — `requirements.txt`)
```
streamlit>=1.32.0
openai>=1.0.0
langchain>=0.1.0
langchain-openai
requests>=2.31.0
azure-devops>=7.1.0
python-dotenv
```

### Java/Maven (`pom.xml` key dependencies)
```xml
<!-- Selenium -->
<dependency>
  <groupId>org.seleniumhq.selenium</groupId>
  <artifactId>selenium-java</artifactId>
  <version>4.18.1</version>
</dependency>
<!-- TestNG -->
<dependency>
  <groupId>org.testng</groupId>
  <artifactId>testng</artifactId>
  <version>7.9.0</version>
  <scope>test</scope>
</dependency>
<!-- WebDriverManager -->
<dependency>
  <groupId>io.github.bonigarcia</groupId>
  <artifactId>webdrivermanager</artifactId>
  <version>5.7.0</version>
</dependency>
<!-- ExtentReports -->
<dependency>
  <groupId>com.aventstack</groupId>
  <artifactId>extentreports</artifactId>
  <version>5.1.1</version>
</dependency>
<!-- Log4j2 -->
<dependency>
  <groupId>org.apache.logging.log4j</groupId>
  <artifactId>log4j-core</artifactId>
  <version>2.23.0</version>
</dependency>
```

---

## 11. Claude Prompting Order (Recommended Sequence)

When prompting Claude to build this project, use this exact order:

1. **Prompt 1** → Confirm tech stack
2. **Prompt 2** → Generate full Python project folder structure
3. **Prompt 7** → Generate full Maven project folder structure + code
4. **Prompt 3** → Build `tfs_api.py`
5. **Prompt 4** → Build `locator_extractor.py`
6. **Prompt 8** → Build `app.py` (Streamlit UI)
7. **Prompt 9** → Build `pipeline.py` (integration layer)
8. **Prompt 5** → Finalize core LLM prompt template (insert into `prompt_builder.py`)
9. **Prompt 6** → Use iterative refinement prompts during live test generation