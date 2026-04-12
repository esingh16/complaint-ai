"""
Metrics tracking for the complaint processing system.
Tracks accuracy, resolution quality, fairness, and customer satisfaction proxies.
"""

from collections import defaultdict
from typing import List
from models.schemas import ComplaintAnalysis
import statistics


class MetricsTracker:
    def __init__(self):
        self._analyses: List[ComplaintAnalysis] = []

    def record(self, analysis: ComplaintAnalysis):
        self._analyses.append(analysis)

    def get_metrics(self) -> dict:
        if not self._analyses:
            return {"total_processed": 0, "message": "No complaints processed yet"}

        processing_times = [a.processing_time_ms for a in self._analyses]

        # Severity distribution
        severity_dist = defaultdict(int)
        for a in self._analyses:
            severity_dist[a.classification.severity] += 1

        # Compliance risk distribution
        risk_dist = defaultdict(int)
        for a in self._analyses:
            risk_dist[a.classification.compliance_risk] += 1

        # Team routing distribution
        team_dist = defaultdict(int)
        for a in self._analyses:
            team_dist[a.routing.primary_team] += 1

        # Top issues
        issue_counts = defaultdict(int)
        for a in self._analyses:
            issue_counts[a.classification.issue] += 1
        top_issues = sorted(
            [{"issue": k, "count": v} for k, v in issue_counts.items()],
            key=lambda x: x["count"],
            reverse=True,
        )[:5]

        # Escalation rate
        escalated = sum(1 for a in self._analyses if a.routing.escalation_required)
        escalation_rate = escalated / len(self._analyses)

        # Average confidence
        confidences = [a.classification.confidence for a in self._analyses]

        # Average SLA
        sla_hours = [a.routing.sla_hours for a in self._analyses]

        return {
            "total_processed": len(self._analyses),
            "avg_processing_time_ms": round(statistics.mean(processing_times), 2),
            "avg_confidence": round(statistics.mean(confidences), 3),
            "avg_sla_hours": round(statistics.mean(sla_hours), 1),
            "escalation_rate": round(escalation_rate, 3),
            "severity_distribution": dict(severity_dist),
            "compliance_risk_distribution": dict(risk_dist),
            "team_routing_distribution": dict(team_dist),
            "top_issues": top_issues,
            "systemic_issues_detected": sum(
                1 for a in self._analyses if a.root_cause.systemic_issue
            ),
        }

    def get_recent(self, n: int = 10) -> List[dict]:
        recent = self._analyses[-n:]
        return [
            {
                "complaint_id": a.complaint_id,
                "product": a.classification.product,
                "issue": a.classification.issue,
                "severity": a.classification.severity,
                "compliance_risk": a.classification.compliance_risk,
                "primary_team": a.routing.primary_team,
                "priority_level": a.routing.priority_level,
                "sla_hours": a.routing.sla_hours,
                "escalation_required": a.routing.escalation_required,
                "processing_time_ms": a.processing_time_ms,
            }
            for a in reversed(recent)
        ]


# Global singleton tracker
metrics_tracker = MetricsTracker()
