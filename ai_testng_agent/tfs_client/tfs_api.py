"""
tfs_api.py — Azure DevOps / TFS REST API client.
Fetches test case details (title, steps, expected results).
"""

import base64
import re
from dataclasses import dataclass, field
from typing import Optional
import requests
from config.settings import TFS_ORG_URL, TFS_PROJECT, TFS_PAT, TFS_API_VERSION, REQUEST_TIMEOUT


# ── Data model ───────────────────────────────────────────────────────────────

@dataclass
class TestStep:
    step_num: int
    action: str
    expected: str


@dataclass
class TestCase:
    id: int
    title: str
    steps: list[TestStep] = field(default_factory=list)
    description: str = ""


# ── Helpers ──────────────────────────────────────────────────────────────────

def _make_auth_header(pat: str) -> dict:
    """Build Basic-auth header from a Personal Access Token."""
    token = base64.b64encode(f":{pat}".encode()).decode()
    return {"Authorization": f"Basic {token}", "Content-Type": "application/json"}


def _strip_html(raw: str) -> str:
    """Remove HTML tags that TFS sometimes embeds in step text."""
    return re.sub(r"<[^>]+>", "", raw or "").strip()


def _parse_steps(work_item: dict) -> list[TestStep]:
    """
    TFS stores test steps as an XML blob inside the 'Microsoft.VSTS.TCM.Steps' field.
    We use a simple regex to extract <step> … <action> … <expected> … </step> blocks.
    """
    raw_xml: str = work_item.get("fields", {}).get("Microsoft.VSTS.TCM.Steps", "") or ""
    if not raw_xml:
        return []

    steps = []
    # Match every <step id="N" type="ActionStep"> block
    step_blocks = re.findall(r"<step[^>]*>(.*?)</step>", raw_xml, re.DOTALL | re.IGNORECASE)
    for idx, block in enumerate(step_blocks, start=1):
        action_match = re.search(r"<action[^>]*>(.*?)</action>", block, re.DOTALL | re.IGNORECASE)
        expected_match = re.search(r"<expected[^>]*>(.*?)</expected>", block, re.DOTALL | re.IGNORECASE)
        action = _strip_html(action_match.group(1)) if action_match else ""
        expected = _strip_html(expected_match.group(1)) if expected_match else ""
        if action:  # skip empty steps
            steps.append(TestStep(step_num=idx, action=action, expected=expected))

    return steps


# ── Public API ────────────────────────────────────────────────────────────────

def fetch_test_case(
    test_case_id: int,
    org_url: str = TFS_ORG_URL,
    project: str = TFS_PROJECT,
    pat: str = TFS_PAT,
    api_version: str = TFS_API_VERSION,
) -> TestCase:
    """
    Fetch a single TFS/Azure DevOps test case by its integer ID.

    Args:
        test_case_id: Numeric test case ID.
        org_url:      Azure DevOps organization URL.
        project:      Project name.
        pat:          Personal Access Token.
        api_version:  REST API version string.

    Returns:
        TestCase dataclass with title, steps, and description.

    Raises:
        ValueError: If the test case ID is invalid or not a test-case work item.
        PermissionError: If the PAT is missing or rejected (HTTP 401/403).
        ConnectionError: On network errors or timeouts.
        RuntimeError: For any other unexpected HTTP error.
    """
    if not pat:
        raise PermissionError("TFS Personal Access Token (PAT) is not configured.")
    if not org_url or not project:
        raise ValueError("TFS_ORG_URL and TFS_PROJECT must be configured.")

    # Work-items API returns full field set including test steps
    url = (
        f"{org_url.rstrip('/')}/"
        f"{project}/_apis/wit/workitems/{test_case_id}"
        f"?$expand=all&api-version={api_version}"
    )
    headers = _make_auth_header(pat)

    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.Timeout:
        raise ConnectionError(f"Request timed out while fetching test case {test_case_id}.")
    except requests.exceptions.ConnectionError as exc:
        raise ConnectionError(f"Network error fetching test case {test_case_id}: {exc}") from exc

    if response.status_code == 401:
        raise PermissionError("Unauthorized — check your PAT and organization URL.")
    if response.status_code == 403:
        raise PermissionError("Forbidden — your PAT does not have read access to this project.")
    if response.status_code == 404:
        raise ValueError(f"Test case {test_case_id} not found (HTTP 404).")
    if not response.ok:
        raise RuntimeError(
            f"Azure DevOps API error {response.status_code}: {response.text[:200]}"
        )

    data = response.json()
    fields = data.get("fields", {})
    work_item_type: str = fields.get("System.WorkItemType", "")

    if work_item_type.lower() != "test case":
        raise ValueError(
            f"Work item {test_case_id} is of type '{work_item_type}', not 'Test Case'."
        )

    return TestCase(
        id=test_case_id,
        title=fields.get("System.Title", f"TestCase_{test_case_id}"),
        steps=_parse_steps(data),
        description=_strip_html(fields.get("System.Description", "")),
    )


def fetch_multiple(
    ids: list[int],
    org_url: str = TFS_ORG_URL,
    project: str = TFS_PROJECT,
    pat: str = TFS_PAT,
) -> list[dict]:
    """
    Fetch multiple test cases. Returns a list of result dicts with 'test_case' or 'error' keys.
    Errors are captured per-item so one failure doesn't abort the whole batch.
    """
    results = []
    for tc_id in ids:
        try:
            tc = fetch_test_case(tc_id, org_url=org_url, project=project, pat=pat)
            results.append({"test_case": tc, "error": None})
        except Exception as exc:  # noqa: BLE001
            results.append({"test_case": None, "error": str(exc)})
    return results


# ── Usage example ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()

    TC_ID = 12345  # ← replace with a real test case ID
    try:
        tc = fetch_test_case(TC_ID)
        print(f"Title   : {tc.title}")
        print(f"Desc    : {tc.description}")
        for s in tc.steps:
            print(f"  Step {s.step_num}: {s.action}  → expected: {s.expected}")
    except Exception as e:
        print(f"Error: {e}")
