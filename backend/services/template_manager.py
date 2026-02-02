"""
Template manager: load/validate/render email templates.
Variables: first_name, personalization_angle, company_name.
Uses config from backend/config/email_templates/; no credentials.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _templates_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "config" / "email_templates"


def load_template(template_name: str) -> dict[str, Any]:
    """Load template JSON by name (e.g. default). Raises FileNotFoundError if missing."""
    path = _templates_dir() / f"{template_name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Template not found: {template_name}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate_template(template: dict[str, Any]) -> list[str]:
    """Validate template; return list of error messages (empty if valid)."""
    errors = []
    if not template.get("campaign_name"):
        errors.append("campaign_name required")
    if not template.get("email_steps"):
        errors.append("email_steps required")
    allowed = set(template.get("allowed_variables", []))
    for i, step in enumerate(template.get("email_steps", [])):
        for key in ["subject", "body"]:
            val = step.get(key) or ""
            import re
            for m in re.finditer(r"\{\{(\w+)\}\}", val):
                var = m.group(1)
                if var not in allowed:
                    errors.append(f"step {i} uses undefined variable {var}")
    return errors


def render_template(template: dict[str, Any], variables: dict[str, str]) -> dict[str, Any]:
    """Render template with variables; replace {{var}} in subject and body. Returns copy with rendered content."""
    import copy
    import re
    t = copy.deepcopy(template)
    def repl(m):
        return variables.get(m.group(1), m.group(0))
    for step in t.get("email_steps", []):
        step["subject"] = re.sub(r"\{\{(\w+)\}\}", repl, step.get("subject", ""))
        step["body"] = re.sub(r"\{\{(\w+)\}\}", repl, step.get("body", ""))
    return t


def list_templates() -> list[str]:
    """Return list of template names (without .json)."""
    d = _templates_dir()
    if not d.exists():
        return []
    return [f.stem for f in d.glob("*.json")]
