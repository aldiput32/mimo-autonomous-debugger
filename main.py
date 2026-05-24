#!/usr/bin/env python3
"""
MiMo Autonomous Debugger - Multi-Agent Bug Detection & Resolution System
Powered by Xiaomi MiMo V2.5 Reasoning Models

A production-grade autonomous debugging platform that uses specialized AI agents
to detect, analyze, reproduce, and fix software bugs across codebases.

Architecture:
  - BugDetectorAgent: Static analysis + pattern recognition
  - ReproductionAgent: Automated test case generation
  - RootCauseAgent: Deep reasoning chain analysis
  - FixGeneratorAgent: Code fix synthesis with validation
  - CoordinatorAgent: Multi-agent orchestration & consensus

Usage:
    python main.py --repo ./target-project --mode full
    python main.py --file buggy_code.py --mode quick
    python main.py --watch ./project --mode continuous
"""

import argparse
import asyncio
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from core.config import AgentConfig
from core.session import MiMoSession
from agents.detector import BugDetectorAgent
from agents.reproducer import ReproductionAgent
from agents.analyzer import RootCauseAgent
from agents.fixer import FixGeneratorAgent
from agents.coordinator import CoordinatorAgent
from workflows.pipeline import DebugPipeline


def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════╗
║           MiMo Autonomous Debugger v1.0.0                   ║
║     Multi-Agent Bug Detection & Resolution System            ║
║         Powered by Xiaomi MiMo V2.5 Pro                      ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


async def run_full_analysis(repo_path: str, config: AgentConfig):
    """Full repository analysis with all 5 agents."""
    session = MiMoSession(config)
    session.connect()

    print(f"\n🔍 Scanning repository: {repo_path}")
    print("=" * 60)

    # Initialize all agents
    coordinator = CoordinatorAgent(session, config)
    detector = BugDetectorAgent(session, config)
    reproducer = ReproductionAgent(session, config)
    analyzer = RootCauseAgent(session, config)
    fixer = FixGeneratorAgent(session, config)

    # Step 1: Bug Detection
    print("\n📡 Phase 1: Bug Detection & Pattern Analysis...")
    bugs = await detector.scan_directory(repo_path)
    print(f"   Found {len(bugs)} potential issues")

    # Step 2: Reproduction
    print("\n🧪 Phase 2: Reproduction Test Generation...")
    reproduced = []
    for bug in bugs:
        repro = await reproducer.generate_test(bug)
        if repro:
            reproduced.append(repro)
    print(f"   Generated {len(reproduced)} reproduction tests")

    # Step 3: Root Cause Analysis
    print("\n🧠 Phase 3: Root Cause Analysis (Deep Reasoning)...")
    analyses = []
    for bug in reproduced:
        analysis = await analyzer.analyze(bug)
        analyses.append(analysis)
    print(f"   Completed {len(analyses)} root cause analyses")

    # Step 4: Fix Generation
    print("\n🔧 Phase 4: Fix Generation & Validation...")
    fixes = []
    for analysis in analyses:
        fix = await fixer.generate_fix(analysis)
        if fix and fix.get("validated"):
            fixes.append(fix)
    print(f"   Generated {len(fixes)} validated fixes")

    # Step 5: Coordinator Summary
    print("\n📋 Phase 5: Coordinator Review & Report...")
    report = coordinator.generate_report(bugs, reproduced, analyses, fixes)

    # Output results
    output_path = Path(repo_path) / "debug-report.json"
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\n📄 Full report saved to: {output_path}")

    # Print summary
    print("\n" + "=" * 60)
    print("📊 ANALYSIS SUMMARY")
    print("=" * 60)
    print(f"  Files scanned:      {report['summary']['files_scanned']}")
    print(f"  Issues found:       {report['summary']['bugs_detected']}")
    print(f"  Reproduced:         {report['summary']['bugs_reproduced']}")
    print(f"  Root causes found:  {report['summary']['root_causes']}")
    print(f"  Fixes generated:    {report['summary']['fixes_generated']}")
    print(f"  Fixes validated:    {report['summary']['fixes_validated']}")
    print(f"  Token usage:        {report['summary']['total_tokens']:,}")
    print(f"  Time elapsed:       {report['summary']['elapsed_seconds']:.1f}s")
    print("=" * 60)

    return report


async def run_quick_analysis(file_path: str, config: AgentConfig):
    """Quick single-file analysis."""
    session = MiMoSession(config)
    session.connect()

    print(f"\n⚡ Quick analysis: {file_path}")
    coordinator = CoordinatorAgent(session, config)
    report = await coordinator.quick_analyze(file_path)
    return report


async def run_watch_mode(repo_path: str, config: AgentConfig):
    """Continuous monitoring mode."""
    print(f"\n👁️  Watching: {repo_path}")
    print("Press Ctrl+C to stop\n")

    session = MiMoSession(config)
    session.connect()
    detector = BugDetectorAgent(session, config)

    seen_files = set()
    while True:
        current_files = set(Path(repo_path).rglob("*.py"))
        new_files = current_files - seen_files

        if new_files:
            print(f"\n🆕 Detected {len(new_files)} changed/new files")
            for f in new_files:
                bugs = await detector.scan_file(str(f))
                if bugs:
                    print(f"   ⚠️  {f.name}: {len(bugs)} issues found")
                    for bug in bugs:
                        print(f"      L{bug['line']}: {bug['severity']} - {bug['message']}")
            seen_files = current_files

        await asyncio.sleep(5)


def main():
    parser = argparse.ArgumentParser(description="MiMo Autonomous Debugger")
    parser.add_argument("--repo", type=str, help="Repository path to analyze")
    parser.add_argument("--file", type=str, help="Single file to analyze")
    parser.add_argument("--watch", type=str, help="Watch directory for changes")
    parser.add_argument("--mode", choices=["full", "quick", "continuous"], default="full")
    parser.add_argument("--config", type=str, default="config/default.json", help="Config file path")
    parser.add_argument("--output", type=str, default="debug-report.json", help="Output report path")
    args = parser.parse_args()

    print_banner()

    config = AgentConfig.from_file(args.config) if os.path.exists(args.config) else AgentConfig()

    if args.mode == "full" and args.repo:
        asyncio.run(run_full_analysis(args.repo, config))
    elif args.mode == "quick" and args.file:
        asyncio.run(run_quick_analysis(args.file, config))
    elif args.mode == "continuous" and args.watch:
        asyncio.run(run_watch_mode(args.watch, config))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
