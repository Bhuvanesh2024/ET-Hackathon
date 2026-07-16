# Skills Needed for AiSOC Cyber Resilience Platform

To successfully build and run this AI-Powered Cyber Resilience platform for critical national infrastructure, we need a multidisciplinary set of skills spanning Agentic AI, Cyber Security, Data Engineering, and Systems Architecture.

Here is the breakdown of the key skills required:

---

## 1. Agentic AI & Multi-Agent Orchestration
*   **LangGraph & Semantic Graph Routing:** Building stateful, multi-agent workflows where agents (Detect, Triage, Hunt, Respond) collaborate, pass context, and execute actions dynamically.
*   **LLM Safety & Guardrails:** Stripping prompt injection vectors, enforcing structural output schemas (JSON/Pydantic), and managing system tokens/costs.
*   **RAG (Retrieval-Augmented Generation):** Designing semantic search over unstructured threat intelligence, CERT-In advisories, and CVE databases using vector databases (Qdrant).

## 2. Behavioral Anomaly Detection & UEBA
*   **Baseline Profiling:** Building statistical and machine learning baselines of "normal" entity behavior (users, devices, network segments) across multiple dimensions.
*   **Telemetry Processing:** Analyzing heterogeneous log formats (Windows Event Logs, Linux Syslog, Okta, Cloudtrail, Zeek/network flows, endpoint telemetry) without relying on signature matches.
*   **Risk Scoring:** Constructing multi-stage risk scoring models to escalate low-and-slow APT signals into high-confidence alerts.

## 3. Graph AI & Attack Path Modeling
*   **Neo4j Graph Database:** Implementing an entity graph at ingest (Users, IPs, Processes, Domains, Alerts) to map relationships and detect lateral movement.
*   **MITRE ATT&CK Mapping:** Translating observed behavioral sequences into ATT&CK Tactics, Techniques, and Procedures (TTPs) dynamically.
*   **Attack Progression Modeling:** Predicting next-stage adversary moves based on current traversal of the entity graph.

## 4. Security Orchestration, Automation, & Response (SOAR)
*   **Playbook Development:** Designing deterministic, parameterized playbooks for containment (isolating endpoints, blocking IPs, revoking sessions, snapshotting VM states).
*   **Human-in-the-Loop Orchestration:** Setting up blast-radius gates, verification prompts, and approval flows (Slack/Teams/Web Console) for automated actions.
*   **Auditing & Compliance:** Logging and tracking every automated response step for full auditability.

## 5. Distributed Systems & Security Engineering
*   **Microservices Stack:** Working with FastAPI, Go ingest-workers, Kafka (Redpanda) message queues, ClickHouse event lakes, OpenSearch, and Redis.
*   **Secure API Design:** Implementing tenant isolation at the query and storage layers, credential encryption (CredentialVault), and secure CORS/auth configuration.
*   **Docker & Infrastructure as Code:** Orchestrating a 20+ container stack, handling port mapping, network routing, and local resource constraint tuning.
