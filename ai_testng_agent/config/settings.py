"""
settings.py — Central configuration for the AI TestNG Agent.
Loads from environment variables or .env file.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── TFS / Azure DevOps ──────────────────────────────────────────────────────
TFS_ORG_URL: str = os.getenv("TFS_ORG_URL", "")          # e.g. https://dev.azure.com/myorg
TFS_PROJECT: str = os.getenv("TFS_PROJECT", "")           # e.g. MyProject
TFS_PAT: str = os.getenv("TFS_PAT", "")                   # Personal Access Token
TFS_API_VERSION: str = os.getenv("TFS_API_VERSION", "7.1")

# ── LLM ─────────────────────────────────────────────────────────────────────
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")   # openai | ollama | huggingface
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "codellama")
HF_API_TOKEN: str = os.getenv("HF_API_TOKEN", "")
HF_MODEL_ID: str = os.getenv("HF_MODEL_ID", "mistralai/Mistral-7B-Instruct-v0.2")

# ── Output ───────────────────────────────────────────────────────────────────
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "output/generated")

# ── Misc ─────────────────────────────────────────────────────────────────────
REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))
