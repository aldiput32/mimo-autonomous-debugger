"""
Unit tests for the MiMo Autonomous Debugger agents.
"""

import json
import pytest
from unittest.mock import MagicMock, patch, AsyncMock

from core.config import AgentConfig
from core.session import MiMoSession


class TestAgentConfig:
    """Test configuration management."""

    def test_default_config(self):
        config = AgentConfig()
        assert config.model == "mimo-v2.5-pro"
        assert config.base_url == "https://api.xiaomimimo.com/v1"
        assert config.temperature == 0.1
        assert "detector" in config.agent_configs

    def test_agent_config_override(self):
        config = AgentConfig()
        detector_config = config.get_agent_config("detector")
        assert detector_config["temperature"] == 0.0  # Override from agent config
        assert detector_config["model"] == "mimo-v2.5-pro"  # Inherits from base

    def test_from_file(self, tmp_path):
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps({
            "model": "mimo-v2.5-pro",
            "temperature": 0.2,
            "agents": {"detector": {"temperature": 0.0}},
        }))
        config = AgentConfig.from_file(str(config_file))
        assert config.temperature == 0.2


class TestMiMoSession:
    """Test session management."""

    def test_session_stats(self):
        config = AgentConfig(api_key="test-key")
        session = MiMoSession(config)
        session.total_tokens = 1000
        session.request_count = 5
        stats = session.get_session_stats()
        assert stats["total_tokens"] == 1000
        assert stats["request_count"] == 5


class TestBugDetector:
    """Test bug detection agent."""

    def test_scan_extensions(self):
        from agents.detector import BugDetectorAgent
        assert ".py" in BugDetectorAgent.SCAN_EXTENSIONS
        assert ".js" in BugDetectorAgent.SCAN_EXTENSIONS
        assert ".java" in BugDetectorAgent.SCAN_EXTENSIONS


class TestCoordinator:
    """Test coordinator agent."""

    def test_recommendations_with_critical_bugs(self):
        from agents.coordinator import CoordinatorAgent
        config = AgentConfig(api_key="test-key")
        session = MiMoSession(config)
        coordinator = CoordinatorAgent(session, config)

        bugs = [
            {"severity": "critical", "category": "security"},
            {"severity": "high", "category": "performance"},
            {"severity": "low", "category": "style"},
        ]
        fixes = [{"validated": True}, {"validated": False}]

        recs = coordinator._generate_recommendations(bugs, fixes)
        assert any("CRITICAL" in r for r in recs)
        assert any("security" in r.lower() for r in recs)

    def test_recommendations_clean_code(self):
        from agents.coordinator import CoordinatorAgent
        config = AgentConfig(api_key="test-key")
        session = MiMoSession(config)
        coordinator = CoordinatorAgent(session, config)

        recs = coordinator._generate_recommendations([], [])
        assert any("healthy" in r for r in recs)


class TestBaseAgent:
    """Test base agent utilities."""

    def test_parse_json_response(self):
        from agents.base import BaseAgent

        class TestAgent(BaseAgent):
            def _get_role_description(self): return "test"
            def _get_expertise(self): return "test"

        config = AgentConfig(api_key="test-key")
        session = MiMoSession(config)
        agent = TestAgent(session, config)

        # Direct JSON
        result = agent._parse_json_response('{"key": "value"}')
        assert result == {"key": "value"}

        # JSON in code block
        result = agent._parse_json_response('```json\n{"key": "value"}\n```')
        assert result == {"key": "value"}

        # Empty/invalid
        result = agent._parse_json_response("")
        assert result is None
