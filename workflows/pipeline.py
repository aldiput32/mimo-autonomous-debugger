"""
Debug Pipeline - Orchestrates the multi-agent workflow.
Manages agent coordination, retries, and parallel execution.
"""

import asyncio
import time
from typing import Dict, List, Optional

from core.config import AgentConfig
from core.session import MiMoSession


class DebugPipeline:
    """Orchestrates the full debugging pipeline across all agents."""

    def __init__(self, session: MiMoSession, config: AgentConfig):
        self.session = session
        self.config = config
        self.pipeline_config = config.pipeline_config
        self.max_retries = self.pipeline_config.get("max_retries", 3)
        self.timeout = self.pipeline_config.get("timeout_seconds", 120)

    async def execute(self, target_path: str, mode: str = "full") -> Dict:
        """Execute the full debugging pipeline."""
        from agents.detector import BugDetectorAgent
        from agents.reproducer import ReproductionAgent
        from agents.analyzer import RootCauseAgent
        from agents.fixer import FixGeneratorAgent
        from agents.coordinator import CoordinatorAgent

        start_time = time.time()
        results = {"stages": {}, "errors": []}

        try:
            # Stage 1: Detection
            detector = BugDetectorAgent(self.session, self.config)
            if mode == "full":
                bugs = await asyncio.wait_for(
                    detector.scan_directory(target_path),
                    timeout=self.timeout * 3,
                )
            else:
                bugs = await asyncio.wait_for(
                    detector.scan_file(target_path),
                    timeout=self.timeout,
                )
            results["stages"]["detection"] = {"bugs": bugs, "count": len(bugs)}

            # Stage 2: Reproduction (parallel)
            reproducer = ReproductionAgent(self.session, self.config)
            repro_tasks = [reproducer.generate_test(bug) for bug in bugs[:20]]  # Limit
            reproduced = await asyncio.gather(*repro_tasks, return_exceptions=True)
            reproduced = [r for r in reproduced if r and not isinstance(r, Exception)]
            results["stages"]["reproduction"] = {"tests": reproduced, "count": len(reproduced)}

            # Stage 3: Analysis (parallel)
            analyzer = RootCauseAgent(self.session, self.config)
            analysis_tasks = [analyzer.analyze(r) for r in reproduced]
            analyses = await asyncio.gather(*analysis_tasks, return_exceptions=True)
            analyses = [a for a in analyses if a and not isinstance(a, Exception)]
            results["stages"]["analysis"] = {"analyses": analyses, "count": len(analyses)}

            # Stage 4: Fix Generation
            fixer = FixGeneratorAgent(self.session, self.config)
            fix_tasks = [fixer.generate_fix(a) for a in analyses]
            fixes = await asyncio.gather(*fix_tasks, return_exceptions=True)
            fixes = [f for f in fixes if f and not isinstance(f, Exception)]
            results["stages"]["fixes"] = {"fixes": fixes, "count": len(fixes)}

            # Stage 5: Report
            coordinator = CoordinatorAgent(self.session, self.config)
            report = coordinator.generate_report(bugs, reproduced, analyses, fixes)
            results["report"] = report

        except asyncio.TimeoutError:
            results["errors"].append("Pipeline timed out")
        except Exception as e:
            results["errors"].append(str(e))

        results["elapsed"] = time.time() - start_time
        return results

    async def retry_on_failure(self, coro, retries: int = None):
        """Retry a coroutine on failure."""
        retries = retries or self.max_retries
        last_error = None
        for attempt in range(retries):
            try:
                return await coro
            except Exception as e:
                last_error = e
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        raise last_error
