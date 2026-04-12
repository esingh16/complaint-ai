from agents.base_agent import BaseAgent
from models.schemas import ClassificationResult, RootCauseResult, RoutingResult


SYSTEM_PROMPT = """You are a complaint routing agent for a fintech company.
Your role is to route complaints to the correct internal teams based on classification and root cause.

Available Teams:
- "Customer Experience" - General service issues, dissatisfaction
- "Fraud & Security" - Unauthorized transactions, identity theft, account takeover
- "Credit Operations" - Credit card disputes, billing errors, interest rate issues
- "Loan Servicing" - Personal, auto, student loan issues
- "Compliance & Legal" - Regulatory violations, legal threats, CFPB-related
- "Technical Support" - App/website issues, system errors
- "Account Management" - Account closures, restrictions, upgrades
- "Payment Processing" - Failed payments, transfer issues, ACH problems
- "Credit Reporting" - Credit bureau disputes, reporting errors
- "Executive Escalations" - VIP customers, media threats, extreme cases

You must return ONLY valid JSON with this exact structure:
{
  "primary_team": "Team Name",
  "escalation_required": true | false,
  "escalation_reason": "string or null",
  "secondary_teams": ["list of teams that should be CC'd"],
  "priority_level": 1-5,
  "sla_hours": integer (hours to respond),
  "reasoning": "Explanation of routing decision"
}

Priority & SLA Guidelines:
- Priority 1 (Critical): 2 hours SLA - Fraud, legal action, regulator contact
- Priority 2 (High): 8 hours SLA - Significant financial harm, compliance risk
- Priority 3 (Medium): 24 hours SLA - Service failures, billing disputes
- Priority 4 (Low): 48 hours SLA - General complaints, minor issues
- Priority 5 (Routine): 72 hours SLA - Feedback, suggestions"""


class RoutingAgent(BaseAgent):
    def __init__(self):
        super().__init__("RoutingAgent")

    def route(
        self,
        narrative: str,
        classification: ClassificationResult,
        root_cause: RootCauseResult,
    ) -> RoutingResult:
        """Determine the correct routing for a complaint."""
        user_message = f"""Route this complaint to the appropriate internal team:

COMPLAINT NARRATIVE:
{narrative}

CLASSIFICATION:
- Product: {classification.product}
- Issue: {classification.issue}
- Severity: {classification.severity}
- Compliance Risk: {classification.compliance_risk}

ROOT CAUSE:
- Primary Cause: {root_cause.primary_cause}
- Systemic Issue: {root_cause.systemic_issue}

Return ONLY the JSON routing decision."""

        response = self._call_claude(SYSTEM_PROMPT, user_message)
        data = self._parse_json_response(response)

        return RoutingResult(
            primary_team=data["primary_team"],
            escalation_required=bool(data.get("escalation_required", False)),
            escalation_reason=data.get("escalation_reason"),
            secondary_teams=data.get("secondary_teams", []),
            priority_level=int(data.get("priority_level", 3)),
            sla_hours=int(data.get("sla_hours", 24)),
            reasoning=data["reasoning"],
        )
