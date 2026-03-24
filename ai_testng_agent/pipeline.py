"""
pipeline.py — End-to-end integration layer.
Connects TFS fetch → ZIP extraction → POM analysis → prompt build → LLM call → save.
"""

import sys
import os
from dataclasses import dataclass, field
from pathlib import Path

from tfs_client.tfs_api import TestCase, fetch_test_case
from analyzer.locator_extractor import PomSummary, extract, to_prompt_string
from analyzer.testng_parser import get_representative_test_pattern
from agent.prompt_builder import build, build_refinement_prompts
from agent.script_generator import generate, generate_with_refinements
from output.file_writer import save
from utils.zip_utils import extract_zip, cleanup_temp_dir, find_java_root


# ── Result model ──────────────────────────────────────────────────────────────

@dataclass
class GenerationResult:
    test_case_id: int
    java_code: str = ""
    file_path: str = ""
    pom_context: str = ""
    error: str = ""
    success: bool = False


# ── Main pipeline function ────────────────────────────────────────────────────

def run_pipeline(
    tfs_test_case_ids: list[int],
    java_project_zip: bytes,
    config: dict,
) -> list[GenerationResult]:
    """
    Full generation pipeline for one or more TFS test case IDs.

    Args:
        tfs_test_case_ids: List of integer TFS test case IDs to process.
        java_project_zip:  Raw bytes of the uploaded Java project ZIP.
        config:            Runtime configuration dict. Expected keys:
            org_url        – Azure DevOps org URL
            project        – Azure DevOps project name
            pat            – Personal Access Token
            provider       – LLM provider (openai | ollama | huggingface)
            api_key        – OpenAI API key (when provider = openai)
            model          – Model name / ID
            ollama_base_url
            hf_token
            include_data_driven   – bool
            include_reports       – bool
            include_retry         – bool
            output_dir            – output directory path (str)

    Returns:
        List of GenerationResult, one per test case ID.
    """
    results: list[GenerationResult] = []

    # ── Step 1: Extract ZIP once for all test cases ───────────────────────────
    temp_root: Path | None = None
    pom_summary: PomSummary = PomSummary()
    existing_pattern: str = ""
    pom_context_str: str = ""

    try:
        temp_root = extract_zip(java_project_zip)
        java_root = find_java_root(temp_root)

        # ── Step 2: Analyze Java project ─────────────────────────────────────
        pom_summary = extract(java_root)
        existing_pattern = get_representative_test_pattern(java_root)
        pom_context_str = to_prompt_string(pom_summary)

    except Exception as exc:  # noqa: BLE001
        # If extraction/analysis fails we still try to generate (with empty context)
        pom_context_str = f"(POM analysis failed: {exc})"

    # ── Steps 3-6: Per test case ──────────────────────────────────────────────
    for tc_id in tfs_test_case_ids:
        result = GenerationResult(test_case_id=tc_id)
        try:
            # Step 3 — Fetch test case from TFS
            test_case: TestCase = fetch_test_case(
                tc_id,
                org_url=config.get("org_url", ""),
                project=config.get("project", ""),
                pat=config.get("pat", ""),
            )

            # Step 4 — Build prompt
            base_prompt = build(test_case, pom_summary, existing_pattern)

            # Step 5 — Build refinement prompts
            refinement_prompts = build_refinement_prompts(
                include_data_driven=config.get("include_data_driven", True),
                include_reports=config.get("include_reports", False),
                include_retry=config.get("include_retry", False),
            )

            # Step 6 — Generate Java code
            if refinement_prompts:
                java_code = generate_with_refinements(
                    base_prompt, refinement_prompts, config=config
                )
            else:
                java_code = generate(base_prompt, config=config)

            # Step 7 — Save to file
            output_dir = config.get("output_dir", "output/generated")
            file_path = save(java_code, test_case.title, output_dir=output_dir)

            result.java_code = java_code
            result.file_path = file_path
            result.pom_context = pom_context_str
            result.success = True

        except Exception as exc:  # noqa: BLE001
            result.error = str(exc)
            result.pom_context = pom_context_str

        results.append(result)

    # Cleanup temp directory
    if temp_root:
        cleanup_temp_dir(temp_root)

    return results
