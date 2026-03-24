"""
app.py — Streamlit UI for the AI TestNG + Selenium Script Generator.
Run with:  streamlit run app.py
"""

import sys
import os

# Ensure project root is on sys.path so all modules resolve correctly
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from pathlib import Path

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI TestNG Generator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for premium dark theme ─────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark gradient background */
    .stApp {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #0d1117 100%);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
        border-right: 1px solid #30363d;
    }

    /* Headers */
    h1 { color: #58a6ff !important; font-weight: 700 !important; }
    h2 { color: #c9d1d9 !important; font-weight: 600 !important; }
    h3 { color: #8b949e !important; font-weight: 500 !important; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 12px 16px;
    }

    /* Success / error boxes */
    .success-box {
        background: linear-gradient(135deg, #1a2a1a, #0d1a0d);
        border: 1px solid #238636;
        border-radius: 10px;
        padding: 16px;
        margin: 12px 0;
        color: #3fb950;
        font-weight: 500;
    }
    .error-box {
        background: linear-gradient(135deg, #2a1a1a, #1a0d0d);
        border: 1px solid #f85149;
        border-radius: 10px;
        padding: 16px;
        margin: 12px 0;
        color: #f85149;
        font-weight: 500;
    }
    .info-box {
        background: linear-gradient(135deg, #1a1e2a, #0d1117);
        border: 1px solid #388bfd;
        border-radius: 10px;
        padding: 16px;
        margin: 12px 0;
        color: #79c0ff;
    }

    /* Button glow */
    .stButton > button {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        font-size: 15px;
        padding: 10px 28px;
        transition: all 0.2s ease;
        box-shadow: 0 0 12px rgba(35,134,54,0.4);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 22px rgba(35,134,54,0.6);
    }

    /* Code block */
    .stCodeBlock {
        border-radius: 10px;
        border: 1px solid #30363d !important;
    }

    /* Step badge */
    .step-badge {
        display: inline-block;
        background: linear-gradient(135deg, #388bfd, #58a6ff);
        color: white;
        border-radius: 50%;
        width: 28px;
        height: 28px;
        text-align: center;
        line-height: 28px;
        font-weight: 700;
        font-size: 13px;
        margin-right: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Session state initialisation ──────────────────────────────────────────────
defaults = {
    "org_url": "",
    "pat": "",
    "project": "",
    "provider": "OpenAI (GPT-4o)",
    "api_key": "",
    "ollama_url": "http://localhost:11434",
    "ollama_model": "codellama",
    "hf_token": "",
    "hf_model": "mistralai/Mistral-7B-Instruct-v0.2",
    "tc_ids_input": "",
    "include_data_driven": True,
    "include_reports": False,
    "include_retry": False,
    "results": [],
    "last_run_ids": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.divider()

    st.markdown("### 🔗 Azure DevOps / TFS")
    st.session_state.org_url = st.text_input(
        "Organization URL",
        value=st.session_state.org_url,
        placeholder="https://dev.azure.com/your-org",
        key="si_org_url",
    )
    st.session_state.project = st.text_input(
        "Project Name",
        value=st.session_state.project,
        placeholder="MyProject",
        key="si_project",
    )
    st.session_state.pat = st.text_input(
        "Personal Access Token (PAT)",
        value=st.session_state.pat,
        type="password",
        key="si_pat",
    )

    st.divider()
    st.markdown("### 🧠 LLM Provider")
    provider_options = [
        "OpenAI (GPT-4o)",
        "OpenAI (GPT-3.5-turbo)",
        "Ollama / Local (CodeLlama)",
        "Hugging Face",
    ]
    st.session_state.provider = st.selectbox(
        "Model",
        options=provider_options,
        index=provider_options.index(st.session_state.provider)
        if st.session_state.provider in provider_options
        else 0,
        key="si_provider",
    )

    selected = st.session_state.provider
    if selected.startswith("OpenAI"):
        st.session_state.api_key = st.text_input(
            "OpenAI API Key",
            value=st.session_state.api_key,
            type="password",
            key="si_api_key",
        )
    elif selected.startswith("Ollama"):
        st.session_state.ollama_url = st.text_input(
            "Ollama Base URL",
            value=st.session_state.ollama_url,
            key="si_ollama_url",
        )
        st.session_state.ollama_model = st.text_input(
            "Model Name",
            value=st.session_state.ollama_model,
            key="si_ollama_model",
        )
    else:  # Hugging Face
        st.session_state.hf_token = st.text_input(
            "HF API Token",
            value=st.session_state.hf_token,
            type="password",
            key="si_hf_token",
        )
        st.session_state.hf_model = st.text_input(
            "Model ID",
            value=st.session_state.hf_model,
            key="si_hf_model",
        )

    st.divider()
    st.markdown("### ℹ️ About")
    st.caption(
        "AI-powered TestNG + Selenium script generator. "
        "Reads TFS test cases, analyses your Java POM classes, "
        "and writes production-ready Java test classes."
    )


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown(
    "<h1>🤖 AI TestNG + Selenium Script Generator</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='color:#8b949e;font-size:16px;margin-top:-8px;'>"
    "Automatically generate <strong style='color:#58a6ff;'>production-ready</strong> "
    "TestNG Selenium Java test scripts from your TFS test cases.</p>",
    unsafe_allow_html=True,
)
st.divider()

# ── Input section ─────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown("### <span class='step-badge'>1</span> Test Case IDs", unsafe_allow_html=True)
    st.session_state.tc_ids_input = st.text_input(
        "Enter TFS Test Case IDs (comma-separated)",
        value=st.session_state.tc_ids_input,
        placeholder="e.g.  12345, 12346, 12347",
        key="main_tc_ids",
    )

with col_right:
    st.markdown("### <span class='step-badge'>2</span> Java Project ZIP", unsafe_allow_html=True)
    uploaded_zip = st.file_uploader(
        "Upload Java Project ZIP",
        type=["zip"],
        key="main_zip_upload",
        help="ZIP your Maven/Gradle Java project so the agent can extract POM classes and locators.",
    )

st.markdown("### <span class='step-badge'>3</span> Generation Options", unsafe_allow_html=True)
opt_col1, opt_col2, opt_col3 = st.columns(3)
with opt_col1:
    st.session_state.include_data_driven = st.checkbox(
        "📊 Add @DataProvider (data-driven)",
        value=st.session_state.include_data_driven,
        key="opt_dd",
    )
with opt_col2:
    st.session_state.include_reports = st.checkbox(
        "📋 Add ExtentReports + Log4j2",
        value=st.session_state.include_reports,
        key="opt_rpt",
    )
with opt_col3:
    st.session_state.include_retry = st.checkbox(
        "🔄 Add Retry Logic (IRetryAnalyzer)",
        value=st.session_state.include_retry,
        key="opt_retry",
    )

st.divider()

# ── Generate button ───────────────────────────────────────────────────────────
_, btn_col, _ = st.columns([2, 1, 2])
with btn_col:
    generate_clicked = st.button("⚡ Generate Scripts", use_container_width=True)

# ── Validation & execution ────────────────────────────────────────────────────
if generate_clicked:
    errors = []

    # Validate test case IDs
    raw_ids = st.session_state.tc_ids_input.strip()
    if not raw_ids:
        errors.append("Please enter at least one TFS Test Case ID.")

    tc_ids: list[int] = []
    if raw_ids:
        for part in raw_ids.split(","):
            part = part.strip()
            if part.isdigit():
                tc_ids.append(int(part))
            elif part:
                errors.append(f"'{part}' is not a valid integer test case ID.")

    # Validate ZIP
    if uploaded_zip is None:
        errors.append("Please upload the Java project ZIP file.")

    # Validate credentials
    if not st.session_state.org_url:
        errors.append("Azure DevOps Organization URL is required in the sidebar.")
    if not st.session_state.pat:
        errors.append("Personal Access Token (PAT) is required in the sidebar.")
    if not st.session_state.project:
        errors.append("Project Name is required in the sidebar.")

    selected_provider = st.session_state.provider
    if selected_provider.startswith("OpenAI") and not st.session_state.api_key:
        errors.append("OpenAI API Key is required for the selected provider.")

    if errors:
        for err in errors:
            st.markdown(f"<div class='error-box'>❌ {err}</div>", unsafe_allow_html=True)
    else:
        # ── Build config dict ──────────────────────────────────────────────
        provider_map = {
            "OpenAI (GPT-4o)": ("openai", "gpt-4o"),
            "OpenAI (GPT-3.5-turbo)": ("openai", "gpt-3.5-turbo"),
            "Ollama / Local (CodeLlama)": ("ollama", st.session_state.ollama_model),
            "Hugging Face": ("huggingface", st.session_state.hf_model),
        }
        provider_key, model_name = provider_map[selected_provider]

        run_config = {
            "org_url": st.session_state.org_url,
            "project": st.session_state.project,
            "pat": st.session_state.pat,
            "provider": provider_key,
            "api_key": st.session_state.api_key,
            "model": model_name,
            "ollama_base_url": st.session_state.ollama_url,
            "hf_token": st.session_state.hf_token,
            "include_data_driven": st.session_state.include_data_driven,
            "include_reports": st.session_state.include_reports,
            "include_retry": st.session_state.include_retry,
            "output_dir": str(Path(__file__).parent / "output" / "generated"),
        }

        zip_bytes = uploaded_zip.read()

        with st.spinner("🔄 Fetching test cases and analysing codebase — please wait…"):
            # Import here to avoid import errors if deps missing at startup
            try:
                from pipeline import run_pipeline
                results = run_pipeline(tc_ids, zip_bytes, run_config)
                st.session_state.results = results
                st.session_state.last_run_ids = tc_ids
            except ImportError as ie:
                st.error(f"Dependency missing: {ie}. Run: pip install -r requirements.txt")
                st.session_state.results = []
            except Exception as ex:  # noqa: BLE001
                st.error(f"Pipeline error: {ex}")
                st.session_state.results = []

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.results:
    results = st.session_state.results
    success_count = sum(1 for r in results if r.success)
    fail_count = len(results) - success_count

    st.divider()
    st.markdown("## 📦 Generation Results")

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Requested", len(results))
    m2.metric("✅ Generated", success_count)
    m3.metric("❌ Failed", fail_count)

    for res in results:
        with st.expander(
            f"{'✅' if res.success else '❌'}  Test Case #{res.test_case_id}",
            expanded=res.success,
        ):
            if res.error:
                st.markdown(
                    f"<div class='error-box'>❌ Error: {res.error}</div>",
                    unsafe_allow_html=True,
                )

            if res.java_code:
                st.markdown("#### 📄 Generated Java Test Class")
                st.code(res.java_code, language="java")

                col_dl, col_path = st.columns([1, 2])
                with col_dl:
                    st.download_button(
                        label="⬇️ Download .java File",
                        data=res.java_code.encode("utf-8"),
                        file_name=Path(res.file_path).name if res.file_path else f"TestCase_{res.test_case_id}Test.java",
                        mime="text/x-java-source",
                        key=f"dl_{res.test_case_id}",
                    )
                if res.file_path:
                    with col_path:
                        st.caption(f"📁 Saved to: `{res.file_path}`")

            if res.pom_context:
                with st.expander("🔍 Extracted POM Context", expanded=False):
                    st.code(res.pom_context, language="text")
