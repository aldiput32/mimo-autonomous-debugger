"""
MiMo API session management.
Handles connection, token tracking, and request routing.
"""

import json
import os
import time
from typing import Any, Dict, List, Optional

import httpx

from core.config import AgentConfig


class MiMoSession:
    """Manages API connection to Xiaomi MiMo V2.5 models."""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.base_url = config.base_url
        self.api_key = config.api_key
        self.model = config.model
        self.client: Optional[httpx.Client] = None
        self.total_tokens = 0
        self.request_count = 0
        self.session_start = time.time()

    def connect(self):
        """Initialize HTTP client and verify API access."""
        self.client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            timeout=120.0,
        )
        # Verify connection
        try:
            response = self.client.get("/models")
            if response.status_code == 200:
                models = response.json().get("data", [])
                model_ids = [m.get("id", "") for m in models]
                if self.model in model_ids or any(self.model in m for m in model_ids):
                    print(f"   ✅ Connected to MiMo API — model '{self.model}' available")
                else:
                    print(f"   ⚠️  Connected but model '{self.model}' not found in list")
            else:
                print(f"   ❌ Connection failed: HTTP {response.status_code}")
        except Exception as e:
            print(f"   ⚠️  Connection check failed: {e}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        agent_name: str = "default",
        tools: Optional[List[Dict]] = None,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """Send a chat completion request to MiMo."""
        agent_config = self.config.get_agent_config(agent_name)

        payload = {
            "model": agent_config.get("model", self.model),
            "messages": messages,
            "max_tokens": agent_config.get("max_tokens", 8192),
            "temperature": agent_config.get("temperature", 0.1),
        }

        if tools:
            payload["tools"] = tools
        if response_format:
            payload["response_format"] = response_format

        start = time.time()
        try:
            response = self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            result = response.json()

            # Track usage
            usage = result.get("usage", {})
            self.total_tokens += usage.get("total_tokens", 0)
            self.request_count += 1

            elapsed = time.time() - start
            return {
                "content": result["choices"][0]["message"]["content"],
                "usage": usage,
                "elapsed": elapsed,
                "model": result.get("model", self.model),
            }
        except httpx.HTTPStatusError as e:
            return {
                "content": None,
                "error": f"HTTP {e.response.status_code}: {e.response.text}",
                "usage": {},
                "elapsed": time.time() - start,
            }
        except Exception as e:
            return {
                "content": None,
                "error": str(e),
                "usage": {},
                "elapsed": time.time() - start,
            }

    def get_session_stats(self) -> Dict:
        """Return session statistics."""
        return {
            "total_tokens": self.total_tokens,
            "request_count": self.request_count,
            "elapsed_seconds": time.time() - self.session_start,
            "model": self.model,
        }

    def close(self):
        """Close the HTTP client."""
        if self.client:
            self.client.close()
