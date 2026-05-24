"""
RootCauseAgent - Deep reasoning chain analysis.
Uses MiMo V2.5's reasoning capabilities for root cause identification.
"""

import json
from typing import Dict, Optional

from agents.base import BaseAgent


class RootCauseAgent(BaseAgent):
    """Performs deep root cause analysis using reasoning chains."""

    def _get_role_description(self) -> str:
        return "Deep root cause analysis through multi-step reasoning chains"

    def _get_expertise(self) -> str:
        return """Causal analysis, dependency tracing, data flow analysis,
control flow analysis, type system reasoning, concurrency analysis,
memory model analysis, API contract verification"""

    async def analyze(self, reproduced_bug: Dict) -> Dict:
        """Perform deep root cause analysis."""
        bug = reproduced_bug.get("bug", reproduced_bug)

        prompt = f"""Perform deep root cause analysis on this reproduced bug.

Bug Report:
{json.dumps(bug, indent=2)}

Reproduction:
{json.dumps(reproduced_bug, indent=2)}

Use chain-of-thought reasoning. Return JSON:
{{
  "bug": <original_bug>,
  "root_cause": {{
    "category": "type|logic|concurrency|memory|api|security|performance",
    "description": "Clear description of the root cause",
    "reasoning_chain": ["step1: ...", "step2: ...", "step3: ..."],
    "affected_components": ["component1", "component2"],
    "blast_radius": "scope of impact",
    "similar_patterns": ["other code locations that may have same issue"]
  }},
  "confidence": 0.0-1.0,
  "difficulty": "easy|medium|hard|critical",
  "fix_strategy": "Recommended approach to fix"
}}

Return ONLY the JSON object."""

        result = self._call_agent(prompt)
        parsed = self._parse_json_response(result.get("content", ""))

        if parsed and isinstance(parsed, dict):
            return parsed
        return {"bug": bug, "root_cause": {"description": "Analysis failed"}, "confidence": 0.0}
