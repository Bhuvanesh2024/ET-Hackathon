# 🎬 Demo Video Script: CNI Cyber Resilience Platform
## Duration: ~5 minutes

---

### [00:00 - 00:45] Intro & Problem Context
*   **Visual:** Show the landing dashboard (http://localhost:3000/dashboard) with 149 alerts and 19 critical alerts.
*   **Narration:**
    > *"Hello everyone. Today we are demonstrating the CNI Cyber Resilience Platform, built to protect India's critical national infrastructure against sophisticated, low-and-slow cyber actors."*
    >
    > *"As reported by CERT-In, public sector institutions are facing record-high cyberattacks. Incidents like the ransomware shutdown at AIIMS Delhi and the coordinated exfiltration of student data at CBSE highlight that legacy perimeter defenses are no longer enough, especially with over 70% of government entities running on end-of-life operating systems."*
    >
    > *"Our platform addresses this by introducing a behavioral intelligence layer across five key resilience pillars."*

---

### [00:45 - 01:45] Pillar 1 & 2: UEBA Anomaly & APT Attribution
*   **Action:** Switch to terminal and run the UEBA script: `python scripts/ueba_anomaly_demo.py`.
*   **Visual:** Terminal output showing the baseline calculations and scored anomalies.
*   **Narration:**
    > *"First, we demonstrate Pillar 1, the Behavioral Anomaly Engine. Rather than relying on signatures, we build running statistical baselines for every entity using Welford's algorithm. When we score telemetry deviations, we detect 69.2% of injected APT attacks with a false positive rate of just 3.2%."*
*   **Action:** Run the APT Attribution script: `python scripts/apt_attribution.py`.
*   **Visual:** Terminal showing MITRE technique mapping and known threat actors.
*   **Narration:**
    > *"In Pillar 2, our threat intelligence agent correlates these anomalies to the MITRE ATT&CK matrix and attributes them to threat groups. Here, the system identifies APT28 and Lazarus with high confidence, predicts their next-stage moves, and recommends CERT-In advisory actions."*

---

### [01:45 - 02:45] Pillar 3 & 4: SOAR & Vulnerability Prioritiser
*   **Action:** Run the SOAR script: `python scripts/soar_demo.py`.
*   **Visual:** Playbook step logs and execution times (~4.9 seconds).
*   **Narration:**
    > *"When a critical threat is confirmed, Pillar 3—our Autonomous Incident Response Orchestrator—executes playbooks within seconds. Autonomous steps like isolating a host take less than 5 seconds. High-blast-radius decisions are gated by human-in-the-loop approvals."*
*   **Action:** Run the Vulnerability Prioritiser: `python scripts/vuln_prioritiser.py --top 10`.
*   **Visual:** Prioritised remediation queue showing AIIMS, CBSE, and NTPC EOL assets.
*   **Narration:**
    > *"Pillar 4 solves the patching bottleneck. Since government teams cannot patch everything at once, this agent maps our assets against live CISA KEV feeds. It identifies Microsoft vulnerabilities on end-of-life Windows servers in AIIMS and NTPC SCADA networks as P0 emergency priorities."*

---

### [02:45 - 03:45] Pillar 5: Cyber Resilience Digital Twin
*   **Action:** Run the Digital Twin script: `python scripts/digital_twin_demo.py`.
*   **Visual:** Digital twin simulation of attack steps on AIIMS and NTPC networks.
*   **Narration:**
    > *"Pillar 5 is the Cyber Resilience Digital Twin. It builds an offline model of our network zones (DMZ, Internal, OT) and simulates attack progression. In this SCADA sabotage simulation, the attacker achieves full compromise due to missing controls. The twin recommends exactly where to invest—starting with EDR and micro-segmentation."*

---

### [03:45 - 05:00] Web Dashboard & Closing
*   **Action:** Go back to the web console at http://localhost:3000/dashboard. Click on **Active Alerts** and then **SOC Insights** (UEBA Anomaly Engine).
*   **Visual:** Click through the sidebar links (Pillars 1 to 5) to show the panel they are fully integrated.
*   **Narration:**
    > *"All these components are fully integrated into our central web console. Here you can track active alerts, examine the behavioral UEBA timeline, see playbooks, and review Digital Twin recommendations."*
    >
    > *"By compressing response times from weeks to seconds and prioritizing remediation based on live exploit intelligence, we provide a robust, open-source shield for India's national security. Thank you."*
