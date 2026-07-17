# ARGUS - Enterprise Industrial Safety Intelligence Platform
## Backend Architecture Documentation (Phases 0 - 8)

ARGUS is a deterministic, event-driven, CQRS-based AI reasoning platform designed to prevent industrial disasters by continuously fusing heterogeneous IoT telemetry, spatial geometry, operational knowledge, and historical incident patterns.

---

### Core Architectural Principles
1. **Event-Driven CQRS**: No subsystem talks to another directly. Everything communicates via Pub/Sub Event Buses. Command processing is strictly isolated from Read projections.
2. **Immutable Event Sourcing**: Every state change (Digital Twin, Risk, Knowledge, Response) is generated from an immutable, append-only Event Store, guaranteeing 100% forensic replayability.
3. **Hexagonal Architecture**: Core domain logic is completely isolated from HTTP controllers, WebSockets, and Database implementations via distinct application boundaries.
4. **Zero AI Hallucinations**: LLMs **never** participate in decision making, risk computation, or compliance checking. They are restricted purely to natural language formatting of deterministic graph/rule outputs.

---

### Phase Breakdown

#### Phase 0: Backend Foundation
- Established the Hexagonal scaffolding, dependency injection, Docker-compose infrastructure (Redis, Postgres), and the foundational REST/WebSocket routers.

#### Phase 1 & 1.5: Ingestion & Event Bus
- Created the **IndustrialEventBus**.
- Implemented real-time ingestion endpoints for IoT Sensors, Worker telemetry, Machine statuses, and Permit lifecycle changes.

#### Phase 2: Digital Twin & CQRS Projection Layer
- Implemented the **DigitalTwinService** and **DigitalTwinStore** backed by Redis JSON.
- Built the **ChangeSetBus**. Whenever an ingestion event alters the physical world, a `ChangeSet` is broadcasted.
- Created the Snapshot Engine to periodically persist state to Postgres.

#### Phase 3: Geospatial Intelligence Engine
- Integrated **Redis GEO** for real-time spatial calculations.
- Built the **LangGraph Spatial Workflow**, replacing basic `if/else` checks with a DAG that calculates blast radii, worker exposures, and overlapping hazards deterministically.

#### Phase 4: Compound Risk Intelligence
- Introduced the **CompoundRiskEvaluator** and the **RiskBus**.
- Shifted risk detection from single-sensor threshold checks to multi-dimensional rules (e.g., Gas Rising + Worker Present + Permit Active = Explosion Risk).

#### Phase 5: Knowledge Intelligence Engine
- Integrated **pgvector**.
- The Knowledge Engine subscribes to the RiskBus. When a risk is detected, it performs semantic vector searches across historical root-cause analyses, OISD regulations, and standard operating procedures (SOPs).
- Fuses all context into a deterministic **Safety Intelligence Card**.

#### Phase 6: Autonomous Response Orchestration
- Built the **ResponseBus** and a pure-Python LangGraph workflow.
- Planners subscribe to Safety Intelligence Cards and deterministically map violations to Action DAGs (e.g., Evacuate Zone -> Suspend Permit -> Trigger Alarm) with execution tracking and rollback capabilities.

#### Phase 7 & 7.5: Intelligence Center (Enterprise Explainability)
- **Neo4j Knowledge Graph**: A universal subscriber constantly maps live risks, responses, workers, and permits into an explicit graph ontology for Blast Radius and Incident Lineage traversal.
- **Explainability Platform**: Fused all internal engines into a single `/investigation` workspace showing the Decision Tree, Confidence Evolution, Rule traces, and Evidence breakdowns for absolute auditability.
- **Replay Engine**: Reconstructs the exact state of the plant during any historical incident.

#### Phase 8: Production Readiness & Demo Excellence
- Hardened the system with **Dead Letter Queues**, Exponential Backoff Retries, and **Redis Cache Wrappers**.
- Implemented JWT Role-Based Access Control and System Observability (AI Health).
- Built the **Demo Engine**: A Scenario Loader that injects full disaster sequences (Explosion, Gas Leak) directly into the bus to flawlessly demonstrate the autonomous reasoning pipeline in hackathons.

---

### Technology Stack
- **API Framework**: FastAPI, Uvicorn
- **Concurrency**: Python `asyncio`
- **Databases**: 
  - **Redis Stack**: Digital Twin State, Pub/Sub Buses, Geospatial Indexing, API Caching
  - **PostgreSQL**: Event Sourcing, Entity Persistence
  - **pgvector**: Semantic Knowledge Retrieval
  - **Neo4j**: Graph Ontology, Relational Traversals
- **Orchestration**: LangGraph (Strictly typed DAGs, zero LLMs)
- **Testing**: Pytest

ARGUS represents the pinnacle of deterministic Industrial AI.
