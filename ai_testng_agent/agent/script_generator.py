"""
script_generator.py — Calls the configured LLM provider and returns generated Java code.
Supports OpenAI (GPT-4o / GPT-3.5), Ollama (local), and Hugging Face Inference API.
"""

import re
import requests
from config import settings


# ── Helpers ───────────────────────────────────────────────────────────────────

def _strip_markdown_fences(text: str) -> str:
    """
    Remove ```java … ``` or ``` … ``` fencing that some models add
    even when told not to.
    """
    text = re.sub(r"^```(?:java)?\s*\n", "", text.strip(), flags=re.IGNORECASE)
    text = re.sub(r"\n```\s*$", "", text.strip())
    return text.strip()


# ── Provider implementations ─────────────────────────────────────────────────

def _call_openai(prompt: str, api_key: str, model: str) -> str:
    """Call OpenAI Chat Completions API."""
    try:
        from openai import OpenAI  # type: ignore
    except ImportError as exc:
        raise ImportError("openai package is not installed. Run: pip install openai>=1.0.0") from exc

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=settings.LLM_TEMPERATURE,
        max_tokens=settings.LLM_MAX_TOKENS,
    )
    return response.choices[0].message.content or ""


def _call_ollama(prompt: str, model: str, base_url: str) -> str:
    """Call Ollama local inference server (POST /api/generate)."""
    url = f"{base_url.rstrip('/')}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": settings.LLM_TEMPERATURE,
            "num_predict": settings.LLM_MAX_TOKENS,
        },
    }
    resp = requests.post(url, json=payload, timeout=180)
    if not resp.ok:
        raise RuntimeError(f"Ollama error {resp.status_code}: {resp.text[:300]}")
    return resp.json().get("response", "")


def _call_huggingface(prompt: str, model_id: str, api_token: str) -> str:
    """Call Hugging Face Inference API (text-generation)."""
    if not api_token:
        raise PermissionError("HF_API_TOKEN is not configured.")
    url = f"https://api-inference.huggingface.co/models/{model_id}"
    headers = {"Authorization": f"Bearer {api_token}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": settings.LLM_MAX_TOKENS,
            "temperature": settings.LLM_TEMPERATURE,
            "return_full_text": False,
        },
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    if not resp.ok:
        raise RuntimeError(f"Hugging Face API error {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    if isinstance(data, list) and data:
        return data[0].get("generated_text", "")
    raise RuntimeError("Unexpected Hugging Face response format.")


# ── Public API ────────────────────────────────────────────────────────────────

def generate(
    prompt: str,
    config: dict | None = None,
) -> str:
    """
    Send *prompt* to the configured LLM and return the generated Java test class source.

    Args:
        prompt: Fully assembled prompt string from prompt_builder.build().
        config: Optional runtime overrides. Keys: provider, api_key, model,
                ollama_base_url, ollama_model, hf_token, hf_model.

    Returns:
        Clean Java source code (no markdown fences).

    Raises:
        ValueError:      Unknown provider.
        PermissionError: Missing or rejected API credentials.
        RuntimeError:    Any provider-side error.
    """
    cfg = config or {}
    provider = cfg.get("provider", settings.LLM_PROVIDER).lower()

    if provider == "openai":
        api_key = cfg.get("api_key") or settings.OPENAI_API_KEY
        if not api_key:
            raise PermissionError("OPENAI_API_KEY is not configured.")
        model = cfg.get("model") or settings.OPENAI_MODEL
        raw = _call_openai(prompt, api_key=api_key, model=model)

    elif provider in ("ollama", "local"):
        model = cfg.get("model") or cfg.get("ollama_model") or settings.OLLAMA_MODEL
        base_url = cfg.get("ollama_base_url") or settings.OLLAMA_BASE_URL
        raw = _call_ollama(prompt, model=model, base_url=base_url)

    elif provider in ("huggingface", "hf"):
        model_id = cfg.get("hf_model") or settings.HF_MODEL_ID
        token = cfg.get("hf_token") or settings.HF_API_TOKEN
        raw = _call_huggingface(prompt, model_id=model_id, api_token=token)

    else:
        raise ValueError(
            f"Unknown LLM provider '{provider}'. "
            "Valid options: openai, ollama, huggingface."
        )

    return _strip_markdown_fences(raw)


def generate_with_refinements(
    base_prompt: str,
    refinement_prompts: list[str],
    config: dict | None = None,
) -> str:
    """
    Run the base prompt then each refinement prompt in sequence,
    feeding each output back as context for the next step.

    Returns:
        The final, fully refined Java class source.
    """
    current_code = generate(base_prompt, config=config)

    for ref_prompt in refinement_prompts:
        follow_up = (
            f"Here is the current Java test class:\n\n```java\n{current_code}\n```\n\n"
            f"{ref_prompt}"
        )
        current_code = generate(follow_up, config=config)

    return current_code
