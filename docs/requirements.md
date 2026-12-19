# Software Requirements Specification

## 1. Project Title

A Multi-Domain Intelligent Planning and Progress
Optimization Framework

## 2. Purpose

The system assists users in defining objectives,
generating structured plans, managing tasks,
monitoring progress, and optimizing available
resources.

The enhanced framework combines LLM-based
understanding with deterministic algorithms,
business rules, and structured data management.

## 3. Target Domains

- Education
- Healthcare
- Business
- Agriculture
- Transportation
- Manufacturing

Domain-specific implementations are planned.

## 4. Functional Requirements

| ID    | Requirement                               | Status   |
| ----- | ----------------------------------------- | -------- |
| FR-01 | Create and retrieve goals                 | Existing |
| FR-02 | Create and retrieve journal entries       | Existing |
| FR-03 | Extract structured journal information    | Existing |
| FR-04 | Upload and retrieve goal document records | Existing |
| FR-05 | Generate hierarchical AI plans            | Existing |
| FR-06 | Create, retrieve and complete tasks       | Existing |
| FR-07 | Calculate and record task progress        | Existing |
| FR-08 | Automatically identify goal domains       | Planned  |
| FR-09 | Identify task dependencies                | Planned  |
| FR-10 | Detect circular dependencies              | Planned  |
| FR-11 | Schedule tasks according to priorities    | Planned  |
| FR-12 | Optimize resource allocation              | Planned  |
| FR-13 | Retrieve document knowledge using RAG     | Planned  |
| FR-14 | Detect progress deviations                | Planned  |
| FR-15 | Generate corrective recommendations       | Planned  |
| FR-16 | Enforce domain-specific business rules    | Planned  |
| FR-17 | Monitor application and dependency health | Existing |
| FR-18 | Authenticate users and control access     | Planned  |

Existing means a corresponding implementation has
been identified. It does not imply complete
verification or production readiness.

## 5. Non-Functional Requirements

| ID     | Category        | Requirement                                        |
| ------ | --------------- | -------------------------------------------------- |
| NFR-01 | Performance     | Use efficient algorithms and database queries      |
| NFR-02 | Reliability     | Detect dependency failures and handle errors       |
| NFR-03 | Maintainability | Maintain clear module responsibilities             |
| NFR-04 | Data Integrity  | Enforce database constraints and transactions      |
| NFR-05 | Concurrency     | Manage simultaneous requests safely                |
| NFR-06 | Communication   | Maintain consistent API contracts                  |
| NFR-07 | Security        | Protect user data and restrict unauthorized access |
| NFR-08 | Scalability     | Manage increasing workloads and resources          |
| NFR-09 | Testability     | Support repeatable automated testing               |

Quantitative performance targets will be defined
after collecting baseline measurements.

## 6. Business Rules

- BR-01: Goal duration must be positive.
- BR-02: A task cannot depend on itself.
- BR-03: Task dependencies must not form cycles.
- BR-04: Workload must respect resource constraints.
- BR-05: Progress must remain between 0 and 100 percent.
- BR-06: Invalid AI-generated plans must be rejected.
- BR-07: Plan modifications require user approval.
- BR-08: Healthcare planning must not provide
  unauthorized diagnoses or treatment changes.

These are target business rules. Enforcement
status will be verified during implementation.

## 7. Project Scope

### In Scope

- Goal-oriented planning
- AI-assisted information extraction
- Task dependency management
- Resource-aware scheduling
- Progress tracking
- Corrective recommendations
- Multi-domain planning

### Out of Scope

- Autonomous medical diagnosis
- Unauthorized treatment recommendations
- Automatic execution of real-world actions
- Unapproved modification of user plans
- Invasive device or user surveillance

## 8. Architecture

The application follows an evolving modular
monolith architecture.

The backend uses FastAPI, PostgreSQL, SQLAlchemy,
Pydantic and Ollama.

Future components include dedicated service and
repository layers, graph algorithms, scheduling,
resource optimization and RAG.

## 9. Acceptance Criteria

- Existing API contracts remain compatible.
- Generated plans satisfy implemented validation rules.
- Dependency failures are handled explicitly.
- Progress calculations produce consistent results.
- Planned capabilities receive corresponding tests.
- Users retain control over plan modifications.
