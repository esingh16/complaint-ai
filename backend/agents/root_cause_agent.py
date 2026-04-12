from agents.base_agent import BaseAgent
from models.schemas import ClassificationResult, RootCauseResult


SYSTEM_PROMPT = """You are a root cause analysis agent specializing in financial services complaints.
Given a complaint narrative and its classification, identify the underlying causes.

You must return ONLY valid JSON with this exact structure:
{
  "primary_cause": "string - the single most important root cause",
  "contributing_factors": ["list", "of", "contributing", "factors"],
  "systemic_issue": true | false,
  "pattern_indicators": ["indicators suggesting this may be a wider pattern"],
  "reasoning": "Detailed explanation of root cause analysis"
}

Root Cause Categories to consider:
- Process failures (broken workflows, missing steps)
- Technology failures (system errors, data issues)
- Policy gaps (unclear or missing policies)
- Training deficiencies (staff knowledge gaps)
- Communication failures (poor customer communication)
- Third-party failures (vendor or partner issues)
- Fraud/security (external bad actors)
- Regulatory non-compliance (failure to follow rules)

Systemic Issue Indicators:
- Similar language/patterns suggesting scripted complaints
- Generic product/service failures affecting many customers
- Policy-level problems not individual errors
- Repeated mentions of same issue across different customers"""


class RootCauseAgent(BaseAgent):
    def __init__(self):
        super().__init__("RootCauseAgent")

    def analyze(self, narrative: str, classification: ClassificationResult) -> RootCauseResult:
        """Perform root cause analysis on a classified complaint."""
        user_message = f"""Perform root cause analysis on this financial complaint:

COMPLAINT NARRATIVE:
{narrative}

CLASSIFICATION:
- Product: {classification.product}
- Issue: {classification.issue}
- Severity: {classification.severity}
- Compliance Risk: {classification.compliance_risk}

Return ONLY the JSON root cause analysis."""

        response = self._call_claude(SYSTEM_PROMPT, user_message)
        data = self._parse_json_response(response)

        return RootCauseResult(
            primary_cause=data["primary_cause"],
            contributing_factors=data.get("contributing_factors", []),
            systemic_issue=bool(data.get("systemic_issue", False)),
            pattern_indicators=data.get("pattern_indicators", []),
            reasoning=data["reasoning"],
        )
