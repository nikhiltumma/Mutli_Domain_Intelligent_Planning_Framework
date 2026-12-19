# Module Boundaries and Responsibilities

## 1. Architecture Style

Modular Monolith

The application operates as one backend application
with logically separated business modules.

## 2. Existing Module Inventory

| Module                | Current Implementation         |
| --------------------- | ------------------------------ |
| Goal Management       | main.py, models.py, schemas.py |
| Journal Management    | main.py, extraction.py         |
| Planning Engine       | main.py, planning.py           |
| Task Management       | main.py, models.py             |
| Progress Intelligence | main.py, progress.py           |
| Document Management   | main.py, document_storage.py   |
| Domain Validation     | schemas.py                     |
| System Monitoring     | api/system.py, health.py       |

Shared database models and schemas are currently
used across several modules.

## 3. Module Responsibilities

### Goal Management

- Create and retrieve goals.
- Manage objectives and constraints.
- Validate goal information.

### Journal Management

- Store and retrieve journal entries.
- Coordinate structured information extraction.

### Planning Engine

- Generate candidate plans using LLMs.
- Validate plan structure.
- Future: coordinate dependency analysis,
  scheduling and optimization.

### Task Management

- Create and retrieve tasks.
- Manage task completion.
- Future: manage task dependencies.

### Progress Intelligence

- Calculate task completion progress.
- Record progress snapshots.
- Future: detect deviations and recommend corrections.

### Document Management

- Manage uploaded documents.
- Retrieve document records.
- Future: extract, index and retrieve knowledge.

### Domain Rules

- Validate domain information.
- Future: enforce domain-specific planning rules.

### System Monitoring

- Provide application health information.
- Verify PostgreSQL availability.
- Verify Ollama and required model availability.

## 4. Target Layer Responsibilities

| Layer          | Responsibility                       |
| -------------- | ------------------------------------ |
| API            | HTTP request and response handling   |
| Service        | Business workflow coordination       |
| Domain         | Business rules and domain logic      |
| Algorithms     | Dependency analysis and optimization |
| Repository     | Persistent data access               |
| Infrastructure | External systems and configuration   |

## 5. Architectural Rules

- API endpoints should delegate complex business logic.
- Services should coordinate application workflows.
- Domain rules should remain independent of HTTP.
- Algorithms should not depend on FastAPI.
- Repositories should encapsulate database operations.
- External service integrations should be isolated.
- Existing API contracts should remain compatible.

These rules describe the target architecture,
not the fully implemented current state.

## 6. Proposed Dependency Flow

API -> Services

Services -> Domain Rules

Services -> Algorithms

Services -> Repository Interfaces

Services -> AI Integration

Repository Implementations -> PostgreSQL

AI Integration -> Ollama

## 7. Future Refactoring

- Extract remaining business API routers.
- Introduce service interfaces.
- Introduce repository abstractions.
- Centralize external LLM communication.
- Implement deterministic planning algorithms.
- Add module-level and integration tests.

Refactoring will be performed incrementally.
