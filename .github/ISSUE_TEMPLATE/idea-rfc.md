---
name: "💡 Idea / RFC (Architecture Proposal)"
about: "Propose a new heat pump, energy management, or Home Assistant architecture idea covering all 10 mandatory facets."
title: "[IDEA] "
labels: ["idea"]
assignees: []
---

---
title: "[IDEA] Concise, descriptive title"
labels: ["idea", "home-assistant", "heatpump"]
status: "Concept / Backlog"
complexity: "Medium"
priority: "Medium"
---

# 💡 [IDEA] Idea Title

## 1. Summary & Objective
*Describe the problem, desired behavior, and expected thermodynamic/financial gain.*

## 2. Architecture & Workflow
```mermaid
flowchart TD
    A["Input Sensors"] --> B["State Machine / Coordinator"]
    B --> C["Fail-Safe & Clamp"]
    C --> D["Actuator (Heat Pump / Charger)"]
```

## 3. Technical & Functional Design (The 10 Facets)
### 3.1 Thermodynamics & Hardware Safety
### 3.2 Energy & Financial Management
### 3.3 Data, Sensors & Integrations (Required Entities)
### 3.4 Logic, Algorithm & Control (Pseudocode / State Machine)
### 3.5 Fail-Safes & Fallbacks
### 3.6 Visualization & UX (Dashboard Concept)
### 3.7 Data Retention & Success Metrics (KPIs)
### 3.8 Scalability & Maintenance
### 3.9 Dependencies & Prerequisites
### 3.10 Existing Solutions & Reuse (Adopt / Extend / Build)

## 4. Edge Cases & Risks
- DST transitions, vacation mode, sensor outage, manual override.

## 5. Implementation Plan
- [ ] Phase 1: Tooling evaluation & sensor preparation
- [ ] Phase 2: Core logic & monitoring (Shadow Mode >= 14 days)
- [ ] Phase 3: Active control & fail-safe testing
- [ ] Phase 4: Dashboard & fine-tuning

## 6. Open Questions & Decisions
1. ...
