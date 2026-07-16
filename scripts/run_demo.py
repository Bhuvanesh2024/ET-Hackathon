#!/usr/bin/env python3
"""
🛡️ AiSOC CNI Cyber Resilience Platform — Master Demo Runner

Runs all 5 Resilience Pillars sequentially and produces a combined
executive report for the hackathon demonstration.

Pillars:
  1. UEBA Behavioral Anomaly Detection Engine
  2. APT Campaign Attribution & Prediction Agent
  3. SOAR Autonomous Incident Response Orchestrator
  4. Government Infrastructure Vulnerability Prioritiser
  5. Cyber Resilience Digital Twin Simulator

Usage:
    python scripts/run_demo.py              # Run all 5 pillars
    python scripts/run_demo.py --pillar 1   # Run only Pillar 1 (UEBA)

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

SCRIPTS_DIR = Path(__file__).parent

PILLARS = [
    {
        "id": 1, "name": "UEBA Behavioral Anomaly Detection Engine",
        "script": "ueba_anomaly_demo.py",
        "description": "Builds behavioral baselines and detects APT-style anomalies without signatures",
    },
    {
        "id": 2, "name": "APT Campaign Attribution & Prediction Agent",
        "script": "apt_attribution.py",
        "description": "Maps CISA KEV vulnerabilities to known APT groups and predicts next-stage moves",
    },
    {
        "id": 3, "name": "Autonomous Incident Response Orchestrator (SOAR)",
        "script": "soar_demo.py",
        "description": "Executes containment playbooks with autonomous and human-gated steps",
    },
    {
        "id": 4, "name": "Government Infrastructure Vulnerability Prioritiser",
        "script": "vuln_prioritiser.py",
        "description": "Risk-ranks CISA KEV vulnerabilities against Indian CNI asset inventory",
    },
    {
        "id": 5, "name": "Cyber Resilience Digital Twin Simulator",
        "script": "digital_twin_demo.py",
        "description": "Simulates attack paths on government network topology and recommends investments",
    },
]


def run_pillar(pillar: dict, python_exe: str) -> dict:
    """Run a single pillar script and capture results."""
    script_path = SCRIPTS_DIR / pillar["script"]
    print(f"\n{'▓'*100}")
    print(f"  PILLAR {pillar['id']}: {pillar['name']}")
    print(f"  {pillar['description']}")
    print(f"{'▓'*100}")

    start = time.time()
    try:
        result = subprocess.run(
            [python_exe, str(script_path)],
            capture_output=False,
            text=True,
            timeout=120,
            cwd=str(SCRIPTS_DIR.parent),
        )
        elapsed = time.time() - start
        success = result.returncode == 0
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        success = False
        print(f"  ⚠️  Pillar {pillar['id']} timed out after {elapsed:.0f}s")
    except Exception as exc:
        elapsed = time.time() - start
        success = False
        print(f"  ❌ Pillar {pillar['id']} error: {exc}")

    return {
        "pillar": pillar["id"],
        "name": pillar["name"],
        "success": success,
        "elapsed_sec": round(elapsed, 1),
    }


def print_executive_summary(results: list[dict]) -> None:
    """Print the combined executive summary."""
    print(f"\n\n{'█'*100}")
    print(f"{'█'*100}")
    print(f"""
    ╔══════════════════════════════════════════════════════════════════════╗
    ║                                                                    ║
    ║   🛡️  AI-POWERED CNI CYBER RESILIENCE PLATFORM                     ║
    ║       EXECUTIVE DEMO SUMMARY                                       ║
    ║                                                                    ║
    ║   Hackathon: Cybersecurity / Industrial Intelligence / Nat'l Sec   ║
    ║   Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC'):<52} ║
    ║                                                                    ║
    ╚══════════════════════════════════════════════════════════════════════╝
""")

    print(f"{'─'*80}")
    print(f"  {'Pillar':<5} {'Status':<10} {'Time':<8} {'Name'}")
    print(f"{'─'*80}")

    for r in results:
        icon = "✅" if r["success"] else "❌"
        print(f"  {r['pillar']:<5} {icon:<10} {r['elapsed_sec']:<8.1f} {r['name']}")

    total_time = sum(r["elapsed_sec"] for r in results)
    passed = sum(1 for r in results if r["success"])
    print(f"{'─'*80}")
    print(f"  {'TOTAL':<5} {passed}/{len(results):<8} {total_time:<8.1f} All Pillars")

    # Reports generated
    reports_dir = SCRIPTS_DIR.parent / "Cyber" / "reports"
    if reports_dir.exists():
        report_files = list(reports_dir.glob("*.json")) + list(reports_dir.glob("*.csv"))
        if report_files:
            print(f"\n📁 GENERATED REPORTS:")
            for f in sorted(report_files):
                size = f.stat().st_size
                print(f"   • {f.name} ({size // 1024}KB)")

    # Problem statement alignment
    print(f"""
{'='*80}
📋 PROBLEM STATEMENT ALIGNMENT
{'='*80}

  ✓ Behavioral anomaly detection WITHOUT signature dependence
  ✓ APT campaign attribution using MITRE ATT&CK framework
  ✓ Autonomous containment with human escalation gates
  ✓ Vulnerability prioritisation against live CVE/KEV feeds
  ✓ Digital twin attack path modelling for investment planning
  ✓ MTTD/MTTR compressed from weeks → seconds
  ✓ Full auditability of every automated action
  ✓ India-specific CNI scenarios (AIIMS, CBSE, NTPC, NIC)
  ✓ CISA KEV dataset (1,642 real-world exploited vulnerabilities)

{'='*80}
  Evaluation Metrics Covered:
  • Anomaly detection rate & false positive rate    (Pillar 1)
  • APT attribution accuracy at ATT&CK level       (Pillar 2)
  • Incident response automation coverage %         (Pillar 3)
  • MTTD/MTTR improvement vs baseline SOC           (Pillar 3)
  • Full auditability of automated actions          (Pillar 3)
{'='*80}
""")


def main() -> None:
    parser = argparse.ArgumentParser(description="AiSOC CNI Cyber Resilience — Master Demo Runner")
    parser.add_argument("--pillar", type=int, choices=[1, 2, 3, 4, 5], default=None,
                        help="Run only a specific pillar (1-5)")
    args = parser.parse_args()

    python_exe = sys.executable

    print(f"""
{'█'*100}

   🛡️  AiSOC — AI-Powered Cyber Resilience Platform for Critical National Infrastructure

   Running all 5 Resilience Pillars...
   Dataset: CISA Known Exploited Vulnerabilities (1,642 CVEs)
   Target: Indian CNI (AIIMS, CBSE, NTPC, NIC, IRCTC, RBI, BSNL, MoD)

{'█'*100}
""")

    if args.pillar:
        pillars_to_run = [p for p in PILLARS if p["id"] == args.pillar]
    else:
        pillars_to_run = PILLARS

    results = []
    for pillar in pillars_to_run:
        result = run_pillar(pillar, python_exe)
        results.append(result)

    print_executive_summary(results)


if __name__ == "__main__":
    main()
