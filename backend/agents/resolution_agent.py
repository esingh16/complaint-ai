from agents.base_agent import BaseAgent
from models.schemas import ClassificationResult, RootCauseResult, RoutingResult, ResolutionPlan


SYSTEM_PROMPT = """You are a resolution planning agent for a fintech company's complaint management system.
Your role is to generate comprehensive, regulatory-compliant resolution plans for customer complaints.

You must return ONLY valid JSON with this exact structure:
{
  "immediate_steps": ["Action to take within 24 hours", "..."],
  "remediation_steps": ["Step 1 to fix the root cause", "Step 2", "..."],
  "customer_response": "Full regulatory-compliant response letter text to send to customer",
  "regulatory_notes": "string or null - notes for compliance team",
  "preventive_recommendations": ["How to prevent this in the future", "..."],
  "estimated_resolution_days": integer,
  "reasoning": "Why this resolution plan was chosen"
}

Guidelines for Customer Response:
- Be empathetic and professional
- Acknowledge the issue without admitting liability prematurely
- State what actions will be taken and timeline
- Provide a case/reference number placeholder: [CASE_NUMBER]
- Include contact information placeholder: [CONTACT_INFO]
- Comply with CFPB complaint response requirements
- Must be suitable for CFPB portal submission if needed

Guidelines for Resolution:
- Immediate steps address the customer's urgent needs
- Remediation steps fix the underlying problem
- Preventive recommendations reduce future similar complaints
- Be specific and actionable, not vague"""


class ResolutionAgent(BaseAgent):
    def __init__(self):
        super().__init__("ResolutionAgent")

    def generate_resolution(
        self,
        narrative: str,
        classification: ClassificationResult,
        root_cause: RootCauseResult,
        routing: RoutingResult,
    ) -> ResolutionPlan:
        """Generate a complete resolution plan for a complaint."""
        user_message = f"""Generate a complete resolution plan for this complaint:

COMPLAINT NARRATIVE:
{narrative}

CLASSIFICATION:
- Product: {classification.product} ({classification.sub_product or 'N/A'})
- Issue: {classification.issue}
- Severity: {classification.severity}
- Compliance Risk: {classification.compliance_risk}

ROOT CAUSE:
- Primary Cause: {root_cause.primary_cause}
- Contributing Factors: {', '.join(root_cause.contributing_factors)}
- Systemic Issue: {root_cause.systemic_issue}

ROUTING:
- Primary Team: {routing.primary_team}
- Priority Level: {routing.priority_level}
- SLA: {routing.sla_hours} hours
- Escalation Required: {routing.escalation_required}

Return ONLY the JSON resolution plan."""

        response = self._call_claude(SYSTEM_PROMPT, user_message)
        data = self._parse_json_response(response)

        return ResolutionPlan(
            immediate_steps=data.get("immediate_steps", []),
            remediation_steps=data.get("remediation_steps", []),
            customer_response=data["customer_response"],
            regulatory_notes=data.get("regulatory_notes"),
            preventive_recommendations=data.get("preventive_recommendations", []),
            estimated_resolution_days=int(data.get("estimated_resolution_days", 5)),
            reasoning=data["reasoning"],
        )
