# AI TestNG Selenium Script Generator

An AI-powered Python agent that reads TFS/Azure DevOps test cases and generates
**production-ready TestNG + Selenium Java test scripts** using GPT-4o, CodeLlama (local),
or Hugging Face models.

---

## 🗂 Project Structure

```
ai_testng_agent/
├── app.py                          # Streamlit UI entry point
├── pipeline.py                     # End-to-end integration pipeline
├── requirements.txt
├── .env.example                    # Copy to .env and fill in credentials
├── config/
│   └── settings.py                 # All config / env-var loading
├── tfs_client/
│   └── tfs_api.py                  # Azure DevOps REST API client
├── analyzer/
│   ├── java_reader.py              # Walk & read .java files
│   ├── locator_extractor.py        # Extract @FindBy locators & POM classes
│   └── testng_parser.py            # Pick best existing TestNG test as pattern
├── agent/
│   ├── prompt_builder.py           # Assemble the LLM prompt
│   └── script_generator.py         # Call LLM, return Java code
├── output/
│   ├── file_writer.py              # Save .java files to disk
│   └── generated/                  # ← generated test classes go here
├── utils/
│   └── zip_utils.py                # ZIP upload handling
└── sample_project/                 # Sample Java POM project for local testing
    └── src/main/java/com/example/
        ├── pages/LoginPage.java
        └── tests/LoginTest.java
```

---

## 🚀 Quick Start

### 1. Install Python dependencies
```bash
cd ai_testng_agent
pip install -r requirements.txt
```

### 2. Configure credentials
```bash
cp .env.example .env
# Edit .env with your Azure DevOps URL, PAT, and OpenAI key
```

### 3. Run the Streamlit UI
```bash
streamlit run app.py
```

---

## 🔧 Configuration

| Variable | Description |
|---|---|
| `TFS_ORG_URL` | `https://dev.azure.com/your-org` |
| `TFS_PROJECT` | Azure DevOps project name |
| `TFS_PAT` | Personal Access Token with Read access to Test Plans |
| `LLM_PROVIDER` | `openai` \| `ollama` \| `huggingface` |
| `OPENAI_API_KEY` | Required when using OpenAI |
| `OPENAI_MODEL` | Default: `gpt-4o` |
| `OLLAMA_BASE_URL` | Default: `http://localhost:11434` |
| `OUTPUT_DIR` | Where to save generated `.java` files |

---

## 📦 Usage (UI)

1. Fill in the **sidebar** with your Azure DevOps URL, PAT, project, and LLM credentials.
2. Enter **TFS Test Case IDs** (comma-separated).
3. Upload your **Java project ZIP** (the agent extracts POM classes and locators from it).
4. Choose **generation options** (DataProvider, ExtentReports, RetryAnalyzer).
5. Click **⚡ Generate Scripts**.
6. Download the generated `.java` file or copy from `output/generated/`.

---

## 🤖 LLM Providers

| Provider | Notes |
|---|---|
| **OpenAI GPT-4o** | Best quality; requires API key |
| **OpenAI GPT-3.5-turbo** | Faster & cheaper |
| **Ollama (local)** | Privacy-friendly; run `ollama serve` first |
| **Hugging Face** | Free tier available; quality varies by model |

---

## 📋 Maven Output Framework

Generated test classes target the Maven framework in `selenium-testng-framework/`.
See that sub-project's `README.md` for build & run instructions.

---

## 🛡️ Security Notes

- **Never commit `.env`** — it is in `.gitignore`.
- Store your PAT with the minimum required scope: **Work Items (Read)** + **Test Plans (Read)**.
