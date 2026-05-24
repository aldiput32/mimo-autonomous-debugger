"""
FixGeneratorAgent - Code fix synthesis with validation.
Generates fixes and validates them before presenting to user.
"""

import json
from typing import Dict, Optional

from agents.base import BaseAgent


class FixGeneratorAgent(BaseAgent):
    """Generates and validates code fixes for analyzed bugs."""

    def _get_role_description(self) -> str:
        return "Synthesize safe, minimal code fixes with automated validation"

    def _get_expertise(self) -> str:
        return """Code refactoring, security patching, performance optimization,
type-safe modifications, backward compatibility, test preservation,
minimal diff generation, side-effect analysis"""

    async def generate_fix(self, analysis: Dict) -> Optional[Dict]:
        """Generate and validate a fix for an analyzed bug."""
        prompt = f"""Generate a minimal, safe fix for this analyzed bug.

Analysis:
{json.dumps(analysis, indent=2)}

Requirements:
- Minimal diff (change as little as possible)
- No breaking changes
- Preserve existing behavior for non-buggy cases
- Include validation steps

Return JSON:
{{
  "analysis": <original_analysis>,
  "fix": {{
    "description": "What the fix does",
    "file": "path/to/file",
    "original_code": "the buggy code",
    "fixed_code": "the corrected code",
    "diff": "unified diff format",
    "explanation": "Why this fix works",
    "side_effects": ["potential side effects"],
    "tests_to_run": ["tests that should pass after fix"]
  }},
  "validated": true|false,
  "validation": {{
    "syntax_valid": true|false,
    "logic_sound": true|false,
    "no_new_bugs": true|false,
    "confidence": 0.0-1.0
  }}
}}

Return ONLY the JSON object."""

        result = self._call_agent(prompt)
        parsed = self._parse_json_response(result.get("content", ""))

        if parsed and isinstance(parsed, dict) and "fix" in parsed:
            return parsed
        return None
