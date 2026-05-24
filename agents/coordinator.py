"""
CoordinatorAgent - Multi-agent orchestration & consensus.
Manages the pipeline and generates final reports.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from agents.base import BaseAgent
from core.session import MiMoSession


class CoordinatorAgent(BaseAgent):
    """Orchestrates all agents and generates comprehensive reports."""

    def _get_role_description(self) -> str:
        return "Coordinate multi-agent debugging pipeline and generate reports"

    def _get_expertise(self) -> str:
        return """Multi-agent coordination, consensus building, report generation,
priority ranking, resource allocation, quality assurance"""

    def generate_report(
        self,
        bugs: List[Dict],
        reproduced: List[Dict],
        analyses: List[Dict],
        fixes: List[Dict],
    ) -> Dict:
        """Generate comprehensive debug report."""
        stats = self.session.get_session_stats()

        severity_counts = {}
        for bug in bugs:
            sev = bug.get("severity", "unknown")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        category_counts = {}
        for bug in bugs:
            cat = bug.get("category", "unknown")
            category_counts[cat] = category_counts.get(cat, 0) + 1

        report = {
            "metadata": {
                "tool": "MiMo Autonomous Debugger",
                "version": "1.0.0",
                "model": stats["model"],
                "timestamp": datetime.utcnow().isoformat(),
                "powered_by": "Xiaomi MiMo V2.5 Pro",
            },
            "summary": {
                "files_scanned": len(set(b.get("file", "") for b in bugs)),
                "bugs_detected": len(bugs),
                "bugs_reproduced": len(reproduced),
                "root_causes": len(analyses),
                "fixes_generated": len(fixes),
                "fixes_validated": len([f for f in fixes if f.get("validated")]),
                "total_tokens": stats["total_tokens"],
                "total_requests": stats["request_count"],
                "elapsed_seconds": stats["elapsed_seconds"],
            },
            "severity_breakdown": severity_counts,
            "category_breakdown": category_counts,
            "bugs": bugs,
            "reproductions": reproduced,
            "analyses": analyses,
            "fixes": fixes,
            "recommendations": self._generate_recommendations(bugs, fixes),
        }

        return report

    async def quick_analyze(self, file_path: str) -> Dict:
        """Quick single-file analysis."""
        from agents.detector import BugDetectorAgent

        detector = BugDetectorAgent(self.session, self.config)
        bugs = await detector.scan_file(file_path)

        stats = self.session.get_session_stats()
        return {
            "file": file_path,
            "bugs": bugs,
            "count": len(bugs),
            "tokens_used": stats["total_tokens"],
        }

    def _generate_recommendations(self, bugs: List[Dict], fixes: List[Dict]) -> List[str]:
        """Generate high-level recommendations."""
        recs = []

        critical = [b for b in bugs if b.get("severity") == "critical"]
        if critical:
            recs.append(f"🔴 {len(critical)} CRITICAL issues require immediate attention")

        security = [b for b in bugs if b.get("category") == "security"]
        if security:
            recs.append(f"🔒 {len(security)} security vulnerabilities found — prioritize fixes")

        perf = [b for b in bugs if b.get("category") == "performance"]
        if perf:
            recs.append(f"⚡ {len(perf)} performance issues detected — review for optimization")

        validated_fixes = [f for f in fixes if f.get("validated")]
        if validated_fixes:
            recs.append(f"✅ {len(validated_fixes)} ready-to-apply fixes available")

        if not recs:
            recs.append("✅ No critical issues found — codebase looks healthy")

        return recs
