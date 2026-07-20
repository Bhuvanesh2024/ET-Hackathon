#!/usr/bin/env python3
"""
Ingest CISA Known Exploited Vulnerabilities (KEV) catalog into AiSOC.

Fetches the full KEV JSON feed from CISA, converts each vulnerability
into an AiSOC-compatible alert event, and submits them to the running
AiSOC ingest API in batches.

Usage:
    python scripts/ingest_cisa_kev.py                      # ingest all KEV entries
    python scripts/ingest_cisa_kev.py --limit 50           # ingest first 50 entries
    python scripts/ingest_cisa_kev.py --recent 30          # only entries added in last 30 days
    python scripts/ingest_cisa_kev.py --api-url http://localhost:8000  # custom API URL
    python scripts/ingest_cisa_kev.py --offline            # use the bundled sample catalog
    python scripts/ingest_cisa_kev.py --from-file PATH     # use a local catalog JSON

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

# Windows console encoding fix (cp1252 cannot encode emoji)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

# ─── Constants ────────────────────────────────────────────────────────────────

CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
# Offline sample of the catalog above — real entries, real schema, curated subset.
# Keeps demos and tests reproducible without reaching out to cisa.gov.
SAMPLE_CATALOG_PATH = (
    Path(__file__).resolve().parent.parent / "examples" / "datasets" / "cisa-kev-catalog-sample.json"
)
DEFAULT_API_URL = "http://localhost:8000"
DEFAULT_INGEST_URL = "http://localhost:8083"
BATCH_SIZE = 25
DEFAULT_TENANT_ID = "00000000-0000-0000-0000-000000000000"

# CWE → MITRE ATT&CK rough mapping for the most common CWEs in KEV
CWE_TO_TECHNIQUE: dict[str, str] = {
    "CWE-78": "T1059",       # OS Command Injection → Command and Scripting Interpreter
    "CWE-79": "T1189",       # XSS → Drive-by Compromise
    "CWE-89": "T1190",       # SQL Injection → Exploit Public-Facing Application
    "CWE-94": "T1059",       # Code Injection → Command and Scripting Interpreter
    "CWE-119": "T1203",      # Buffer Overflow → Exploitation for Client Execution
    "CWE-120": "T1203",      # Buffer Overflow → Exploitation for Client Execution
    "CWE-121": "T1203",      # Stack Buffer Overflow
    "CWE-122": "T1203",      # Heap Buffer Overflow
    "CWE-125": "T1203",      # Out-of-bounds Read
    "CWE-190": "T1203",      # Integer Overflow
    "CWE-200": "T1005",      # Information Exposure → Data from Local System
    "CWE-269": "T1068",      # Improper Privilege Management → Exploitation for Privilege Escalation
    "CWE-276": "T1068",      # Incorrect Default Permissions
    "CWE-287": "T1078",      # Improper Authentication → Valid Accounts
    "CWE-306": "T1078",      # Missing Authentication for Critical Function
    "CWE-352": "T1189",      # CSRF → Drive-by Compromise
    "CWE-416": "T1203",      # Use After Free
    "CWE-434": "T1505.003",  # Unrestricted Upload → Web Shell
    "CWE-502": "T1059",      # Deserialization of Untrusted Data
    "CWE-611": "T1190",      # XXE → Exploit Public-Facing Application
    "CWE-787": "T1203",      # Out-of-bounds Write
    "CWE-862": "T1068",      # Missing Authorization → Privilege Escalation
    "CWE-918": "T1190",      # SSRF → Exploit Public-Facing Application
    "CWE-1220": "T1068",     # Insufficient Granularity of Access Control
}

# Severity mapping based on vulnerability characteristics
RANSOMWARE_SEVERITY = "critical"
OVERDUE_SEVERITY = "high"
UPCOMING_SEVERITY = "high"
DEFAULT_SEVERITY = "medium"


def _determine_severity(entry: dict[str, Any]) -> str:
    """Determine alert severity based on KEV entry properties."""
    # Known ransomware use → critical
    if entry.get("knownRansomwareCampaignUse", "Unknown") == "Known":
        return RANSOMWARE_SEVERITY

    # Past due date → high
    due_date_str = entry.get("dueDate", "")
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").replace(tzinfo=UTC)
            now = datetime.now(UTC)
            if due_date < now:
                return OVERDUE_SEVERITY
            if (due_date - now).days <= 14:
                return UPCOMING_SEVERITY
        except ValueError:
            pass

    return DEFAULT_SEVERITY


def _get_mitre_technique(entry: dict[str, Any]) -> str:
    """Map CWE from KEV entry to MITRE ATT&CK technique ID."""
    cwes = entry.get("cwes", [])
    for cwe in cwes:
        if cwe in CWE_TO_TECHNIQUE:
            return CWE_TO_TECHNIQUE[cwe]
    # Default: Exploit Public-Facing Application
    return "T1190"


def kev_to_alert_event(entry: dict[str, Any]) -> dict[str, Any]:
    """Convert a single KEV catalog entry to an AiSOC alert event."""
    cve_id = entry.get("cveID", "UNKNOWN")
    vendor = entry.get("vendorProject", "Unknown")
    product = entry.get("product", "Unknown")
    vuln_name = entry.get("vulnerabilityName", "")
    description = entry.get("shortDescription", "")
    date_added = entry.get("dateAdded", "")
    due_date = entry.get("dueDate", "")
    required_action = entry.get("requiredAction", "")
    ransomware = entry.get("knownRansomwareCampaignUse", "Unknown")
    notes = entry.get("notes", "")
    cwes = entry.get("cwes", [])

    severity = _determine_severity(entry)
    technique = _get_mitre_technique(entry)

    # Build a deterministic UUID from CVE ID for idempotency
    event_uuid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cisa-kev:{cve_id}"))

    return {
        "uuid": event_uuid,
        "published": f"{date_added}T00:00:00.000Z" if date_added else datetime.now(UTC).isoformat(),
        "eventType": "vulnerability.kev.detected",
        "displayMessage": f"CISA KEV: {vuln_name}",
        "severity": severity.upper(),
        "category": "vulnerability",
        "source": "cisa-kev",
        "actor": {
            "id": f"cisa-kev-{cve_id}",
            "type": "Vulnerability",
            "alternateId": cve_id,
            "displayName": vuln_name,
        },
        "client": {
            "vendorProject": vendor,
            "product": product,
        },
        "outcome": {
            "result": "ACTIVE_EXPLOITATION",
            "reason": f"Listed in CISA KEV catalog on {date_added}",
        },
        "debugContext": {
            "debugData": {
                "cveID": cve_id,
                "vendorProject": vendor,
                "product": product,
                "vulnerabilityName": vuln_name,
                "shortDescription": description,
                "dateAdded": date_added,
                "dueDate": due_date,
                "requiredAction": required_action,
                "knownRansomwareCampaignUse": ransomware,
                "notes": notes,
                "cwes": cwes,
                "mitreTechnique": technique,
                "severity": severity,
            }
        },
        "tags": [
            "cisa-kev",
            "exploited-in-the-wild",
            cve_id.lower(),
            vendor.lower().replace(" ", "-"),
        ]
        + ([f"ransomware:{ransomware.lower()}"] if ransomware == "Known" else [])
        + [cwe.lower() for cwe in cwes],
    }


def _describe_catalog(data: dict[str, Any], origin: str) -> dict[str, Any]:
    count = data.get("count", len(data.get("vulnerabilities", [])))
    version = data.get("catalogVersion", "unknown")
    released = data.get("dateReleased", "unknown")
    print(f"✅ {origin} catalog v{version} (released {released}) — {count} vulnerabilities")
    return data


def fetch_kev_catalog(url: str = CISA_KEV_URL) -> dict[str, Any]:
    """Fetch the full CISA KEV catalog."""
    print(f"📡 Fetching CISA KEV catalog from {url}...")
    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
        data = resp.json()
    return _describe_catalog(data, "Fetched")


def load_kev_catalog(path: Path) -> dict[str, Any]:
    """Load a KEV catalog from a local JSON file (same schema as the CISA feed)."""
    print(f"📂 Loading CISA KEV catalog from {path}...")
    if not path.is_file():
        print(f"❌ Catalog file not found: {path}")
        sys.exit(1)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"❌ Catalog file is not valid JSON: {exc}")
        sys.exit(1)
    return _describe_catalog(data, "Loaded")


def filter_entries(
    entries: list[dict[str, Any]],
    recent_days: int | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Filter KEV entries by recency and/or limit."""
    if recent_days is not None:
        cutoff = (datetime.now(UTC) - timedelta(days=recent_days)).strftime("%Y-%m-%d")
        entries = [e for e in entries if e.get("dateAdded", "") >= cutoff]
        print(f"🔍 Filtered to {len(entries)} entries added in the last {recent_days} days")

    if limit is not None:
        entries = entries[:limit]
        print(f"🔍 Limited to {limit} entries")

    return entries


def submit_to_api(
    events: list[dict[str, Any]],
    api_url: str = DEFAULT_API_URL,
    ingest_url: str = DEFAULT_INGEST_URL,
    tenant_id: str = DEFAULT_TENANT_ID,
) -> dict[str, int]:
    """Submit alert events to the AiSOC API in batches."""
    stats = {"submitted": 0, "failed": 0, "batches": 0}

    # Try ingest endpoint first (if ingest-worker is running), fall back to API
    urls_to_try = [
        (f"{ingest_url}/v1/ingest/batch", "ingest-worker"),
        (f"{api_url}/api/v1/alerts/ingest", "api"),
    ]

    working_url = None
    working_service = None

    ingest_body_base = {
        "connector_id": "cisa-kev-feed",
        # Matches the cisa_kev profile in services/ingest (OCSF 2002 Vulnerability
        # Finding). An unknown type falls back to a generic Network Activity
        # profile with no severity map, and fusion drops the events as unpromotable.
        "connector_type": "cisa_kev",
    }

    for url, service in urls_to_try:
        try:
            with httpx.Client(timeout=10.0) as client:
                test_resp = client.post(
                    url,
                    json={**ingest_body_base, "events": []},
                    headers={"X-Tenant-ID": tenant_id},
                )
                if test_resp.status_code < 500:
                    working_url = url
                    working_service = service
                    break
        except httpx.ConnectError:
            continue

    if not working_url:
        print("❌ Cannot reach AiSOC API or ingest-worker. Is the dev stack running?")
        print("   Try: docker compose up -d   OR   aisoc serve")
        return stats

    print(f"🔗 Using {working_service} endpoint: {working_url}")

    with httpx.Client(timeout=30.0) as client:
        for i in range(0, len(events), BATCH_SIZE):
            batch = events[i : i + BATCH_SIZE]
            stats["batches"] += 1

            try:
                resp = client.post(
                    working_url,
                    json={**ingest_body_base, "events": batch},
                    headers={
                        "X-Tenant-ID": tenant_id,
                        "Content-Type": "application/json",
                    },
                )
                if resp.status_code < 400:
                    stats["submitted"] += len(batch)
                    batch_num = stats["batches"]
                    total_batches = (len(events) + BATCH_SIZE - 1) // BATCH_SIZE
                    print(
                        f"  📦 Batch {batch_num}/{total_batches}: "
                        f"submitted {len(batch)} events ({stats['submitted']}/{len(events)} total)"
                    )
                else:
                    stats["failed"] += len(batch)
                    print(
                        f"  ⚠️  Batch {stats['batches']} failed: "
                        f"HTTP {resp.status_code} — {resp.text[:200]}"
                    )
            except Exception as exc:
                stats["failed"] += len(batch)
                print(f"  ❌ Batch {stats['batches']} error: {exc}")

    return stats


def save_events_locally(events: list[dict[str, Any]], output_path: str) -> None:
    """Save generated events to a local JSON file for inspection."""
    payload = {
        "_description": (
            "CISA KEV catalog converted to AiSOC alert events. "
            "Generated by scripts/ingest_cisa_kev.py."
        ),
        "_usage": "aisoc submit <this-file>",
        "events": events,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"💾 Saved {len(events)} events to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ingest CISA KEV catalog into AiSOC",
        prog="python scripts/ingest_cisa_kev.py",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of KEV entries to ingest",
    )
    parser.add_argument(
        "--recent",
        type=int,
        default=None,
        help="Only ingest entries added in the last N days",
    )
    parser.add_argument(
        "--api-url",
        default=DEFAULT_API_URL,
        help=f"AiSOC API base URL (default: {DEFAULT_API_URL})",
    )
    parser.add_argument(
        "--ingest-url",
        default=DEFAULT_INGEST_URL,
        help=f"AiSOC ingest-worker URL (default: {DEFAULT_INGEST_URL})",
    )
    parser.add_argument(
        "--save-only",
        metavar="PATH",
        default=None,
        help="Save events to a JSON file instead of submitting to the API",
    )
    parser.add_argument(
        "--tenant-id",
        default=DEFAULT_TENANT_ID,
        help="Tenant ID for multi-tenant deployments",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--from-file",
        metavar="PATH",
        type=Path,
        default=None,
        help="Read the catalog from a local JSON file instead of fetching from CISA",
    )
    source.add_argument(
        "--offline",
        action="store_true",
        help=f"Use the bundled sample catalog ({SAMPLE_CATALOG_PATH.name}) instead of fetching",
    )
    args = parser.parse_args()

    # Source: local file, bundled sample, or the live CISA feed
    if args.from_file is not None:
        catalog = load_kev_catalog(args.from_file)
    elif args.offline:
        catalog = load_kev_catalog(SAMPLE_CATALOG_PATH)
    else:
        catalog = fetch_kev_catalog()
    entries = catalog.get("vulnerabilities", [])

    if not entries:
        print("❌ No vulnerabilities found in KEV catalog")
        sys.exit(1)

    # Filter
    entries = filter_entries(entries, recent_days=args.recent, limit=args.limit)

    # Convert
    print(f"\n🔄 Converting {len(entries)} KEV entries to AiSOC alert events...")
    events = [kev_to_alert_event(e) for e in entries]

    # Severity breakdown
    severity_counts: dict[str, int] = {}
    ransomware_count = 0
    for entry in entries:
        sev = _determine_severity(entry)
        severity_counts[sev] = severity_counts.get(sev, 0) + 1
        if entry.get("knownRansomwareCampaignUse", "Unknown") == "Known":
            ransomware_count += 1

    print("\n📊 Severity breakdown:")
    for sev in ["critical", "high", "medium", "low", "info"]:
        if sev in severity_counts:
            print(f"   {sev.upper():>10}: {severity_counts[sev]}")
    print(f"   {'RANSOMWARE':>10}: {ransomware_count}")

    # Vendor breakdown (top 10)
    vendor_counts: dict[str, int] = {}
    for entry in entries:
        vendor = entry.get("vendorProject", "Unknown")
        vendor_counts[vendor] = vendor_counts.get(vendor, 0) + 1
    top_vendors = sorted(vendor_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    print("\n🏢 Top vendors:")
    for vendor, count in top_vendors:
        print(f"   {vendor:>30}: {count}")

    print()

    # Save or submit
    if args.save_only:
        save_events_locally(events, args.save_only)
    else:
        stats = submit_to_api(
            events,
            api_url=args.api_url,
            ingest_url=args.ingest_url,
            tenant_id=args.tenant_id,
        )
        print(f"\n{'='*60}")
        print(f"✅ Ingestion complete!")
        print(f"   Submitted: {stats['submitted']}")
        print(f"   Failed:    {stats['failed']}")
        print(f"   Batches:   {stats['batches']}")
        print(f"{'='*60}")

        if stats["failed"] > 0:
            print("\n⚠️  Some batches failed. Check the API logs:")
            print("   docker logs aisoc-api --tail 50")

    print("\n🔗 View results:")
    print(f"   Dashboard:    {args.api_url.replace(':8000', ':3000')}/dashboard")
    print(f"   Alerts:       {args.api_url.replace(':8000', ':3000')}/alerts")
    print(f"   API Health:   {args.api_url}/health")


if __name__ == "__main__":
    main()
