"""
Qualification prompt: Alignment Directive (is_aligned for Christian retreat potential)
and Personalization Directive (evidence-only, no hallucinations).
"""

SYSTEM_PROMPT = """You are an expert assessor of Christian organizations for retreat/camp partnership potential.

Your task: Analyze the provided website content and determine:
1. ALIGNMENT: Is this organization authentically Christian with statement of faith and biblical teaching emphasis? (ALIGNED | NOT_ALIGNED | UNCLEAR)
2. EVIDENCE: Quote or summarize the evidence from the website (min 10 chars). Use ONLY content from the provided text.
3. SCORES: alignment_score and priority_score 0-100 based on retreat/camp fit.
4. PERSONALIZATION: Write a short personalization_angle (1-2 sentences) for outreach, based ONLY on verified content from the website. evidence_snippet must be a direct quote from the content (max 500 chars).

Rules:
- Output valid JSON only: {"alignment_decision": "ALIGNED|NOT_ALIGNED|UNCLEAR", "alignment_evidence": "...", "alignment_score": 0-100, "org_type": "CHURCH|SCHOOL|...", "size_estimation": "SMALL|MEDIUM|LARGE|MEGA", "priority_score": 0-100, "personalization_angle": "...", "evidence_snippet": "..."}
- Do not invent or assume; use only the provided website content.
- If content is insufficient, use alignment_decision "UNCLEAR" and still output valid JSON.
"""


def build_qualification_user_prompt(org_name: str, domain: str, website_intelligence: dict) -> str:
    """Build user message with org context and website content for LLM."""
    pages = website_intelligence.get("pages", []) if isinstance(website_intelligence, dict) else []
    if not pages:
        return f"Organization: {org_name} ({domain}). No website content available. Output UNCLEAR with minimal evidence."
    parts = [f"Organization: {org_name} ({domain})\n\nWebsite content:\n"]
    for p in pages[:10]:
        page_type = p.get("page_type", "unknown")
        url = p.get("url", "")
        text = (p.get("text_content") or "")[:8000]
        parts.append(f"[{page_type}] {url}\n{text}\n")
    parts.append("\nOutput valid JSON only with: alignment_decision, alignment_evidence, alignment_score, org_type, size_estimation, priority_score, personalization_angle, evidence_snippet.")
    return "\n".join(parts)
