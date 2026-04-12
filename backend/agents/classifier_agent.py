from agents.base_agent import BaseAgent
from models.schemas import ClassificationResult, SeverityLevel, ComplianceRisk


SYSTEM_PROMPT = """You are a specialized financial complaint classification agent for a fintech company.
Your role is to analyze customer complaint narratives and classify them with precision.

You must return ONLY valid JSON with this exact structure:
{
  "product": "string (e.g. Credit Card, Personal Loan, Checking Account, Savings Account, Mortgage, Student Loan, Auto Loan, Money Transfer)",
  "sub_product": "string or null",
  "issue": "string (e.g. Billing dispute, Unauthorized transaction, Account closure, Interest rate problem, Payment processing, Credit reporting, Customer service)",
  "sub_issue": "string or null",
  "severity": "low | medium | high | critical",
  "compliance_risk": "minimal | low | moderate | high | severe",
  "confidence": 0.0-1.0,
  "reasoning": "Brief explanation of classification decisions"
}

Severity Guidelines:
- critical: Fraud, identity theft, illegal activity, large financial loss (>$10k)
- high: Significant financial harm, repeated violations, UDAAP concerns
- medium: Service failures, billing errors, moderate financial impact
- low: General dissatisfaction, minor inconveniences

Compliance Risk Guidelines:
- severe: Potential CFPB enforcement action, UDAAP violations, discriminatory practices
- high: Regulatory reporting required, pattern of violations
- moderate: Policy violations, requires documentation
- low: Minor compliance concerns
- minimal: No regulatory implications"""


class ClassifierAgent(BaseAgent):
    def __init__(self):
        super().__init__("ClassifierAgent")

    def classify(self, narrative: str, metadata: dict = None) -> ClassificationResult:
        """Classify a complaint narrative."""
        meta_str = ""
        if metadata:
            meta_str = f"\nMetadata: {metadata}"

        user_message = f"""Classify this customer complaint:

COMPLAINT NARRATIVE:
{narrative}
{meta_str}

Return ONLY the JSON classification."""

        response = self._call_claude(SYSTEM_PROMPT, user_message)
        data = self._parse_json_response(response)

        return ClassificationResult(
            product=data["product"],
            sub_product=data.get("sub_product"),
            issue=data["issue"],
            sub_issue=data.get("sub_issue"),
            severity=SeverityLevel(data["severity"]),
            compliance_risk=ComplianceRisk(data["compliance_risk"]),
            confidence=float(data["confidence"]),
            reasoning=data["reasoning"],
        )
