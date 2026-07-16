# Project Plan: CNI Cyber Resilience Platform Scoping

This document details how the project has been scoped and pruned to focus **exclusively** on the Cyber Resilience Platform for critical national infrastructure.

---

## ✂️ Scope Pruning & Clean-up

To align with the challenge statement and eliminate unrelated features (such as MSSP, Honeytokens, SLA Tracking, and EASM), we have executed a visual and architectural scoping program:

1. **User Interface Streamlining:**
   *   Modified `Sidebar.tsx` to hide all non-essential navigation items.
   *   Rebranded sections specifically to the **5 Resilience Pillars**:
       1. UEBA Anomaly Engine
       2. APT Campaign Attribution
       3. SOAR Orchestrator
       4. Vulnerability Prioritiser
       5. Digital Twin Simulator
   *   Disabled generic MSSP, SLA, Shifts, FIM, Costs, Honeytokens, and Compliance pages.
2. **Dashboard Welcome Coaching:**
   *   Rewrote `DashboardWelcome.tsx` tips to focus on EOL infrastructure baselining, CISA KEV prioritisation, and SOAR containment playbooks.
3. **Microservice Scoping (Compile-Safety):**
   *   To prevent breaking core Docker builds, the underlying microservice codebases (`ueba`, `threatintel`, `agents`, `actions`) are kept compile-safe but are configured to run **only** the services related to the 5 challenge components.
   *   Unused profiles (`chatops`, `monitoring`, `extras`) are disabled in the default docker-compose launch stack.
