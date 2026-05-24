"""
Base agent class for all debugging agents.
Provides common functionality and API interaction patterns.
"""

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from core.config import AgentConfig
from core.session import MiMoSession


class BaseAgent(ABC):
    """Abstract base class for all specialized agents."""

    def __init__(self, session: MiMoSession, config: AgentConfig):
        self.session = session
        self.config = config
        self.agent_name = self.__class__.__name__.lower().replace("agent", "")

    def _build_system_prompt(self) -> str:
        """Build the system prompt for this agent."""
        return f"""You are {self.__class__.__name__}, a specialized AI agent in the MiMo Autonomous Debugger.
Your role: {self._get_role_description()}
Expertise: {self._get_expertise()}

Rules:
- Always respond in valid JSON when the task requires structured output
- Be precise and factual - no speculation
- If uncertain, indicate confidence level (0.0-1.0)
- Include reasoning chain for complex analysis
- Reference specific line numbers and code snippets
"""

    @abstractmethod
    def _get_role_description(self) -> str:
        pass

    @abstractmethod
    def _get_expertise(self) -> str:
        pass

    def _parse_json_response(self, content: str) -> Optional[Dict]:
        """Extract JSON from model response."""
        if not content:
            return None
        # Try direct parse
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass
        # Try extracting from markdown code blocks
        match = re.search(r"```(?:json)?\s*\n(.*?)\n```", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        # Try finding first { ... } or [ ... ]
        for pattern in [r"\{.*\}", r"\[.*\]"]:
            match = re.search(pattern, content, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    continue
        return {"raw_response": content}

    def _call_agent(self, user_prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Make an API call with this agent's configuration."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        else:
            messages.append({"role": "system", "content": self._build_system_prompt()})
        messages.append({"role": "user", "content": user_prompt})

        result = self.session.chat(messages, agent_name=self.agent_name)
        return result
