"""
BugDetectorAgent - Static analysis and pattern recognition.
Scans code files for potential bugs, security issues, and anti-patterns.
"""

import os
from pathlib import Path
from typing import Dict, List

from agents.base import BaseAgent


class BugDetectorAgent(BaseAgent):
    """Detects bugs through static analysis and AI-powered pattern recognition."""

    SCAN_EXTENSIONS = {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs", ".rb", ".php",
    }

    def _get_role_description(self) -> str:
        return "Static bug detection and pattern analysis across codebases"

    def _get_expertise(self) -> str:
        return """Security vulnerabilities, performance anti-patterns, memory leaks,
race conditions, null pointer risks, type errors, logic errors,
resource leaks, injection attacks, XSS, SSRF, concurrency bugs"""

    async def scan_directory(self, repo_path: str) -> List[Dict]:
        """Scan all source files in a directory."""
        bugs = []
        files_scanned = 0

        for root, dirs, files in os.walk(repo_path):
            # Skip common non-source directories
            dirs[:] = [d for d in dirs if d not in {
                "node_modules", ".git", "__pycache__", "venv", ".venv",
                "dist", "build", ".tox", ".mypy_cache", "vendor",
            }]
            for fname in files:
                fpath = Path(root) / fname
                if fpath.suffix in self.SCAN_EXTENSIONS:
                    file_bugs = await self.scan_file(str(fpath))
                    bugs.extend(file_bugs)
                    files_scanned += 1

        return bugs

    async def scan_file(self, file_path: str) -> List[Dict]:
        """Scan a single file for bugs."""
        try:
            with open(file_path, "r", errors="ignore") as f:
                content = f.read()
        except Exception:
            return []

        if len(content.strip()) < 10:
            return []

        # Truncate very large files
        if len(content) > 30000:
            content = content[:30000] + "\n... [truncated]"

        prompt = f"""Analyze this file for bugs, security issues, and anti-patterns.

File: {file_path}
```{Path(file_path).suffix[1:]}
{content}
```

Return a JSON array of issues found. Each issue:
{{
  "file": "path/to/file",
  "line": <line_number>,
  "severity": "critical|high|medium|low|info",
  "category": "security|performance|memory_leak|race_condition|null_pointer|type_error|logic_error|resource_leak",
  "message": "Brief description",
  "evidence": "The problematic code snippet",
  "confidence": 0.0-1.0
}}

If no issues found, return empty array [].
Return ONLY the JSON array, no other text."""

        result = self._call_agent(prompt)
        parsed = self._parse_json_response(result.get("content", "[]"))

        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict) and "raw_response" in parsed:
            return []
        return [parsed] if isinstance(parsed, dict) and "file" in parsed else []
