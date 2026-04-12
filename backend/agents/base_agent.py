import anthropic
import os
import json
import re
from typing import Any
from dotenv import load_dotenv

load_dotenv()


class BaseAgent:
    """Base class for all AI agents in the complaint processing pipeline."""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = os.getenv("MODEL_NAME", "claude-sonnet-4-20250514")
        self.max_tokens = int(os.getenv("MAX_TOKENS", "2048"))

    def _call_claude(self, system_prompt: str, user_message: str) -> str:
        """Make a call to Claude API and return the text response."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def _parse_json_response(self, response_text: str) -> dict[str, Any]:
        """Safely parse JSON from Claude's response."""
        # Strip markdown code fences if present
        cleaned = re.sub(r"```(?:json)?\s*", "", response_text).strip().rstrip("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Try to find JSON object in response
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                return json.loads(match.group())
            raise ValueError(f"[{self.agent_name}] Could not parse JSON from response: {response_text[:300]}")
