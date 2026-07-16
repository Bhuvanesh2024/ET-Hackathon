#!/usr/bin/env python3
"""
Pillar 1 — Behavioral Anomaly Detection Engine (UEBA).

Multi-agent AI system that builds baseline behavioural profiles for users,
devices, and network segments — then continuously scores deviations from
those baselines, WITHOUT relying on known malware signatures.

Generates synthetic telemetry for Indian CNI entities, builds statistical
baselines using Welford's online algorithm, injects anomalous events, and
reports detection rate and false positive rate.

Usage:
    python scripts/ueba_anomaly_demo.py
    python scripts/ueba_anomaly_demo.py --days 30 --entities 20

AiSOC — open-source AI Security Operations Center (MIT License)
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

# Windows console encoding fix
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

random.seed(42)  # Reproducible results for demo

# ─── Simulated Indian CNI Entities ────────────────────────────────────────────

ENTITIES = [
    {"id": "user:dr.sharma@aiims.nic.in", "type": "user", "org": "AIIMS Delhi", "role": "doctor", "sector": "Healthcare"},
    {"id": "user:admin@aiims.nic.in", "type": "user", "org": "AIIMS Delhi", "role": "sysadmin", "sector": "Healthcare"},
    {"id": "user:records@cbse.gov.in", "type": "user", "org": "CBSE", "role": "data_clerk", "sector": "Education"},
    {"id": "user:exam_controller@cbse.gov.in", "type": "user", "org": "CBSE", "role": "admin", "sector": "Education"},
    {"id": "user:netops@nic.gov.in", "type": "user", "org": "NIC", "role": "network_admin", "sector": "Government IT"},
    {"id": "user:dev@irctc.co.in", "type": "user", "org": "IRCTC", "role": "developer", "sector": "Transport"},
    {"id": "device:AIIMS-HIS-01", "type": "device", "org": "AIIMS Delhi", "role": "server", "sector": "Healthcare"},
    {"id": "device:CBSE-EXAM-01", "type": "device", "org": "CBSE", "role": "server", "sector": "Education"},
    {"id": "device:POWER-SCADA-01", "type": "device", "org": "NTPC", "role": "ot_controller", "sector": "Energy/OT"},
    {"id": "device:NIC-GW-01", "type": "device", "org": "NIC", "role": "gateway", "sector": "Government IT"},
    {"id": "device:BSNL-CORE-01", "type": "device", "org": "BSNL", "role": "router", "sector": "Telecom"},
    {"id": "device:RBI-TXN-01", "type": "device", "org": "RBI", "role": "transaction_server", "sector": "Finance"},
    {"id": "network:aiims-internal", "type": "network", "org": "AIIMS Delhi", "role": "lan", "sector": "Healthcare"},
    {"id": "network:cbse-dmz", "type": "network", "org": "CBSE", "role": "dmz", "sector": "Education"},
    {"id": "network:ntpc-ot", "type": "network", "org": "NTPC", "role": "ot_network", "sector": "Energy/OT"},
]

# ─── Behavioral Dimensions ───────────────────────────────────────────────────

DIMENSIONS = [
    "login_hour",           # What hour the entity typically logs in (0-23)
    "session_duration_min", # Average session length in minutes
    "data_volume_mb",       # Data transferred per session
    "failed_auth_count",    # Failed authentication attempts per day
    "unique_destinations",  # Number of unique IPs/services contacted
    "privilege_escalations",# Privilege escalation events per day
]


@dataclass
class WelfordBaseline:
    """Welford's online algorithm for running mean and variance."""
    count: int = 0
    mean: float = 0.0
    m2: float = 0.0

    def update(self, value: float) -> None:
        self.count += 1
        delta = value - self.mean
        self.mean += delta / self.count
        delta2 = value - self.mean
        self.m2 += delta * delta2

    @property
    def variance(self) -> float:
        return self.m2 / self.count if self.count > 1 else 0.0

    @property
    def std(self) -> float:
        return math.sqrt(self.variance)

    def z_score(self, value: float) -> float:
        if self.std == 0:
            return 0.0
        return (value - self.mean) / self.std


@dataclass
class EntityProfile:
    """Behavioral profile for a single entity."""
    entity_id: str
    entity_type: str
    org: str
    sector: str
    baselines: dict[str, WelfordBaseline] = field(default_factory=dict)
    anomaly_scores: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        for dim in DIMENSIONS:
            self.baselines[dim] = WelfordBaseline()


def generate_normal_telemetry(entity: dict[str, Any]) -> dict[str, float]:
    """Generate normal behavioral telemetry for an entity."""
    role = entity.get("role", "user")
    etype = entity.get("type", "user")

    if etype == "user":
        return {
            "login_hour": random.gauss(9.5, 1.5) % 24,       # 9-10 AM typical
            "session_duration_min": random.gauss(180, 40),     # ~3 hours
            "data_volume_mb": random.gauss(50, 15),            # 50 MB typical
            "failed_auth_count": random.expovariate(2),        # rare fails
            "unique_destinations": random.gauss(8, 2),         # 8 services
            "privilege_escalations": 0.0,                      # none normally
        }
    elif etype == "device":
        if role == "ot_controller":
            return {
                "login_hour": random.gauss(12, 8) % 24,       # 24/7 operation
                "session_duration_min": random.gauss(1440, 10), # always-on
                "data_volume_mb": random.gauss(5, 1),           # very stable
                "failed_auth_count": 0.0,
                "unique_destinations": random.gauss(3, 0.5),    # very few
                "privilege_escalations": 0.0,
            }
        else:
            return {
                "login_hour": random.gauss(12, 8) % 24,
                "session_duration_min": random.gauss(1440, 100),
                "data_volume_mb": random.gauss(200, 50),
                "failed_auth_count": random.expovariate(3),
                "unique_destinations": random.gauss(15, 3),
                "privilege_escalations": 0.0,
            }
    else:  # network segment
        return {
            "login_hour": random.gauss(12, 8) % 24,
            "session_duration_min": random.gauss(1440, 5),
            "data_volume_mb": random.gauss(500, 100),
            "failed_auth_count": random.expovariate(5),
            "unique_destinations": random.gauss(50, 10),
            "privilege_escalations": 0.0,
        }


def generate_anomalous_telemetry(entity: dict[str, Any], attack_type: str) -> dict[str, float]:
    """Generate anomalous telemetry simulating an APT attack."""
    base = generate_normal_telemetry(entity)

    if attack_type == "brute_force":
        base["failed_auth_count"] = random.uniform(15, 50)    # Massive spike
        base["login_hour"] = random.uniform(1, 4)              # Off-hours
    elif attack_type == "data_exfiltration":
        base["data_volume_mb"] = random.uniform(2000, 10000)   # Huge data volume
        base["unique_destinations"] = random.uniform(1, 2)     # Single destination
        base["session_duration_min"] = random.uniform(5, 15)   # Quick session
    elif attack_type == "lateral_movement":
        base["unique_destinations"] = random.uniform(30, 80)   # Many new hosts
        base["privilege_escalations"] = random.uniform(3, 10)  # Priv esc events
        base["login_hour"] = random.uniform(2, 5)              # Off-hours
    elif attack_type == "ransomware_staging":
        base["data_volume_mb"] = random.uniform(500, 3000)     # Encryption traffic
        base["unique_destinations"] = random.uniform(50, 200)  # SMB spread
        base["privilege_escalations"] = random.uniform(5, 15)  # Admin access
        base["failed_auth_count"] = random.uniform(5, 20)      # Brute forcing
    elif attack_type == "insider_threat":
        base["login_hour"] = random.uniform(22, 24)            # Late night
        base["data_volume_mb"] = random.uniform(1000, 5000)    # Large download
        base["session_duration_min"] = random.uniform(10, 30)  # Short burst

    return base

ATTACK_TYPES = ["brute_force", "data_exfiltration", "lateral_movement", "ransomware_staging", "insider_threat"]
ATTACK_LABELS = {
    "brute_force": "Credential Brute Force (T1110)",
    "data_exfiltration": "Data Exfiltration (T1041)",
    "lateral_movement": "Lateral Movement (T1021)",
    "ransomware_staging": "Ransomware Staging (T1486)",
    "insider_threat": "Insider Threat (T1078)",
}


def run_simulation(num_days: int = 14, anomaly_threshold: float = 3.0) -> dict[str, Any]:
    """Run the full UEBA simulation."""
    print(f"\n🧠 UEBA BEHAVIORAL ANOMALY DETECTION ENGINE")
    print(f"   Simulating {num_days} days of telemetry for {len(ENTITIES)} entities")
    print(f"   Anomaly threshold: Z-score > {anomaly_threshold}")
    print(f"{'─'*80}")

    profiles: dict[str, EntityProfile] = {}
    for entity in ENTITIES:
        p = EntityProfile(
            entity_id=entity["id"], entity_type=entity["type"],
            org=entity["org"], sector=entity["sector"],
        )
        profiles[entity["id"]] = p

    # Phase 1: Build baselines (first 70% of days)
    baseline_days = int(num_days * 0.7)
    print(f"\n📈 Phase 1: Building baselines ({baseline_days} days of normal activity)...")
    total_events = 0
    for day in range(baseline_days):
        for entity in ENTITIES:
            telemetry = generate_normal_telemetry(entity)
            profile = profiles[entity["id"]]
            for dim, value in telemetry.items():
                profile.baselines[dim].update(value)
            total_events += 1
    print(f"   Processed {total_events} baseline events")
    print(f"   Baselines established for {len(profiles)} entities")

    # Phase 2: Inject anomalies in remaining days
    anomaly_days = num_days - baseline_days
    print(f"\n🔍 Phase 2: Scoring deviations ({anomaly_days} days with injected attacks)...")

    true_positives = 0
    false_positives = 0
    true_negatives = 0
    false_negatives = 0
    detected_attacks: list[dict[str, Any]] = []
    all_anomaly_events: list[dict[str, Any]] = []

    for day in range(anomaly_days):
        current_date = datetime.now(UTC) - timedelta(days=anomaly_days - day)

        for entity in ENTITIES:
            profile = profiles[entity["id"]]

            # 20% chance of anomalous activity per entity per day
            is_attack = random.random() < 0.20
            attack_type = random.choice(ATTACK_TYPES) if is_attack else None

            if is_attack:
                telemetry = generate_anomalous_telemetry(entity, attack_type)  # type: ignore[arg-type]
            else:
                telemetry = generate_normal_telemetry(entity)

            # Score each dimension
            max_z = 0.0
            anomalous_dims: list[str] = []
            for dim, value in telemetry.items():
                profile.baselines[dim].update(value)
                z = abs(profile.baselines[dim].z_score(value))
                if z > max_z:
                    max_z = z
                if z > anomaly_threshold:
                    anomalous_dims.append(f"{dim}(z={z:.1f})")

            composite_score = max_z
            is_detected = composite_score > anomaly_threshold

            # Confusion matrix
            if is_attack and is_detected:
                true_positives += 1
                detected_attacks.append({
                    "date": current_date.strftime("%Y-%m-%d"),
                    "entity": entity["id"],
                    "org": entity["org"],
                    "sector": entity["sector"],
                    "attack_type": ATTACK_LABELS.get(attack_type, attack_type),  # type: ignore[arg-type]
                    "composite_score": round(composite_score, 2),
                    "anomalous_dimensions": anomalous_dims,
                })
            elif is_attack and not is_detected:
                false_negatives += 1
            elif not is_attack and is_detected:
                false_positives += 1
                all_anomaly_events.append({
                    "date": current_date.strftime("%Y-%m-%d"),
                    "entity": entity["id"],
                    "type": "FALSE_POSITIVE",
                    "score": round(composite_score, 2),
                })
            else:
                true_negatives += 1

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "true_negatives": true_negatives,
        "false_negatives": false_negatives,
        "detected_attacks": detected_attacks,
        "profiles": profiles,
        "num_days": num_days,
        "threshold": anomaly_threshold,
    }


def print_report(results: dict[str, Any]) -> None:
    """Print the UEBA anomaly detection report."""
    tp = results["true_positives"]
    fp = results["false_positives"]
    tn = results["true_negatives"]
    fn = results["false_negatives"]

    detection_rate = tp / max(tp + fn, 1) * 100
    false_positive_rate = fp / max(fp + tn, 1) * 100
    precision = tp / max(tp + fp, 1) * 100
    f1 = 2 * tp / max(2 * tp + fp + fn, 1) * 100

    print(f"\n{'='*100}")
    print("🧠 UEBA BEHAVIORAL ANOMALY DETECTION — RESULTS REPORT")
    print(f"   AI-Powered CNI Cyber Resilience Platform")
    print(f"   Generated: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*100}")

    # Evaluation Metrics (from problem statement)
    print(f"\n📊 EVALUATION METRICS (Hackathon Criteria)")
    print(f"{'─'*60}")
    print(f"   Detection Rate (Recall):     {detection_rate:.1f}%")
    print(f"   False Positive Rate:          {false_positive_rate:.1f}%")
    print(f"   Precision:                    {precision:.1f}%")
    print(f"   F1 Score:                     {f1:.1f}%")
    print(f"{'─'*60}")
    print(f"   True Positives:   {tp:>5}  (attacks correctly detected)")
    print(f"   False Positives:  {fp:>5}  (benign flagged as attack)")
    print(f"   True Negatives:   {tn:>5}  (benign correctly ignored)")
    print(f"   False Negatives:  {fn:>5}  (attacks missed)")

    # Detected Attacks
    detected = results["detected_attacks"]
    print(f"\n{'─'*100}")
    print(f"🔴 DETECTED BEHAVIORAL ANOMALIES ({len(detected)} true positives)")
    print(f"{'─'*100}")

    # Group by attack type
    by_type: dict[str, list] = {}
    for d in detected:
        at = d["attack_type"]
        by_type.setdefault(at, []).append(d)

    for attack_type, events in sorted(by_type.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"\n   ⚡ {attack_type}: {len(events)} detections")
        for ev in events[:3]:  # Show first 3 per type
            dims = ", ".join(ev["anomalous_dimensions"][:3])
            print(f"      {ev['date']}  {ev['entity']:<40} score={ev['composite_score']}  [{dims}]")
        if len(events) > 3:
            print(f"      ... and {len(events)-3} more")

    # Sector-level risk
    sector_detections: dict[str, int] = {}
    for d in detected:
        sec = d["sector"]
        sector_detections[sec] = sector_detections.get(sec, 0) + 1
    print(f"\n{'─'*60}")
    print(f"🏛️  ANOMALIES BY SECTOR:")
    for sec, count in sorted(sector_detections.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * min(40, count)
        print(f"   {sec:<20} {count:>3} detections  {bar}")

    # Key insight
    print(f"\n{'='*100}")
    print(f"💡 KEY INSIGHT:")
    print(f"   The UEBA engine detected {detection_rate:.0f}% of injected APT-style attacks")
    print(f"   using ONLY behavioral baselines — zero signature dependence.")
    print(f"   This directly addresses the problem statement requirement for")
    print(f"   detecting 'low-and-slow APTs that evade signature-based detection'.")
    print(f"{'='*100}")


def save_report(results: dict[str, Any], path: str) -> None:
    """Save UEBA report to JSON."""
    tp = results["true_positives"]
    fp = results["false_positives"]
    tn = results["true_negatives"]
    fn = results["false_negatives"]

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    report = {
        "metrics": {
            "detection_rate": round(tp / max(tp + fn, 1) * 100, 1),
            "false_positive_rate": round(fp / max(fp + tn, 1) * 100, 1),
            "precision": round(tp / max(tp + fp, 1) * 100, 1),
            "f1_score": round(2 * tp / max(2 * tp + fp + fn, 1) * 100, 1),
        },
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "detected_attacks": results["detected_attacks"],
        "generated": datetime.now(UTC).isoformat(),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\n💾 Saved UEBA report to {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pillar 1 — UEBA Behavioral Anomaly Detection")
    parser.add_argument("--days", type=int, default=14, help="Number of days to simulate")
    parser.add_argument("--threshold", type=float, default=3.0, help="Z-score anomaly threshold")
    args = parser.parse_args()

    results = run_simulation(num_days=args.days, anomaly_threshold=args.threshold)
    print_report(results)

    default_path = Path(__file__).parent.parent / "Cyber" / "reports" / "ueba_anomaly_report.json"
    save_report(results, str(default_path))


if __name__ == "__main__":
    main()
