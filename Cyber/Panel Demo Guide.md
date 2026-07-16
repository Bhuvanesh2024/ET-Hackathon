# 🛡️ AiSOC — Panel Demo Guide
## AI-Powered Cyber Resilience Platform for Critical National Infrastructure

---

## ⏱️ Pre-Demo Checklist (5 minutes before)

Open **two terminals** and **one browser**:

### Terminal 1 — Start Docker services (if not already running)
```powershell
cd D:\Project\ET-Hackathon\AiSOC
docker compose up -d
```
Wait until all 20 services are healthy:
```powershell
docker ps --format "table {{.Names}}\t{{.Status}}" | Select-Object -First 22
```

### Terminal 2 — Ready for live demo scripts
```powershell
cd D:\Project\ET-Hackathon\AiSOC
```

### Browser — Open these 3 tabs
1. **Dashboard**: http://localhost:3000/dashboard
2. **Alerts**: http://localhost:3000/alerts
3. **API Docs**: http://localhost:8000/docs

---

## 🎬 DEMO FLOW (15–20 minutes)

---

### PHASE 1: Terminal Demo — All 5 Pillars (8 minutes)

> **Talking point**: *"We've built an AI-powered platform with 5 resilience pillars. Let me show each one running against the real CISA Known Exploited Vulnerabilities dataset — 1,642 CVEs that are actively being exploited in the wild."*

#### Option A: Run All 5 Pillars at Once (fastest)
```powershell
python scripts/run_demo.py
```
This runs all 5 pillars sequentially and prints an executive summary at the end.

#### Option B: Run Each Pillar Individually (better for demo narration)

**Step 1 — Ingest Real-World Threat Data (30 seconds)**
```powershell
python scripts/ingest_cisa_kev.py --recent 30 --tenant-id "00000000-0000-0000-0000-000000000001"
```
> *"First, we ingest the latest 30 days of CISA Known Exploited Vulnerabilities — real CVEs being actively weaponised against critical infrastructure worldwide."*

**Step 2 — Pillar 1: UEBA Anomaly Detection (30 seconds)**
```powershell
python scripts/ueba_anomaly_demo.py
```
> *"Our UEBA engine builds behavioral baselines using Welford's online algorithm — then detects APT-style attacks using ONLY statistical deviations. No malware signatures needed. We're seeing a 69% detection rate with just 3.2% false positives."*

**Step 3 — Pillar 2: APT Attribution (30 seconds)**
```powershell
python scripts/apt_attribution.py
```
> *"We map the CISA KEV vulnerabilities to MITRE ATT&CK techniques, then attribute them to known threat actors — APT28, Lazarus Group, Mustang Panda — and predict their next-stage moves with specific defensive recommendations for Indian CNI."*

**Step 4 — Pillar 3: SOAR Orchestrator (30 seconds)**
```powershell
python scripts/soar_demo.py
```
> *"When a high-confidence threat is confirmed, our SOAR layer executes containment playbooks autonomously — isolate endpoint, block IP, snapshot VM — in under 5 seconds. Critical decisions like credential revocation go through human approval gates. MTTD/MTTR from weeks to seconds."*

**Step 5 — Pillar 4: Vulnerability Prioritiser (30 seconds)**
```powershell
python scripts/vuln_prioritiser.py --top 10
```
> *"We map 1,642 real-world exploited vulnerabilities against a simulated Indian CNI asset inventory — AIIMS, CBSE, NTPC, NIC — and generate a risk-ranked remediation queue."*

**Step 6 — Pillar 5: Digital Twin (30 seconds)**
```powershell
python scripts/digital_twin_demo.py
```
> *"Our Digital Twin simulates attack paths on government network topology WITHOUT touching production systems. It shows that the NTPC SCADA scenario achieves full compromise — and recommends exactly which security investments to make."*

---

### PHASE 2: Web Dashboard Demo (5 minutes)

Switch to the **browser**.

#### Dashboard (http://localhost:3000/dashboard)
> *"This is the CNI Resilience Console — the operator's single pane of glass."*

**Walk through the sidebar:**
1. Click **UEBA Anomaly Engine** → SOC Insights dashboard
2. Click **APT Campaign Attribution** → Detection coverage with MITRE mapping
3. Click **SOAR Orchestrator** → Playbook gallery
4. Click **Vulnerability Prioritiser** → Threat intel view with KEV data
5. Click **Digital Twin Simulator** → Explore view

#### Alerts Page (http://localhost:3000/alerts)
> *"1,642 CISA KEV alerts — each mapped to a MITRE ATT&CK technique."*

#### API Docs (http://localhost:8000/docs)
> *"The entire platform is API-first — RESTful endpoints for everything."*

---

### PHASE 3: Architecture Walkthrough (3 minutes)

Show the file: `Cyber/Architecture.md`

**Key points:**
- 20 microservices — each pillar has a dedicated service
- Event-driven — Kafka for streaming, ClickHouse for event lake
- Graph-powered — Neo4j entity graph for attack path analysis
- AI Agents — 4 specialised agents (Detect, Triage, Hunt, Respond)
- Fully open-source, MIT license

---

## 📊 Key Metrics for Panel

| Evaluation Criteria | Our Result |
|---|---|
| **Anomaly Detection Rate** | 69.2% (zero signatures) |
| **False Positive Rate** | 3.2% |
| **APT Attribution** | 6 threat groups at ATT&CK technique level |
| **Automation Coverage** | 58% of playbook steps autonomous |
| **MTTD** | 61 seconds avg (vs weeks in traditional SOC) |
| **MTTR** | 4.9 seconds for autonomous actions |
| **Vulnerability Coverage** | 1,642 real CISA KEV CVEs |
| **Audit Trail** | 100% — every action logged |

---

## 🗣️ Key Q&A Talking Points

**"How is this different from SIEMs?"**
> *"SIEMs rely on signatures — they only detect known threats. Our UEBA engine detects behavioral anomalies catching APTs that evade signatures."*

**"What dataset?"**
> *"Real-world — CISA's KEV catalog with 1,642 actively exploited CVEs."*

**"Can this work with Indian government infrastructure?"**
> *"Yes — we modelled AIIMS ransomware, CBSE breach, NTPC SCADA attacks. The asset inventory includes EOL Windows Server 2012 matching the '70% on EOL infrastructure' statistic."*

**"Isn't autonomous response risky?"**
> *"Blast-radius thresholds: low-impact actions execute autonomously, high-impact actions require human approval. 58% autonomous, 42% human-gated."*

---

## 📂 Generated Reports (in Cyber/reports/)

```
Cyber/reports/
├── ueba_anomaly_report.json      (3KB)
├── apt_attribution.json           (7KB)
├── soar_execution_report.json     (6KB)
├── remediation_queue.csv          (1MB)
├── remediation_queue.json         (3MB)
└── digital_twin_report.json       (11KB)
```
