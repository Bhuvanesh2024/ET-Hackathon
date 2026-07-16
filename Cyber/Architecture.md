# Architecture Design: AI-Powered Cyber Resilience Platform

This document describes the technical architecture for the Cyber Resilience Platform built on top of the **AiSOC** stack to secure critical national infrastructure.

---

## 🏗️ 5-Component Architecture

To solve the detection speed and response orchestration challenges, we leverage the existing AiSOC microservices and design the following five components:

```mermaid
flowchart TB
    %% Data Sources
    subgraph Data Sources [CNI Telemetry Data]
        Logs[System/Application Logs]
        Network[Network Flow Data]
        Endpoint[Endpoint Telemetry]
        KEV[CISA KEV Feed / Threat Intel]
    end

    %% Event Ingest
    subgraph Ingest Layer [Ingest & Broker]
        Kafka{Kafka Event Stream}
    end

    %% Processing & Datastores
    subgraph Datastores [Correlated Databases]
        Postgres[(PostgreSQL State)]
        Neo4j[(Neo4j Entity Graph)]
        ClickHouse[(ClickHouse Event Lake)]
        Qdrant[(Qdrant Vector Store)]
    end

    %% The 5 Pillars
    subgraph Pillars [The 5 Resilience Pillars]
        P1[1. UEBA Anomaly Engine]
        P2[2. APT Campaign Attribution]
        P3[3. SOAR Orchestrator]
        P4[4. Vulnerability Prioritiser]
        P5[5. Digital Twin Simulator]
    end

    %% Web UI
    UI[Next.js Dashboard Web UI]

    %% Wiring Flows
    Logs & Network & Endpoint --> Ingest Layer
    KEV --> P4
    Ingest Layer --> Datastores
    
    ClickHouse -.-> P1
    Neo4j -.-> P2
    Postgres -.-> P3
    
    P1 -->|Behavior Anomalies| Ingest Layer
    P2 -->|Campaign Intel| UI
    P3 -->|Containment Actions| UI
    P4 -->|Prioritised Remediation| UI
    P5 -->|Attack Simulations| UI

    style IngestLayer fill:#1e293b,stroke:#475569,stroke-width:2px,color:#f8fafc
    style Datastores fill:#0f172a,stroke:#334155,stroke-width:2px,color:#cbd5e1
    style Pillars fill:#1e1b4b,stroke:#4f46e5,stroke-width:2px,color:#e0e7ff
    style UI fill:#064e3b,stroke:#059669,stroke-width:2px,color:#ecfdf5
```

---


### 1. Behavioral Anomaly Detection Engine (UEBA)
*   **Service:** `services/ueba` (Internal Port: `8004`, Host Port: `8007`)
*   **How it works:**
    *   Subscribes to the normalized event stream from **Kafka**.
    *   Builds dynamic baselines (peer-group and historical) for users, endpoints, and assets.
    *   Runs unsupervised scoring algorithms (e.g. isolation forests) inside the `ueba` service.
    *   Publishes anomalous signals back to Kafka (`aisoc.ueba.signals`), which the **Fusion Engine** correlates into high-level alerts.

### 2. APT Campaign Attribution & Prediction Agent
*   **Service:** `services/threatintel` (Internal Port: `8005`, Host Port: `8005`)
*   **How it works:**
    *   The `HuntAgent` parses alerts and searches the **Neo4j Entity Graph** to locate lateral movement paths.
    *   Matches observed attack chains against the **MITRE ATT&CK** matrix stored in the database.
    *   Calculates attribution confidence based on Threat Intel indicators (from TAXII, MISP, and KEV feeds).
    *   Predicts the next-stage destination on the network graph and recommends proactive defensive blocks.

### 3. Autonomous Incident Response Orchestrator
*   **Service:** `services/actions` (Internal Port: `8085`, Host Port: `8002`)
*   **How it works:**
    *   Uses **Playbooks** (stored as JSON schemas) to outline remediation steps (e.g., block IP, isolate host, disable user).
    *   Executes steps autonomously for high-confidence/low blast-radius alerts.
    *   Triggers **Human-in-the-Loop** approval cards in the Web Console and Slack when actions exceed critical safety blast radiuses.

### 5. Cyber Resilience Digital Twin
*   **Service:** `@aisoc/sandbox`
*   **How it works:**
    *   Simulates security control configurations and network topology in a standalone sandbox.
    *   Replays historic alert scenarios (e.g., lateral movement, exfiltration) offline.
    *   Evaluates the impact of new security policies and measures before deploying them to live production environments.
