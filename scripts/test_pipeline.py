#!/usr/bin/env python3
"""
Quick integration test — runs one complaint through the full pipeline.
Run AFTER setting your ANTHROPIC_API_KEY in backend/.env

Usage:
    cd backend
    python ../scripts/test_pipeline.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

from agents.orchestrator import OrchestratorAgent
from models.schemas import ComplaintInput

TEST_COMPLAINT = ComplaintInput(
    complaint_id="TEST-001",
    narrative="""I noticed several unauthorized charges on my credit card totaling $2,400.
    I contacted customer service but they refused to issue a provisional credit during the investigation.
    It has been 45 days with no resolution. I am being charged interest on the disputed amounts.
    This appears to violate Regulation Z requirements for timely credit card dispute resolution.""",
    product="Credit card",
    state="CA",
    submitted_via="Web",
)

if __name__ == "__main__":
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        print("❌ ERROR: Set ANTHROPIC_API_KEY in backend/.env first!")
        sys.exit(1)

    print("🚀 Running full agentic pipeline test...\n")
    orchestrator = OrchestratorAgent()

    try:
        result = orchestrator.process_complaint(TEST_COMPLAINT)
        print(f"✅ SUCCESS! Processed in {result.processing_time_ms:.0f}ms\n")
        print(f"📋 Complaint ID: {result.complaint_id}")
        print(f"🏷️  Product:      {result.classification.product}")
        print(f"🏷️  Issue:        {result.classification.issue}")
        print(f"🎯  Severity:     {result.classification.severity}")
        print(f"⚖️  Risk:         {result.classification.compliance_risk}")
        print(f"🔍  Root Cause:   {result.root_cause.primary_cause}")
        print(f"📬  Team:         {result.routing.primary_team}")
        print(f"⏰  SLA:          {result.routing.sla_hours} hours")
        print(f"⚠️  Escalation:   {result.routing.escalation_required}")
        print(f"📅  Resolution:   {result.resolution.estimated_resolution_days} days")
        print("\n✅ Pipeline working correctly! Start the API with: uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ ERROR: {e}")
        raise
