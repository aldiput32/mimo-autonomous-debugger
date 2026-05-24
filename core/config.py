"""
Agent configuration management.
Loads config from JSON files and environment variables.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class AgentConfig:
    """Configuration for the multi-agent debugging system."""

    model: str = "mimo-v2.5-pro"
    base_url: str = "https://api.xiaomimimo.com/v1"
    api_key: str = ""
    max_tokens: int = 8192
    temperature: float = 0.1
    reasoning_effort: str = "high"
    agent_configs: Dict = field(default_factory=dict)
    pipeline_config: Dict = field(default_factory=dict)
    detection_config: Dict = field(default_factory=dict)
    output_config: Dict = field(default_factory=dict)

    def __post_init__(self):
        if not self.api_key:
            self.api_key = os.getenv("XIAOMI_API_KEY", "")
        if not self.agent_configs:
            self.agent_configs = {
                "detector": {"max_tokens": 4096, "temperature": 0.0},
                "reproducer": {"max_tokens": 6144, "temperature": 0.2},
                "analyzer": {"max_tokens": 8192, "temperature": 0.1},
                "fixer": {"max_tokens": 8192, "temperature": 0.3},
                "coordinator": {"max_tokens": 4096, "temperature": 0.1},
            }
        if not self.pipeline_config:
            self.pipeline_config = {
                "max_retries": 3,
                "timeout_seconds": 120,
                "parallel_agents": True,
                "consensus_threshold": 0.7,
            }
        if not self.detection_config:
            self.detection_config = {
                "languages": ["python", "javascript", "typescript", "java", "go", "rust"],
                "severity_levels": ["critical", "high", "medium", "low", "info"],
                "pattern_categories": [
                    "security", "performance", "memory_leak", "race_condition",
                    "null_pointer", "type_error", "logic_error", "resource_leak",
                ],
            }

    @classmethod
    def from_file(cls, path: str) -> "AgentConfig":
        """Load config from a JSON file."""
        with open(path) as f:
            data = json.load(f)
        return cls(
            model=data.get("model", cls.model),
            base_url=data.get("base_url", cls.base_url),
            api_key=data.get("api_key", os.getenv("XIAOMI_API_KEY", "")),
            max_tokens=data.get("max_tokens", cls.max_tokens),
            temperature=data.get("temperature", cls.temperature),
            reasoning_effort=data.get("reasoning_effort", cls.reasoning_effort),
            agent_configs=data.get("agents", {}),
            pipeline_config=data.get("pipeline", {}),
            detection_config=data.get("detection", {}),
            output_config=data.get("output", {}),
        )

    def get_agent_config(self, agent_name: str) -> Dict:
        """Get config for a specific agent."""
        base = {
            "model": self.model,
            "base_url": self.base_url,
            "api_key": self.api_key,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }
        agent_overrides = self.agent_configs.get(agent_name, {})
        base.update(agent_overrides)
        return base
