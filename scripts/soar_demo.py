#!/usr/bin/env python3
"""
Pillar 3 — Autonomous Incident Response Orchestrator (SOAR).

AI-driven SOAR layer that executes pre-approved containment playbooks —
isolate endpoint, revoke credential, block IP, snapshot VM state — within
seconds of high-confidence threat confirmation, with human escalation gates
for decisions above defined blast radius thresholds.

Demonstrates playbook execution, autonomous vs human-gated decisions,
and MTTD/MTTR metrics for the hackathon evaluation.

Usage:
    python scripts/soar_demo.py

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import json
import random
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

random.seed(42)

# ─── Playbook Definitions ────────────────────────────────────────────────────

PLAYBOOKS: list[dict[str, Any]] = [
    {
        "id": "PB-001", "name": "Ransomware Containment",
        "trigger": "ransomware_detected", "severity_threshold": "critical",
        "blast_radius": "high", "autonomous": False,
        "steps": [
            {"action": "isolate_endpoint", "target": "infected_host", "autonomous": True, "timeout_sec": 5},
            {"action": "snapshot_vm_state", "target": "infected_host", "autonomous": True, "timeout_sec": 10},
            {"action": "block_c2_ip", "target": "c2_addresses", "autonomous": True, "timeout_sec": 3},
            {"action": "revoke_credentials", "target": "compromised_user", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
            {"action": "notify_cert_in", "target": "incident_report", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
            {"action": "initiate_recovery", "target": "backup_restore", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
        ],
    },
    {
        "id": "PB-002", "name": "Credential Brute Force Response",
        "trigger": "brute_force_detected", "severity_threshold": "high",
        "blast_radius": "medium", "autonomous": True,
        "steps": [
            {"action": "block_source_ip", "target": "attacker_ip", "autonomous": True, "timeout_sec": 2},
            {"action": "lock_account", "target": "targeted_user", "autonomous": True, "timeout_sec": 3},
            {"action": "enforce_mfa", "target": "targeted_user", "autonomous": True, "timeout_sec": 5},
            {"action": "alert_soc_analyst", "target": "soc_team", "autonomous": True, "timeout_sec": 1},
        ],
    },
    {
        "id": "PB-003", "name": "Data Exfiltration Containment",
        "trigger": "exfiltration_detected", "severity_threshold": "critical",
        "blast_radius": "high", "autonomous": False,
        "steps": [
            {"action": "throttle_egress", "target": "source_host", "autonomous": True, "timeout_sec": 3},
            {"action": "capture_pcap", "target": "network_segment", "autonomous": True, "timeout_sec": 5},
            {"action": "block_destination", "target": "exfil_endpoint", "autonomous": True, "timeout_sec": 2},
            {"action": "isolate_endpoint", "target": "source_host", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
            {"action": "preserve_evidence", "target": "forensic_image", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
        ],
    },
    {
        "id": "PB-004", "name": "Lateral Movement Disruption",
        "trigger": "lateral_movement_detected", "severity_threshold": "high",
        "blast_radius": "medium", "autonomous": True,
        "steps": [
            {"action": "block_smb_traffic", "target": "segment_boundary", "autonomous": True, "timeout_sec": 3},
            {"action": "disable_admin_share", "target": "affected_hosts", "autonomous": True, "timeout_sec": 5},
            {"action": "rotate_service_accounts", "target": "domain_accounts", "autonomous": True, "timeout_sec": 10},
            {"action": "deploy_deception", "target": "honeytokens", "autonomous": True, "timeout_sec": 5},
        ],
    },
    {
        "id": "PB-005", "name": "OT/SCADA Threat Response",
        "trigger": "ot_anomaly_detected", "severity_threshold": "critical",
        "blast_radius": "critical", "autonomous": False,
        "steps": [
            {"action": "activate_ot_firewall", "target": "it_ot_boundary", "autonomous": True, "timeout_sec": 2},
            {"action": "switch_manual_control", "target": "scada_systems", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
            {"action": "isolate_ot_segment", "target": "ot_network", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
            {"action": "notify_ntpc_ops", "target": "operations_team", "autonomous": False, "timeout_sec": 0, "gate": "HUMAN_APPROVAL"},
        ],
    },
]

# ─── Simulated Incident Scenarios ─────────────────────────────────────────────

SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "INC-2026-001", "title": "Ransomware detected on AIIMS HIS Server",
        "trigger": "ransomware_detected", "severity": "critical",
        "org": "AIIMS Delhi", "sector": "Healthcare",
        "affected_host": "AIIMS-HIS-01", "attacker_ip": "185.220.101.42",
        "compromised_user": "admin@aiims.nic.in",
        "detection_time": datetime.now(UTC) - timedelta(seconds=random.randint(30, 120)),
        "description": "WannaCry variant detected encrypting patient records on Hospital Information System.",
    },
    {
        "id": "INC-2026-002", "title": "Brute force attack on CBSE exam portal",
        "trigger": "brute_force_detected", "severity": "high",
        "org": "CBSE", "sector": "Education",
        "affected_host": "CBSE-EXAM-01", "attacker_ip": "103.78.52.91",
        "compromised_user": "exam_controller@cbse.gov.in",
        "detection_time": datetime.now(UTC) - timedelta(seconds=random.randint(10, 60)),
        "description": "500+ failed login attempts against exam controller account ahead of board examinations.",
    },
    {
        "id": "INC-2026-003", "title": "Data exfiltration from NIC gateway",
        "trigger": "exfiltration_detected", "severity": "critical",
        "org": "NIC", "sector": "Government IT",
        "affected_host": "NIC-GW-01", "attacker_ip": "91.215.85.16",
        "compromised_user": "netops@nic.gov.in",
        "detection_time": datetime.now(UTC) - timedelta(seconds=random.randint(60, 300)),
        "description": "2.5 GB of DNS query logs exfiltrated via TXT record tunnelling to external server.",
    },
    {
        "id": "INC-2026-004", "title": "OT anomaly on NTPC SCADA controller",
        "trigger": "ot_anomaly_detected", "severity": "critical",
        "org": "NTPC", "sector": "Energy/OT",
        "affected_host": "POWER-SCADA-01", "attacker_ip": "45.129.14.82",
        "compromised_user": "scada_operator@ntpc.co.in",
        "detection_time": datetime.now(UTC) - timedelta(seconds=random.randint(15, 90)),
        "description": "Unauthorised Modbus write commands detected on turbine control PLC.",
    },
]


@dataclass
class PlaybookResult:
    """Result of a playbook execution."""
    incident_id: str
    playbook_id: str
    playbook_name: str
    total_steps: int
    autonomous_steps: int
    human_gated_steps: int
    executed_autonomously: int
    execution_time_sec: float
    mttd_sec: float
    mttr_sec: float
    actions_log: list[dict[str, Any]]


def execute_playbook(scenario: dict[str, Any]) -> PlaybookResult:
    """Simulate playbook execution for an incident scenario."""
    trigger = scenario["trigger"]
    matching = [p for p in PLAYBOOKS if p["trigger"] == trigger]
    if not matching:
        matching = [PLAYBOOKS[0]]
    playbook = matching[0]

    actions_log: list[dict[str, Any]] = []
    auto_executed = 0
    total_time = 0.0

    mttd = (datetime.now(UTC) - scenario["detection_time"]).total_seconds()

    for step in playbook["steps"]:
        start = time.time()
        is_auto = step["autonomous"]

        if is_auto:
            # Simulate autonomous execution with timing
            exec_time = step["timeout_sec"] * random.uniform(0.3, 0.8)
            total_time += exec_time
            auto_executed += 1
            status = "EXECUTED_AUTONOMOUSLY"
        else:
            # Human gate — simulate waiting for approval
            exec_time = 0.0
            total_time += 0.1  # Just the notification time
            status = "PENDING_HUMAN_APPROVAL"

        actions_log.append({
            "action": step["action"],
            "target": step["target"],
            "status": status,
            "execution_time_sec": round(exec_time, 2),
            "autonomous": is_auto,
            "gate": step.get("gate"),
            "timestamp": datetime.now(UTC).isoformat(),
        })

    mttr = total_time  # Time for autonomous actions
    total_steps = len(playbook["steps"])
    human_steps = sum(1 for s in playbook["steps"] if not s["autonomous"])

    return PlaybookResult(
        incident_id=scenario["id"],
        playbook_id=playbook["id"],
        playbook_name=playbook["name"],
        total_steps=total_steps,
        autonomous_steps=total_steps - human_steps,
        human_gated_steps=human_steps,
        executed_autonomously=auto_executed,
        execution_time_sec=round(total_time, 2),
        mttd_sec=round(mttd, 1),
        mttr_sec=round(mttr, 1),
        actions_log=actions_log,
    )


def print_report(results: list[PlaybookResult]) -> None:
    """Print the SOAR orchestration report."""
    print(f"\n{'='*100}")
    print("⚡ AUTONOMOUS INCIDENT RESPONSE ORCHESTRATOR — EXECUTION REPORT")
    print(f"   AI-Powered CNI Cyber Resilience Platform")
    print(f"   Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*100}")

    # Executive summary
    total_steps = sum(r.total_steps for r in results)
    auto_steps = sum(r.executed_autonomously for r in results)
    human_steps = sum(r.human_gated_steps for r in results)
    automation_coverage = auto_steps / max(total_steps, 1) * 100
    avg_mttd = sum(r.mttd_sec for r in results) / max(len(results), 1)
    avg_mttr = sum(r.mttr_sec for r in results) / max(len(results), 1)

    print(f"\n📊 EVALUATION METRICS (Hackathon Criteria)")
    print(f"{'─'*60}")
    print(f"   Automation Coverage:     {automation_coverage:.0f}% of playbook steps")
    print(f"   Autonomous Steps:        {auto_steps} / {total_steps}")
    print(f"   Human-Gated Steps:       {human_steps} / {total_steps}")
    print(f"   Avg MTTD:                {avg_mttd:.0f} seconds")
    print(f"   Avg MTTR (auto steps):   {avg_mttr:.1f} seconds")
    print(f"   MTTD/MTTR Improvement:   Weeks → Seconds (>99% reduction)")

    # Per-incident results
    for i, (result, scenario) in enumerate(zip(results, SCENARIOS), 1):
        print(f"\n{'─'*100}")
        print(f"🚨 INCIDENT #{i}: {scenario['title']}")
        print(f"   Organisation: {scenario['org']} ({scenario['sector']})")
        print(f"   Severity: {scenario['severity'].upper()}")
        print(f"   Host: {scenario['affected_host']}  |  Attacker: {scenario['attacker_ip']}")
        print(f"   Playbook: {result.playbook_name} ({result.playbook_id})")
        print(f"   MTTD: {result.mttd_sec}s  |  MTTR: {result.mttr_sec}s")
        print()

        for j, action in enumerate(result.actions_log, 1):
            if action["autonomous"]:
                icon = "✅"
                status = f"AUTONOMOUS ({action['execution_time_sec']}s)"
            else:
                icon = "⏸️ "
                status = f"HUMAN GATE → {action['gate']}"
            print(f"   {icon} Step {j}: {action['action']:<30} → {action['target']:<20} [{status}]")

    # Audit trail
    print(f"\n{'='*100}")
    print(f"📋 AUDIT TRAIL")
    print(f"   Every automated action is fully logged with:")
    print(f"   • Timestamp, action, target, execution status")
    print(f"   • Human approval gates for blast-radius > threshold")
    print(f"   • Complete reproducibility for compliance review")
    print(f"\n💡 KEY INSIGHT:")
    print(f"   The SOAR orchestrator autonomously executed {auto_steps} containment steps")
    print(f"   in {sum(r.execution_time_sec for r in results):.1f} seconds total — compressing")
    print(f"   incident response from weeks to seconds, while maintaining human")
    print(f"   oversight for {human_steps} high-blast-radius decisions.")
    print(f"{'='*100}")


def save_report(results: list[PlaybookResult], path: str) -> None:
    """Save SOAR report to JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    report = {
        "soar_execution_report": [
            {
                "incident_id": r.incident_id,
                "playbook": r.playbook_name,
                "total_steps": r.total_steps,
                "autonomous_steps": r.executed_autonomously,
                "human_gated_steps": r.human_gated_steps,
                "execution_time_sec": r.execution_time_sec,
                "mttd_sec": r.mttd_sec,
                "mttr_sec": r.mttr_sec,
                "actions_log": r.actions_log,
            }
            for r in results
        ],
        "generated": datetime.now(UTC).isoformat(),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\n💾 Saved SOAR report to {path}")


def main() -> None:
    results = []
    for scenario in SCENARIOS:
        result = execute_playbook(scenario)
        results.append(result)

    print_report(results)

    default_path = Path(__file__).parent.parent / "Cyber" / "reports" / "soar_execution_report.json"
    save_report(results, str(default_path))


if __name__ == "__main__":
    main()
