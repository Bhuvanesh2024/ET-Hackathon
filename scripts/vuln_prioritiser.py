#!/usr/bin/env python3
"""
Pillar 4 — Government Infrastructure Vulnerability Prioritisation.

AI agent that maps the organisation's asset inventory against live CVE feeds
(CISA KEV), contextualises exploitability given network topology and threat
actor profiles, and generates a dynamic, risk-ranked remediation queue.

Uses the CISA KEV dataset: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json

Usage:
    python scripts/vuln_prioritiser.py
    python scripts/vuln_prioritiser.py --top 20
    python scripts/vuln_prioritiser.py --save-csv Cyber/reports/remediation_queue.csv

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

# ─── Constants ────────────────────────────────────────────────────────────────

CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

# Indian CNI Asset Inventory — simulated government infrastructure
# Based on problem statement references to AIIMS, CBSE, and public sector IT
ASSET_INVENTORY: list[dict[str, Any]] = [
    {"host": "AIIMS-HIS-01", "org": "AIIMS Delhi", "sector": "Healthcare", "os": "Windows Server 2012 R2", "eol": True, "criticality": "critical", "vendors": ["Microsoft", "Oracle", "Adobe"]},
    {"host": "AIIMS-PACS-02", "org": "AIIMS Delhi", "sector": "Healthcare", "os": "Windows Server 2016", "eol": False, "criticality": "critical", "vendors": ["Microsoft", "Oracle"]},
    {"host": "AIIMS-EMR-03", "org": "AIIMS Delhi", "sector": "Healthcare", "os": "Linux RHEL 7", "eol": True, "criticality": "high", "vendors": ["Linux", "Apache", "Oracle"]},
    {"host": "CBSE-EXAM-01", "org": "CBSE", "sector": "Education", "os": "Windows Server 2019", "eol": False, "criticality": "critical", "vendors": ["Microsoft", "Adobe", "Apache"]},
    {"host": "CBSE-PORTAL-02", "org": "CBSE", "sector": "Education", "os": "Linux Ubuntu 20.04", "eol": False, "criticality": "high", "vendors": ["Linux", "Apache", "Google"]},
    {"host": "CBSE-DB-03", "org": "CBSE", "sector": "Education", "os": "Windows Server 2012 R2", "eol": True, "criticality": "critical", "vendors": ["Microsoft", "Oracle"]},
    {"host": "NIC-GW-01", "org": "NIC", "sector": "Government IT", "os": "Linux CentOS 7", "eol": True, "criticality": "critical", "vendors": ["Linux", "Cisco", "Apache"]},
    {"host": "NIC-DNS-02", "org": "NIC", "sector": "Government IT", "os": "Linux RHEL 8", "eol": False, "criticality": "high", "vendors": ["Linux", "Cisco"]},
    {"host": "IRCTC-WEB-01", "org": "IRCTC", "sector": "Transport", "os": "Linux Ubuntu 22.04", "eol": False, "criticality": "high", "vendors": ["Linux", "Apache", "Google"]},
    {"host": "IRCTC-PAY-02", "org": "IRCTC", "sector": "Transport", "os": "Windows Server 2019", "eol": False, "criticality": "critical", "vendors": ["Microsoft", "Cisco"]},
    {"host": "POWER-SCADA-01", "org": "NTPC", "sector": "Energy/OT", "os": "Windows Server 2008 R2", "eol": True, "criticality": "critical", "vendors": ["Microsoft", "Cisco", "D-Link"]},
    {"host": "POWER-HMI-02", "org": "NTPC", "sector": "Energy/OT", "os": "Windows 7", "eol": True, "criticality": "critical", "vendors": ["Microsoft", "Ivanti"]},
    {"host": "DEFENCE-MAIL-01", "org": "MoD", "sector": "Defence", "os": "Linux RHEL 9", "eol": False, "criticality": "critical", "vendors": ["Linux", "Apache", "Google"]},
    {"host": "BSNL-CORE-01", "org": "BSNL", "sector": "Telecom", "os": "Linux CentOS 8", "eol": True, "criticality": "high", "vendors": ["Linux", "Cisco", "Ivanti"]},
    {"host": "RBI-TXN-01", "org": "RBI", "sector": "Finance", "os": "Linux RHEL 8", "eol": False, "criticality": "critical", "vendors": ["Linux", "Oracle", "Cisco"]},
]

# CWE → MITRE ATT&CK mapping (same as ingest_cisa_kev.py)
CWE_TO_TECHNIQUE: dict[str, str] = {
    "CWE-78": "T1059", "CWE-79": "T1189", "CWE-89": "T1190", "CWE-94": "T1059",
    "CWE-119": "T1203", "CWE-120": "T1203", "CWE-121": "T1203", "CWE-122": "T1203",
    "CWE-125": "T1203", "CWE-190": "T1203", "CWE-200": "T1005", "CWE-269": "T1068",
    "CWE-276": "T1068", "CWE-287": "T1078", "CWE-306": "T1078", "CWE-352": "T1189",
    "CWE-416": "T1203", "CWE-434": "T1505.003", "CWE-502": "T1059", "CWE-611": "T1190",
    "CWE-787": "T1203", "CWE-862": "T1068", "CWE-918": "T1190", "CWE-1220": "T1068",
}

TECHNIQUE_NAMES: dict[str, str] = {
    "T1059": "Command & Scripting Interpreter", "T1189": "Drive-by Compromise",
    "T1190": "Exploit Public-Facing Application", "T1203": "Exploitation for Client Execution",
    "T1005": "Data from Local System", "T1068": "Exploitation for Privilege Escalation",
    "T1078": "Valid Accounts", "T1505.003": "Web Shell",
}


def fetch_kev() -> list[dict[str, Any]]:
    """Fetch CISA KEV catalog."""
    print("📡 Fetching CISA KEV catalog...")
    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        resp = client.get(CISA_KEV_URL)
        resp.raise_for_status()
        data = resp.json()
    vulns = data.get("vulnerabilities", [])
    print(f"✅ Loaded {len(vulns)} known exploited vulnerabilities (catalog v{data.get('catalogVersion', '?')})")
    return vulns


def score_vulnerability(vuln: dict[str, Any], asset: dict[str, Any]) -> dict[str, Any]:
    """Score a vulnerability against a specific asset for risk-ranked prioritisation."""
    score = 0.0
    factors: list[str] = []

    # Factor 1: Known ransomware use (highest weight)
    if vuln.get("knownRansomwareCampaignUse", "Unknown") == "Known":
        score += 40
        factors.append("RANSOMWARE_LINKED (+40)")

    # Factor 2: Remediation deadline
    due_str = vuln.get("dueDate", "")
    if due_str:
        try:
            due = datetime.strptime(due_str, "%Y-%m-%d").replace(tzinfo=UTC)
            days_overdue = (datetime.now(UTC) - due).days
            if days_overdue > 0:
                score += min(30, 10 + days_overdue // 30)
                factors.append(f"OVERDUE_{days_overdue}d (+{min(30, 10 + days_overdue // 30)})")
            elif days_overdue > -14:
                score += 15
                factors.append("DUE_WITHIN_14d (+15)")
        except ValueError:
            pass

    # Factor 3: Asset on End-of-Life infrastructure
    if asset.get("eol"):
        score += 25
        factors.append("EOL_INFRASTRUCTURE (+25)")

    # Factor 4: Asset criticality
    crit_scores = {"critical": 20, "high": 12, "medium": 6, "low": 2}
    crit = asset.get("criticality", "medium")
    score += crit_scores.get(crit, 6)
    factors.append(f"ASSET_{crit.upper()} (+{crit_scores.get(crit, 6)})")

    # Factor 5: Vendor match (vulnerability affects software on this asset)
    vendor = vuln.get("vendorProject", "")
    if vendor in asset.get("vendors", []):
        score += 15
        factors.append(f"VENDOR_MATCH:{vendor} (+15)")

    # Factor 6: MITRE technique severity boost
    cwes = vuln.get("cwes", [])
    for cwe in cwes:
        if cwe in CWE_TO_TECHNIQUE:
            tech = CWE_TO_TECHNIQUE[cwe]
            if tech in ("T1059", "T1190", "T1068"):  # High-impact techniques
                score += 5
                factors.append(f"HIGH_IMPACT_TTP:{tech} (+5)")
                break

    # Determine priority tier
    if score >= 80:
        priority = "P0-EMERGENCY"
    elif score >= 60:
        priority = "P1-CRITICAL"
    elif score >= 40:
        priority = "P2-HIGH"
    elif score >= 20:
        priority = "P3-MEDIUM"
    else:
        priority = "P4-LOW"

    return {
        "cve": vuln.get("cveID", "?"),
        "vulnerability": vuln.get("vulnerabilityName", "?"),
        "vendor": vendor,
        "product": vuln.get("product", "?"),
        "asset": asset["host"],
        "organisation": asset["org"],
        "sector": asset["sector"],
        "risk_score": round(score, 1),
        "priority": priority,
        "factors": factors,
        "remediation": vuln.get("requiredAction", "Apply vendor patch"),
        "due_date": vuln.get("dueDate", "N/A"),
        "ransomware": vuln.get("knownRansomwareCampaignUse", "Unknown"),
    }


def build_remediation_queue(vulns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build a risk-ranked remediation queue by matching vulns against asset inventory."""
    queue: list[dict[str, Any]] = []

    for vuln in vulns:
        vendor = vuln.get("vendorProject", "")
        for asset in ASSET_INVENTORY:
            if vendor in asset.get("vendors", []):
                scored = score_vulnerability(vuln, asset)
                queue.append(scored)

    # Sort by risk score descending
    queue.sort(key=lambda x: x["risk_score"], reverse=True)
    return queue


def print_report(queue: list[dict[str, Any]], top_n: int = 30) -> None:
    """Print a formatted remediation report to terminal."""
    print(f"\n{'='*100}")
    print("🛡️  VULNERABILITY PRIORITISATION — RISK-RANKED REMEDIATION QUEUE")
    print(f"    AI-Powered CNI Cyber Resilience Platform")
    print(f"    Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*100}")

    # Summary stats
    total = len(queue)
    p0 = sum(1 for q in queue if q["priority"] == "P0-EMERGENCY")
    p1 = sum(1 for q in queue if q["priority"] == "P1-CRITICAL")
    p2 = sum(1 for q in queue if q["priority"] == "P2-HIGH")
    ransomware_hits = sum(1 for q in queue if q["ransomware"] == "Known")

    print(f"\n📊 EXECUTIVE SUMMARY")
    print(f"   Total vulnerability-asset matches: {total}")
    print(f"   P0 Emergency:  {p0}")
    print(f"   P1 Critical:   {p1}")
    print(f"   P2 High:       {p2}")
    print(f"   Ransomware-linked matches: {ransomware_hits}")

    # Sector breakdown
    sectors: dict[str, int] = {}
    for q in queue:
        sec = q["sector"]
        sectors[sec] = sectors.get(sec, 0) + 1
    print(f"\n🏛️  EXPOSURE BY SECTOR:")
    for sec, count in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * min(40, count // 5)
        print(f"   {sec:<20} {count:>5} vulnerabilities  {bar}")

    # Organisation breakdown
    orgs: dict[str, int] = {}
    org_p0: dict[str, int] = {}
    for q in queue:
        org = q["organisation"]
        orgs[org] = orgs.get(org, 0) + 1
        if q["priority"] in ("P0-EMERGENCY", "P1-CRITICAL"):
            org_p0[org] = org_p0.get(org, 0) + 1
    print(f"\n🏢 EXPOSURE BY ORGANISATION:")
    for org, count in sorted(orgs.items(), key=lambda x: x[1], reverse=True):
        crit = org_p0.get(org, 0)
        print(f"   {org:<20} {count:>5} total  |  {crit:>3} P0/P1 critical")

    # Top N remediation items
    print(f"\n{'─'*100}")
    print(f"🔴 TOP {min(top_n, len(queue))} REMEDIATION PRIORITIES")
    print(f"{'─'*100}")
    print(f"{'#':<4} {'Priority':<14} {'Score':<7} {'CVE':<18} {'Asset':<20} {'Org':<12} {'Vendor':<12} {'Ransomware':<10}")
    print(f"{'─'*100}")

    for i, item in enumerate(queue[:top_n], 1):
        rw = "⚠️ YES" if item["ransomware"] == "Known" else "  No"
        print(f"{i:<4} {item['priority']:<14} {item['risk_score']:<7} {item['cve']:<18} {item['asset']:<20} {item['organisation']:<12} {item['vendor']:<12} {rw}")

    # EOL infrastructure warning
    eol_assets = [a for a in ASSET_INVENTORY if a.get("eol")]
    if eol_assets:
        print(f"\n{'─'*100}")
        print(f"⚠️  END-OF-LIFE INFRASTRUCTURE WARNING")
        print(f"   {len(eol_assets)} of {len(ASSET_INVENTORY)} assets ({100*len(eol_assets)//len(ASSET_INVENTORY)}%) run end-of-life operating systems")
        print(f"   (Problem statement: '70% of government entities operate on end-of-life IT infrastructure')")
        for a in eol_assets:
            print(f"   • {a['host']:<20} {a['os']:<25} ({a['org']})")

    print(f"\n{'='*100}")


def save_csv(queue: list[dict[str, Any]], path: str) -> None:
    """Save remediation queue to CSV."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "priority", "risk_score", "cve", "vulnerability", "vendor", "product",
            "asset", "organisation", "sector", "ransomware", "due_date", "remediation",
        ])
        writer.writeheader()
        for item in queue:
            row = {k: v for k, v in item.items() if k in writer.fieldnames}
            writer.writerow(row)
    print(f"\n💾 Saved {len(queue)} items to {path}")


def save_json(queue: list[dict[str, Any]], path: str) -> None:
    """Save remediation queue to JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"remediation_queue": queue, "generated": datetime.now(UTC).isoformat()}, f, indent=2)
    print(f"💾 Saved {len(queue)} items to {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pillar 4 — Vulnerability Prioritiser for CNI")
    parser.add_argument("--top", type=int, default=30, help="Show top N remediation items")
    parser.add_argument("--save-csv", default=None, help="Save remediation queue to CSV")
    parser.add_argument("--save-json", default=None, help="Save remediation queue to JSON")
    args = parser.parse_args()

    vulns = fetch_kev()
    queue = build_remediation_queue(vulns)
    print_report(queue, top_n=args.top)

    if args.save_csv:
        save_csv(queue, args.save_csv)
    if args.save_json:
        save_json(queue, args.save_json)

    # Default: save to Cyber/reports/
    default_csv = Path(__file__).parent.parent / "Cyber" / "reports" / "remediation_queue.csv"
    default_json = Path(__file__).parent.parent / "Cyber" / "reports" / "remediation_queue.json"
    if not args.save_csv and not args.save_json:
        save_csv(queue, str(default_csv))
        save_json(queue, str(default_json))


if __name__ == "__main__":
    main()
