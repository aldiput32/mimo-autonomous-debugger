"""
ReproductionAgent - Automated test case generation.
Creates minimal reproduction cases for detected bugs.
"""

import json
from typing import Dict, Optional

from agents.base import BaseAgent


class ReproductionAgent(BaseAgent):
    """Generates reproduction test cases for detected bugs."""

    def _get_role_description(self) -> str:
        return "Generate minimal, reliable reproduction test cases for detected bugs"

    def _get_expertise(self) -> str:
        return """Test design, edge cases, property-based testing, fuzzing,
minimal reproduction, deterministic triggers, test isolation"""

    async def generate_test(self, bug: Dict) -> Optional[Dict]:
        """Generate a reproduction test for a bug."""
        prompt = f"""Generate a minimal reproduction test for this bug.

Bug Report:
{json.dumps(bug, indent=2)}

Create a reproduction test. Return JSON:
{{
  "bug": <original_bug_object>,
  "test_code": "Python test code that reproduces the bug",
  "test_type": "unit|integration|property|edge_case",
  "expected_behavior": "What should happen",
  "actual_behavior": "What actually happens (the bug)",
  "reproduction_steps": ["step1", "step2", ...],
  "reliability": 0.0-1.0,
  "minimal_input": "The minimal input that triggers the bug"
}}

Return ONLY the JSON object."""

        result = self._call_agent(prompt)
        parsed = self._parse_json_response(result.get("content", ""))

        if parsed and isinstance(parsed, dict) and "test_code" in parsed:
            return parsed
        return None
