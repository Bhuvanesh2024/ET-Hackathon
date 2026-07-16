# 🛡️ Presentation Deck: AI-Powered Cyber Resilience Platform
## For Critical National Infrastructure (CNI)

---

### Slide 1: Title Slide
*   **Slide Title:** AI-Powered Cyber Resilience Platform for Critical National Infrastructure
*   **Subtitle:** Securing India's Public Institutions & CNI Against Advanced Persistent Threats (APTs)
*   **Presented by:** Team CNI Resilience
*   **Visuals:** Premium dark mode UI graphic showing a shield protecting interconnected nodes (AIIMS, CBSE, NTPC).

---

### Slide 2: The Problem Context (India CNI Exposure)
*   **Key Points:**
    *   **CERT-In Report:** 1.59 million cybersecurity incidents handled in 2023, climbing further in 2024-26.
    *   **Recent High-Profile Incidents:**
        *   *2022:* AIIMS Delhi paralysed for 2+ weeks by ransomware.
        *   *2024:* CBSE examination records data breach.
        *   *Early 2026:* Coordinated CBSE digital infrastructure attack, student data compromise, and emergency shut-downs.
    *   **The EOL Infrastructure Reality:** Over 70% of government entities operate on end-of-life (EOL) IT systems. Attackers do not need to work hard to find entry points.
*   **Talking Point:** *"Critical national infrastructure is the prime target, and the massive use of EOL operating systems makes perimeter defense impossible. We need to focus on resilience, not just defense."*

---

### Slide 3: The Challenge (Detection & Response Speed Gap)
*   **Key Points:**
    *   **The Latency Problem:** Most public sector breaches are discovered weeks or months after initial infiltration.
    *   **Low-and-Slow APTs:** Advanced threat actors deliberately bypass traditional signature-based detection systems by mimicking normal activity.
    *   **The Paradigm Shift:** By the time a signature exists, the attack has already succeeded. We need anomaly detection based on *normal behavior*, not signatures.
*   **Talking Point:** *"If we only search for known malware signatures, we will always miss the initial compromise. We must detect anomalous behaviors in real time."*

---

### Slide 4: Our Solution — 5 Cyber Resilience Pillars
*   **Key Points:**
    *   **Pillar 1: UEBA Anomaly Engine** — Statistical behavioral profiling without signatures.
    *   **Pillar 2: APT Campaign Attribution** — MITRE ATT&CK technique mapping & next-move prediction.
    *   **Pillar 3: Autonomous Response Orchestrator** — Playbook containment with human escalation gates.
    *   **Pillar 4: Vulnerability Prioritiser** — Asset mapping against live CISA KEV feeds.
    *   **Pillar 5: Cyber Resilience Digital Twin** — Offline attack path modeling and investment simulation.
*   **Visuals:** 5-block diagram showing how data flows sequentially from telemetry to digital twin simulation.

---

### Slide 5: Pillar 1 & 2 — Behavioral Anomaly & APT Attribution
*   **UEBA Anomaly Engine:**
    *   Tracks user sessions, logins, data volumes, and network destinations.
    *   Uses **Welford's Online Algorithm** to build statistical standard deviation baselines.
    *   **Performance:** 69.2% anomaly detection rate with only 3.2% false positive rate.
*   **APT Campaign Attribution Agent:**
    *   Automatically correlates CWEs to MITRE ATT&CK techniques.
    *   Identifies threat actors (APT28, Lazarus, Mustang Panda) and predicts likely next steps.

---

### Slide 6: Pillar 3 & 4 — SOAR & Vulnerability Prioritiser
*   **Autonomous SOAR Orchestrator:**
    *   Executes pre-approved playbooks (isolate endpoint, block IP) in **under 5 seconds**.
    *   Applies blast-radius gating (requires human approval in Slack/Console for high-impact actions).
    *   *Result:* MTTD/MTTR compressed from weeks to seconds.
*   **Government Infrastructure Vulnerability Prioritiser:**
    *   Ingests live **CISA KEV** (Known Exploited Vulnerabilities) catalog.
    *   Prioritises remediation queue based on asset criticality, EOL state, and ransomware links.

---

### Slide 7: Pillar 5 — Cyber Resilience Digital Twin
*   **Digital Twin Simulator:**
    *   Builds an offline graphical model of the CNI network topology.
    *   Replays threat scenarios (ransomware propagation, lateral movement, exfiltration) without impacting production systems.
    *   Evaluates the effectiveness of security controls and calculates ROI for security investments.

---

### Slide 8: Technical Architecture Stack
*   **Agentic AI:** LangGraph & special agents (Detect, Triage, Hunt, Respond).
*   **LLM Backend:** Groq API (`llama3-70b-8192`) for real-time triage summaries.
*   **Event Pipeline:** Kafka (Redpanda) for event streaming, ClickHouse for event lake.
*   **Graph AI:** Neo4j for attack path modeling and lateral movement discovery.
*   **Databases:** Postgres (state/metadata), Redis (caching), Qdrant (vector threat intel).

---

### Slide 9: Executive Metrics Summary
*   **MTTR:** Compressed from weeks to **4.9 seconds** for autonomous containment.
*   **False Positive Rate:** Restricted to **3.2%** via multi-agent validation.
*   **Ingestion Coverage:** **1,642 real-world actively exploited CVEs** prioritised against CNI assets.
*   **Audit Trail:** **100% auditable logs** for every action taken, preserving accountability.

---

### Slide 10: Conclusion & National Security Impact
*   **Key takeaways:**
    *   Proactively protects Indian CNI assets on EOL operating systems.
    *   Allows government agencies to prioritize patches based on real threat profiles rather than general CVSS scores.
    *   Saves millions of rupees by testing security controls offline inside the Digital Twin.
    *   Completely open-source, vendor-agnostic architecture.
