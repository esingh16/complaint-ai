import time
import uuid
from agents.classifier_agent import ClassifierAgent
from agents.root_cause_agent import RootCauseAgent
from agents.routing_agent import RoutingAgent
from agents.resolution_agent import ResolutionAgent
from models.schemas import ComplaintInput, ComplaintAnalysis
import os


class OrchestratorAgent:
    """
    Master orchestrator that coordinates the full complaint processing pipeline:
    ComplaintInput -> Classifier -> RootCause -> Router -> Resolution -> ComplaintAnalysis
    """

    def __init__(self):
        self.classifier = ClassifierAgent()
        self.root_cause_analyzer = RootCauseAgent()
        self.router = RoutingAgent()
        self.resolver = ResolutionAgent()
        self.model = os.getenv("MODEL_NAME", "claude-sonnet-4-20250514")

    def process_complaint(self, complaint: ComplaintInput) -> ComplaintAnalysis:
        """Process a single complaint through the full agentic pipeline."""
        start_time = time.time()

        # Generate ID if not provided
        complaint_id = complaint.complaint_id or str(uuid.uuid4())[:8].upper()

        # Build metadata dict for context
        metadata = {}
        if complaint.product:
            metadata["reported_product"] = complaint.product
        if complaint.state:
            metadata["state"] = complaint.state
        if complaint.company:
            metadata["company"] = complaint.company
        if complaint.submitted_via:
            metadata["channel"] = complaint.submitted_via

        # Step 1: Classify the complaint
        classification = self.classifier.classify(complaint.narrative, metadata)

        # Step 2: Root cause analysis
        root_cause = self.root_cause_analyzer.analyze(complaint.narrative, classification)

        # Step 3: Route to appropriate team
        routing = self.router.route(complaint.narrative, classification, root_cause)

        # Step 4: Generate resolution plan
        resolution = self.resolver.generate_resolution(
            complaint.narrative, classification, root_cause, routing
        )

        elapsed_ms = (time.time() - start_time) * 1000

        return ComplaintAnalysis(
            complaint_id=complaint_id,
            narrative=complaint.narrative,
            classification=classification,
            root_cause=root_cause,
            routing=routing,
            resolution=resolution,
            processing_time_ms=round(elapsed_ms, 2),
            model_used=self.model,
        )

    def process_batch(self, complaints: list[ComplaintInput]) -> list[ComplaintAnalysis]:
        """Process multiple complaints sequentially."""
        results = []
        for complaint in complaints:
            try:
                result = self.process_complaint(complaint)
                results.append(result)
            except Exception as e:
                print(f"Error processing complaint {complaint.complaint_id}: {e}")
        return results
