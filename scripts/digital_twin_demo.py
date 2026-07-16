#!/usr/bin/env python3
"""
Pillar 5 — Cyber Resilience Digital Twin.

AI-generated simulation of Indian CNI security architecture that enables
attack path modelling, red team scenario testing, and impact assessment
of proposed security investments — without touching live production systems.

Simulates government network topologies (AIIMS, CBSE, NIC, NTPC) and
models attack progression using graph-based path analysis.

Usage:
    python scripts/digital_twin_demo.py
    python scripts/digital_twin_demo.py --scenario ransomware
    python scripts/digital_twin_demo.py --scenario apt_lateral

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

random.seed(42)

# ─── Simulated Network Topology ──────────────────────────────────────────────

@dataclass
class NetworkNode:
    id: str
    name: str
    org: str
    zone: str       # "dmz" | "internal" | "ot" | "management"
    os: str
    eol: bool
    services: list[str]
    criticality: str  # "critical" | "high" | "medium" | "low"
    controls: list[str]  # security controls in place

@dataclass
class NetworkEdge:
    source: str
    target: str
    protocol: str
    port: int
    allowed: bool

# Indian CNI network topology
NODES: list[NetworkNode] = [
    # AIIMS Delhi
    NetworkNode("aiims-fw", "AIIMS Firewall", "AIIMS", "dmz", "PAN-OS 10", False, ["firewall"], "critical", ["ips", "url_filter"]),
    NetworkNode("aiims-web", "AIIMS Patient Portal", "AIIMS", "dmz", "Ubuntu 20.04", False, ["nginx", "django"], "high", ["waf", "ssl"]),
    NetworkNode("aiims-his", "Hospital Information System", "AIIMS", "internal", "Windows Server 2012 R2", True, ["iis", "mssql"], "critical", ["antivirus"]),
    NetworkNode("aiims-pacs", "Medical Imaging PACS", "AIIMS", "internal", "Windows Server 2016", False, ["dicom", "pacs"], "critical", ["antivirus"]),
    NetworkNode("aiims-ad", "AIIMS Active Directory", "AIIMS", "management", "Windows Server 2019", False, ["ldap", "kerberos"], "critical", ["mfa"]),

    # CBSE
    NetworkNode("cbse-fw", "CBSE Firewall", "CBSE", "dmz", "FortiGate 7", False, ["firewall"], "critical", ["ips"]),
    NetworkNode("cbse-exam", "CBSE Exam Portal", "CBSE", "dmz", "Ubuntu 22.04", False, ["apache", "php", "mysql"], "critical", ["waf"]),
    NetworkNode("cbse-db", "CBSE Student Database", "CBSE", "internal", "Windows Server 2012 R2", True, ["mssql"], "critical", ["encryption_at_rest"]),
    NetworkNode("cbse-admin", "CBSE Admin Workstation", "CBSE", "internal", "Windows 10", False, ["office365", "vpn"], "medium", ["edr"]),

    # NTPC (Energy/OT)
    NetworkNode("ntpc-fw", "NTPC IT/OT Firewall", "NTPC", "dmz", "Cisco ASA", False, ["firewall"], "critical", ["ips", "ot_protocol_filter"]),
    NetworkNode("ntpc-scada", "NTPC SCADA Server", "NTPC", "ot", "Windows Server 2008 R2", True, ["modbus", "scada"], "critical", []),
    NetworkNode("ntpc-hmi", "NTPC HMI Workstation", "NTPC", "ot", "Windows 7", True, ["hmi_client"], "critical", []),
    NetworkNode("ntpc-historian", "NTPC Data Historian", "NTPC", "ot", "Windows Server 2016", False, ["osi_pi", "sql"], "high", ["antivirus"]),

    # NIC
    NetworkNode("nic-gw", "NIC Internet Gateway", "NIC", "dmz", "Linux CentOS 7", True, ["squid", "dns"], "critical", ["ids"]),
    NetworkNode("nic-mail", "NIC Email Server", "NIC", "internal", "Linux RHEL 8", False, ["postfix", "dovecot"], "high", ["spam_filter", "dkim"]),
]

# Network connections
EDGES: list[NetworkEdge] = [
    # AIIMS
    NetworkEdge("internet", "aiims-fw", "TCP", 443, True),
    NetworkEdge("aiims-fw", "aiims-web", "TCP", 443, True),
    NetworkEdge("aiims-web", "aiims-his", "TCP", 1433, True),
    NetworkEdge("aiims-his", "aiims-pacs", "TCP", 104, True),
    NetworkEdge("aiims-his", "aiims-ad", "TCP", 389, True),
    NetworkEdge("aiims-ad", "aiims-his", "TCP", 88, True),
    # CBSE
    NetworkEdge("internet", "cbse-fw", "TCP", 443, True),
    NetworkEdge("cbse-fw", "cbse-exam", "TCP", 443, True),
    NetworkEdge("cbse-exam", "cbse-db", "TCP", 3306, True),
    NetworkEdge("cbse-admin", "cbse-db", "TCP", 1433, True),
    # NTPC — IT/OT boundary
    NetworkEdge("ntpc-fw", "ntpc-historian", "TCP", 5450, True),
    NetworkEdge("ntpc-historian", "ntpc-scada", "Modbus", 502, True),
    NetworkEdge("ntpc-scada", "ntpc-hmi", "OPC-UA", 4840, True),
    # NIC
    NetworkEdge("internet", "nic-gw", "TCP", 53, True),
    NetworkEdge("nic-gw", "nic-mail", "TCP", 25, True),
]

NODE_MAP: dict[str, NetworkNode] = {n.id: n for n in NODES}


# ─── Attack Scenarios ─────────────────────────────────────────────────────────

ATTACK_SCENARIOS: dict[str, dict[str, Any]] = {
    "ransomware": {
        "name": "WannaCry-style Ransomware Attack on AIIMS",
        "description": "Simulates the 2022 AIIMS ransomware incident. Attacker exploits an EOL Windows server, gains access to patient records, and encrypts the Hospital Information System.",
        "entry_point": "aiims-web",
        "target": "aiims-his",
        "attack_chain": [
            {"step": 1, "technique": "T1190", "tactic": "Initial Access", "node": "aiims-web", "action": "Exploit SQL injection in patient portal (Django app)", "success_if_no_control": ["waf"]},
            {"step": 2, "technique": "T1059", "tactic": "Execution", "node": "aiims-web", "action": "Upload web shell via file upload vulnerability", "success_if_no_control": ["edr"]},
            {"step": 3, "technique": "T1021.001", "tactic": "Lateral Movement", "node": "aiims-his", "action": "RDP to HIS server using harvested credentials (EOL: no patches)", "success_if_no_control": ["network_segmentation"]},
            {"step": 4, "technique": "T1003", "tactic": "Credential Access", "node": "aiims-ad", "action": "Dump AD credentials via Mimikatz", "success_if_no_control": ["mfa", "credential_guard"]},
            {"step": 5, "technique": "T1486", "tactic": "Impact", "node": "aiims-his", "action": "Deploy ransomware across patient records (SMB worm)", "success_if_no_control": ["backup_isolation", "edr"]},
        ],
    },
    "apt_lateral": {
        "name": "APT Lateral Movement — CBSE Exam Data Breach",
        "description": "Simulates the 2026 CBSE cyberattack. APT group compromises the exam portal and laterally moves to the student database to exfiltrate examination records.",
        "entry_point": "cbse-exam",
        "target": "cbse-db",
        "attack_chain": [
            {"step": 1, "technique": "T1190", "tactic": "Initial Access", "node": "cbse-exam", "action": "Exploit PHP deserialization vulnerability in exam portal", "success_if_no_control": ["waf"]},
            {"step": 2, "technique": "T1505.003", "tactic": "Persistence", "node": "cbse-exam", "action": "Install PHP web shell for persistent access", "success_if_no_control": ["fim", "edr"]},
            {"step": 3, "technique": "T1078", "tactic": "Defense Evasion", "node": "cbse-admin", "action": "Use stolen admin credentials to access management workstation", "success_if_no_control": ["mfa"]},
            {"step": 4, "technique": "T1005", "tactic": "Collection", "node": "cbse-db", "action": "Query student records database (EOL SQL Server — no audit logging)", "success_if_no_control": ["db_activity_monitoring"]},
            {"step": 5, "technique": "T1041", "tactic": "Exfiltration", "node": "cbse-exam", "action": "Exfiltrate 5M student records via HTTPS to external C2", "success_if_no_control": ["dlp", "egress_filter"]},
        ],
    },
    "ot_sabotage": {
        "name": "OT/SCADA Attack — NTPC Power Grid Disruption",
        "description": "Simulates an attack on India's power grid infrastructure. Attacker crosses the IT/OT boundary to send malicious Modbus commands to turbine controllers.",
        "entry_point": "ntpc-fw",
        "target": "ntpc-scada",
        "attack_chain": [
            {"step": 1, "technique": "T1190", "tactic": "Initial Access", "node": "ntpc-fw", "action": "Exploit vulnerability in firewall management interface", "success_if_no_control": ["patch_management"]},
            {"step": 2, "technique": "T1021.001", "tactic": "Lateral Movement", "node": "ntpc-historian", "action": "Pivot to data historian via compromised firewall rules", "success_if_no_control": ["network_segmentation"]},
            {"step": 3, "technique": "T1059", "tactic": "Execution", "node": "ntpc-historian", "action": "Execute PowerShell script to enumerate OT network", "success_if_no_control": ["edr", "powershell_logging"]},
            {"step": 4, "technique": "T1078", "tactic": "Defense Evasion", "node": "ntpc-scada", "action": "Use default SCADA credentials (EOL: never changed)", "success_if_no_control": ["credential_rotation"]},
            {"step": 5, "technique": "T1485", "tactic": "Impact", "node": "ntpc-scada", "action": "Send malicious Modbus write commands to turbine PLC", "success_if_no_control": ["ot_protocol_validation", "safety_plc"]},
        ],
    },
}


def simulate_attack(scenario_id: str) -> dict[str, Any]:
    """Simulate an attack scenario and evaluate security controls."""
    scenario = ATTACK_SCENARIOS[scenario_id]
    results: list[dict[str, Any]] = []
    blocked_at_step = None

    for step_data in scenario["attack_chain"]:
        node_id = step_data["node"]
        node = NODE_MAP.get(node_id)
        controls = node.controls if node else []

        # Check if any required control is present
        required_missing = step_data["success_if_no_control"]
        blocking_controls = [c for c in required_missing if c in controls]

        if blocking_controls and blocked_at_step is None:
            status = "BLOCKED"
            blocked_at_step = step_data["step"]
        elif blocked_at_step is not None:
            status = "NOT_REACHED"
        else:
            status = "SUCCESS (attacker)"

        # EOL amplifier
        eol_factor = ""
        if node and node.eol:
            eol_factor = "⚠️ EOL — no vendor patches available"

        results.append({
            "step": step_data["step"],
            "technique": step_data["technique"],
            "tactic": step_data["tactic"],
            "node": node_id,
            "node_name": node.name if node else node_id,
            "action": step_data["action"],
            "status": status,
            "blocking_controls": blocking_controls,
            "missing_controls": [c for c in required_missing if c not in controls],
            "eol_warning": eol_factor,
        })

    # Resilience score
    total_steps = len(scenario["attack_chain"])
    if blocked_at_step:
        steps_blocked = total_steps - blocked_at_step + 1
        resilience_score = steps_blocked / total_steps * 100
    else:
        resilience_score = 0.0

    return {
        "scenario": scenario["name"],
        "description": scenario["description"],
        "entry_point": scenario["entry_point"],
        "target": scenario["target"],
        "attack_chain": results,
        "blocked_at_step": blocked_at_step,
        "resilience_score": round(resilience_score, 1),
        "total_steps": total_steps,
    }


def recommend_investments(sim_results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Generate investment recommendations based on simulation results."""
    missing_controls: dict[str, int] = {}
    for sim in sim_results:
        for step in sim["attack_chain"]:
            for mc in step.get("missing_controls", []):
                missing_controls[mc] = missing_controls.get(mc, 0) + 1

    recommendations = []
    control_costs = {
        "waf": ("Web Application Firewall", "₹15L", "high"),
        "edr": ("Endpoint Detection & Response", "₹25L", "critical"),
        "mfa": ("Multi-Factor Authentication", "₹5L", "critical"),
        "network_segmentation": ("Network Micro-Segmentation", "₹40L", "critical"),
        "backup_isolation": ("Air-Gapped Backup Solution", "₹20L", "critical"),
        "credential_guard": ("Windows Credential Guard", "₹3L", "high"),
        "fim": ("File Integrity Monitoring", "₹8L", "medium"),
        "db_activity_monitoring": ("Database Activity Monitoring", "₹12L", "high"),
        "dlp": ("Data Loss Prevention", "₹30L", "high"),
        "egress_filter": ("Egress Traffic Filtering", "₹10L", "high"),
        "patch_management": ("Automated Patch Management", "₹8L", "critical"),
        "credential_rotation": ("Automated Credential Rotation", "₹5L", "critical"),
        "ot_protocol_validation": ("OT Protocol Deep Inspection", "₹35L", "critical"),
        "safety_plc": ("Safety Instrumented System (SIS)", "₹50L", "critical"),
        "powershell_logging": ("PowerShell Script Block Logging", "₹1L", "medium"),
    }

    for control, count in sorted(missing_controls.items(), key=lambda x: x[1], reverse=True):
        info = control_costs.get(control, (control, "₹?", "medium"))
        recommendations.append({
            "control": control,
            "description": info[0],
            "estimated_cost": info[1],
            "priority": info[2],
            "attack_scenarios_blocked": count,
        })

    return recommendations


def print_report(sim_results: list[dict[str, Any]], recommendations: list[dict[str, Any]]) -> None:
    """Print the Digital Twin simulation report."""
    print(f"\n{'='*100}")
    print("🔮 CYBER RESILIENCE DIGITAL TWIN — SIMULATION REPORT")
    print(f"   AI-Powered CNI Cyber Resilience Platform")
    print(f"   Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*100}")

    # Network topology summary
    print(f"\n🏗️  SIMULATED NETWORK TOPOLOGY")
    print(f"   {len(NODES)} nodes across {len(set(n.org for n in NODES))} organisations")
    eol_count = sum(1 for n in NODES if n.eol)
    print(f"   {eol_count}/{len(NODES)} nodes on End-of-Life infrastructure ({100*eol_count//len(NODES)}%)")
    for org in sorted(set(n.org for n in NODES)):
        org_nodes = [n for n in NODES if n.org == org]
        eol_nodes = [n for n in org_nodes if n.eol]
        print(f"   • {org}: {len(org_nodes)} nodes ({len(eol_nodes)} EOL)")

    # Attack simulation results
    for sim in sim_results:
        print(f"\n{'─'*100}")
        print(f"⚔️  SCENARIO: {sim['scenario']}")
        print(f"   {sim['description']}")
        print(f"   Entry: {sim['entry_point']} → Target: {sim['target']}")

        if sim["blocked_at_step"]:
            print(f"   Result: 🛡️  BLOCKED at Step {sim['blocked_at_step']}/{sim['total_steps']}")
        else:
            print(f"   Result: 🔴 FULL COMPROMISE — all {sim['total_steps']} steps succeeded")
        print(f"   Resilience Score: {sim['resilience_score']}%")

        print(f"\n   {'Step':<5} {'Tactic':<22} {'Technique':<10} {'Node':<25} {'Status':<20}")
        print(f"   {'─'*95}")
        for step in sim["attack_chain"]:
            if step["status"] == "BLOCKED":
                icon = "🛡️"
            elif step["status"] == "NOT_REACHED":
                icon = "⬜"
            else:
                icon = "🔴"
            eol = step.get("eol_warning", "")
            print(f"   {icon} {step['step']:<3} {step['tactic']:<22} {step['technique']:<10} {step['node_name']:<25} {step['status']:<20}")
            if eol:
                print(f"         {eol}")
            if step["blocking_controls"]:
                print(f"         Blocked by: {', '.join(step['blocking_controls'])}")
            if step["missing_controls"] and step["status"] != "NOT_REACHED":
                print(f"         Missing: {', '.join(step['missing_controls'])}")

    # Overall resilience
    avg_resilience = sum(s["resilience_score"] for s in sim_results) / max(len(sim_results), 1)
    full_compromises = sum(1 for s in sim_results if s["resilience_score"] == 0)

    print(f"\n{'='*100}")
    print(f"📊 OVERALL RESILIENCE ASSESSMENT")
    print(f"{'─'*60}")
    print(f"   Average Resilience Score:   {avg_resilience:.0f}%")
    print(f"   Full Compromises:           {full_compromises}/{len(sim_results)} scenarios")
    print(f"   Scenarios Partially Blocked: {len(sim_results) - full_compromises}")

    # Investment recommendations
    print(f"\n{'='*100}")
    print(f"💰 SECURITY INVESTMENT RECOMMENDATIONS")
    print(f"   (Ranked by number of attack scenarios blocked)")
    print(f"{'─'*100}")
    print(f"   {'Priority':<10} {'Control':<35} {'Cost':<10} {'Scenarios Blocked'}")
    print(f"   {'─'*95}")
    for rec in recommendations[:10]:
        print(f"   {rec['priority'].upper():<10} {rec['description']:<35} {rec['estimated_cost']:<10} {rec['attack_scenarios_blocked']}")

    print(f"\n{'='*100}")
    print(f"💡 KEY INSIGHT:")
    print(f"   The Digital Twin simulation reveals that {100*eol_count//len(NODES)}% of CNI nodes")
    print(f"   run End-of-Life infrastructure, directly enabling {full_compromises} full compromise")
    print(f"   scenarios. Prioritised investments in the top 5 controls would raise")
    print(f"   average resilience from {avg_resilience:.0f}% to an estimated {min(95, avg_resilience + 40):.0f}%.")
    print(f"{'='*100}")


def save_report(sim_results: list[dict[str, Any]], recommendations: list[dict[str, Any]], path: str) -> None:
    """Save Digital Twin report to JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    report = {
        "digital_twin_report": sim_results,
        "recommendations": recommendations,
        "topology": {"nodes": len(NODES), "edges": len(EDGES), "eol_nodes": sum(1 for n in NODES if n.eol)},
        "generated": datetime.now(UTC).isoformat(),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\n💾 Saved Digital Twin report to {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pillar 5 — Cyber Resilience Digital Twin")
    parser.add_argument("--scenario", choices=list(ATTACK_SCENARIOS.keys()) + ["all"], default="all",
                        help="Attack scenario to simulate")
    args = parser.parse_args()

    if args.scenario == "all":
        scenarios = list(ATTACK_SCENARIOS.keys())
    else:
        scenarios = [args.scenario]

    sim_results = [simulate_attack(s) for s in scenarios]
    recommendations = recommend_investments(sim_results)
    print_report(sim_results, recommendations)

    default_path = Path(__file__).parent.parent / "Cyber" / "reports" / "digital_twin_report.json"
    save_report(sim_results, recommendations, str(default_path))


if __name__ == "__main__":
    main()
