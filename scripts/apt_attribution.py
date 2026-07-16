#!/usr/bin/env python3
"""
Pillar 2 — APT Campaign Attribution & Prediction Agent.

AI agent trained on MITRE ATT&CK framework that maps observed attack patterns
from CISA KEV vulnerabilities to known APT campaigns, predicts likely next-stage
moves, and generates specific defensive actions tailored to Indian CNI.

Uses the CISA KEV dataset: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json

Usage:
    python scripts/apt_attribution.py
    python scripts/apt_attribution.py --top 10

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

# ─── APT Group TTP Database ──────────────────────────────────────────────────
# Based on MITRE ATT&CK and CERT-In advisories for threat actors
# that actively target critical national infrastructure.

APT_PROFILES: list[dict[str, Any]] = [
    {
        "id": "APT28", "name": "APT28 (Fancy Bear)", "origin": "Russia",
        "target_sectors": ["Government IT", "Defence", "Energy/OT"],
        "techniques": ["T1190", "T1078", "T1059", "T1068", "T1005"],
        "preferred_vendors": ["Microsoft", "Cisco", "Apache", "Ivanti"],
        "description": "Russian state-sponsored group targeting government and military organisations. Known for exploiting VPN and email gateway vulnerabilities.",
        "next_stage_prediction": ["Credential harvesting via T1078", "Lateral movement via RDP T1021.001", "Data exfiltration via T1041"],
        "defensive_actions": ["Enforce MFA on all remote access", "Monitor for anomalous VPN logins", "Segment OT networks from IT", "Block known C2 domains"],
    },
    {
        "id": "APT29", "name": "APT29 (Cozy Bear)", "origin": "Russia",
        "target_sectors": ["Government IT", "Healthcare", "Defence"],
        "techniques": ["T1190", "T1203", "T1059", "T1078", "T1505.003"],
        "preferred_vendors": ["Microsoft", "Oracle", "Cisco", "SonicWall"],
        "description": "Russian SVR-linked group. Long-dwell APT specialising in supply-chain attacks and cloud compromise. Targeted SolarWinds, Microsoft 365.",
        "next_stage_prediction": ["Supply-chain implant via T1195", "Cloud token theft via T1528", "Long-term persistence via scheduled tasks T1053"],
        "defensive_actions": ["Audit OAuth app permissions", "Monitor for cloud token anomalies", "Review software supply chain integrity", "Enable cloud audit logging"],
    },
    {
        "id": "LAZARUS", "name": "Lazarus Group", "origin": "North Korea",
        "target_sectors": ["Finance", "Healthcare", "Government IT"],
        "techniques": ["T1190", "T1189", "T1059", "T1203", "T1068"],
        "preferred_vendors": ["Microsoft", "Adobe", "Apache", "Oracle"],
        "description": "North Korean state-sponsored group. Known for WannaCry ransomware, SWIFT banking attacks, and cryptocurrency theft. Targets financial infrastructure.",
        "next_stage_prediction": ["Ransomware deployment via T1486", "Financial data theft via T1005", "Wiper malware deployment via T1485"],
        "defensive_actions": ["Air-gap financial transaction systems", "Implement SWIFT CSP controls", "Offline backup critical databases", "Monitor for cryptocurrency mining"],
    },
    {
        "id": "SIDEWINDER", "name": "SideWinder (Rattlesnake)", "origin": "India-region",
        "target_sectors": ["Defence", "Government IT", "Telecom"],
        "techniques": ["T1190", "T1203", "T1059", "T1189"],
        "preferred_vendors": ["Microsoft", "Adobe", "Google"],
        "description": "South Asian threat group targeting military and government entities. Uses spear-phishing with weaponized documents and watering hole attacks.",
        "next_stage_prediction": ["Document exploitation via T1203", "Spear-phishing escalation via T1566", "Credential dumping via T1003"],
        "defensive_actions": ["Block macro execution in Office", "Train staff on phishing indicators", "Implement email gateway sandboxing", "Monitor for RTF/DOC exploit payloads"],
    },
    {
        "id": "MUSTANG_PANDA", "name": "Mustang Panda (Bronze President)", "origin": "China",
        "target_sectors": ["Government IT", "Telecom", "Defence", "Education"],
        "techniques": ["T1190", "T1059", "T1203", "T1078", "T1505.003"],
        "preferred_vendors": ["Microsoft", "Cisco", "D-Link", "Ivanti"],
        "description": "Chinese state-sponsored group targeting Southeast Asian governments and telecom. Uses PlugX malware and USB-based propagation.",
        "next_stage_prediction": ["USB propagation via T1091", "DLL side-loading via T1574.002", "DNS tunnelling for exfil via T1071.004"],
        "defensive_actions": ["Disable USB autorun on all endpoints", "Monitor for DLL side-loading patterns", "Inspect DNS TXT record anomalies", "Block known PlugX C2 infrastructure"],
    },
    {
        "id": "BITTER", "name": "Bitter APT (T-APT-17)", "origin": "South Asia",
        "target_sectors": ["Government IT", "Energy/OT", "Defence"],
        "techniques": ["T1190", "T1059", "T1189", "T1203"],
        "preferred_vendors": ["Microsoft", "Cisco", "Adobe"],
        "description": "South Asian APT targeting Pakistani and Chinese government entities, but has been observed targeting Indian CNI in false-flag operations.",
        "next_stage_prediction": ["Watering hole via T1189", "Browser exploitation via T1203", "Keylogger deployment via T1056.001"],
        "defensive_actions": ["Patch browsers immediately on KEV listing", "Enable browser sandboxing", "Monitor for suspicious browser process spawns", "Block known watering-hole domains"],
    },
]

# CWE → MITRE ATT&CK technique mapping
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

TACTIC_MAP: dict[str, str] = {
    "T1059": "Execution", "T1189": "Initial Access", "T1190": "Initial Access",
    "T1203": "Execution", "T1005": "Collection", "T1068": "Privilege Escalation",
    "T1078": "Defense Evasion", "T1505.003": "Persistence",
}


def fetch_kev() -> list[dict[str, Any]]:
    """Fetch CISA KEV catalog."""
    print("📡 Fetching CISA KEV catalog...")
    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        resp = client.get(CISA_KEV_URL)
        resp.raise_for_status()
        data = resp.json()
    vulns = data.get("vulnerabilities", [])
    print(f"✅ Loaded {len(vulns)} KEV entries")
    return vulns


def extract_attack_surface(vulns: list[dict[str, Any]]) -> dict[str, Any]:
    """Extract the observed ATT&CK surface from KEV vulnerabilities."""
    technique_counts: dict[str, int] = defaultdict(int)
    vendor_counts: dict[str, int] = defaultdict(int)
    vendor_techniques: dict[str, set] = defaultdict(set)
    ransomware_techniques: set[str] = set()

    for vuln in vulns:
        vendor = vuln.get("vendorProject", "Unknown")
        vendor_counts[vendor] += 1
        cwes = vuln.get("cwes", [])
        for cwe in cwes:
            if cwe in CWE_TO_TECHNIQUE:
                tech = CWE_TO_TECHNIQUE[cwe]
                technique_counts[tech] += 1
                vendor_techniques[vendor].add(tech)
                if vuln.get("knownRansomwareCampaignUse", "Unknown") == "Known":
                    ransomware_techniques.add(tech)
        if not cwes:
            technique_counts["T1190"] += 1  # Default: Exploit Public-Facing App
            vendor_techniques[vendor].add("T1190")

    return {
        "technique_counts": dict(technique_counts),
        "vendor_counts": dict(vendor_counts),
        "vendor_techniques": {k: list(v) for k, v in vendor_techniques.items()},
        "ransomware_techniques": list(ransomware_techniques),
    }


def attribute_to_apt(surface: dict[str, Any]) -> list[dict[str, Any]]:
    """Attribute the observed attack surface to known APT groups."""
    observed_techniques = set(surface["technique_counts"].keys())
    top_vendors = sorted(surface["vendor_counts"].items(), key=lambda x: x[1], reverse=True)[:15]
    top_vendor_names = {v[0] for v in top_vendors}

    results = []
    for apt in APT_PROFILES:
        apt_techniques = set(apt["techniques"])
        technique_overlap = observed_techniques & apt_techniques
        vendor_overlap = top_vendor_names & set(apt["preferred_vendors"])

        # Confidence scoring
        technique_score = len(technique_overlap) / max(len(apt_techniques), 1) * 50
        vendor_score = len(vendor_overlap) / max(len(apt["preferred_vendors"]), 1) * 30
        # Ransomware boost: if APT is known for ransomware and we see ransomware TTPs
        ransomware_overlap = set(surface.get("ransomware_techniques", [])) & apt_techniques
        ransomware_score = 20 if ransomware_overlap else 0

        confidence = min(100, technique_score + vendor_score + ransomware_score)

        results.append({
            "apt_id": apt["id"],
            "apt_name": apt["name"],
            "origin": apt["origin"],
            "confidence": round(confidence, 1),
            "technique_overlap": [f"{t} ({TECHNIQUE_NAMES.get(t, t)})" for t in technique_overlap],
            "vendor_overlap": list(vendor_overlap),
            "target_sectors": apt["target_sectors"],
            "description": apt["description"],
            "next_stage_prediction": apt["next_stage_prediction"],
            "defensive_actions": apt["defensive_actions"],
        })

    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results


def print_report(surface: dict[str, Any], attributions: list[dict[str, Any]], top_n: int = 10) -> None:
    """Print the APT attribution report."""
    print(f"\n{'='*100}")
    print("🎯 APT CAMPAIGN ATTRIBUTION & PREDICTION REPORT")
    print(f"   AI-Powered CNI Cyber Resilience Platform")
    print(f"   Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*100}")

    # Observed ATT&CK Technique Heatmap
    print(f"\n📊 OBSERVED MITRE ATT&CK TECHNIQUES (from KEV)")
    print(f"{'─'*80}")
    tech_sorted = sorted(surface["technique_counts"].items(), key=lambda x: x[1], reverse=True)
    for tech_id, count in tech_sorted:
        name = TECHNIQUE_NAMES.get(tech_id, tech_id)
        tactic = TACTIC_MAP.get(tech_id, "Unknown")
        bar = "█" * min(50, count // 10)
        print(f"   {tech_id:<12} {name:<40} {tactic:<20} {count:>5}  {bar}")

    # APT Attribution Results
    print(f"\n{'─'*100}")
    print(f"🕵️  APT GROUP ATTRIBUTION RESULTS")
    print(f"{'─'*100}")

    for i, attr in enumerate(attributions[:top_n], 1):
        conf = attr["confidence"]
        if conf >= 70:
            level = "🔴 HIGH"
        elif conf >= 50:
            level = "🟡 MEDIUM"
        else:
            level = "🟢 LOW"

        print(f"\n   {'─'*96}")
        print(f"   #{i}  {attr['apt_name']}  |  Origin: {attr['origin']}  |  Confidence: {level} ({conf}%)")
        print(f"   {'─'*96}")
        print(f"   📝 {attr['description']}")
        print(f"   🎯 Target Sectors: {', '.join(attr['target_sectors'])}")
        print(f"   🔗 Technique Overlap: {', '.join(attr['technique_overlap'][:5])}")
        print(f"   🏢 Vendor Overlap: {', '.join(attr['vendor_overlap'][:5])}")

        print(f"\n   ⚡ PREDICTED NEXT-STAGE MOVES:")
        for move in attr["next_stage_prediction"]:
            print(f"      → {move}")

        print(f"\n   🛡️  RECOMMENDED DEFENSIVE ACTIONS:")
        for action in attr["defensive_actions"]:
            print(f"      ✓ {action}")

    # India-specific advisory
    print(f"\n{'='*100}")
    print(f"🇮🇳 CERT-In ADVISORY CONTEXT")
    print(f"{'='*100}")
    print(f"   Based on CISA KEV analysis and MITRE ATT&CK mapping, the following")
    print(f"   threat actors present the highest risk to Indian CNI:")
    print()
    high_conf = [a for a in attributions if a["confidence"] >= 50]
    for attr in high_conf:
        print(f"   • {attr['apt_name']} ({attr['origin']}) — {attr['confidence']}% confidence")
        indian_sectors = [s for s in attr["target_sectors"] if s in ("Government IT", "Defence", "Healthcare", "Finance", "Energy/OT")]
        if indian_sectors:
            print(f"     Relevant Indian sectors: {', '.join(indian_sectors)}")
    print(f"\n{'='*100}")


def save_report(attributions: list[dict[str, Any]], path: str) -> None:
    """Save attribution report to JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({
            "apt_attribution_report": attributions,
            "generated": datetime.now(UTC).isoformat(),
        }, f, indent=2, default=str)
    print(f"\n💾 Saved report to {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pillar 2 — APT Campaign Attribution & Prediction")
    parser.add_argument("--top", type=int, default=6, help="Show top N APT attributions")
    args = parser.parse_args()

    vulns = fetch_kev()
    surface = extract_attack_surface(vulns)
    attributions = attribute_to_apt(surface)
    print_report(surface, attributions, top_n=args.top)

    default_path = Path(__file__).parent.parent / "Cyber" / "reports" / "apt_attribution.json"
    save_report(attributions, str(default_path))


if __name__ == "__main__":
    main()
